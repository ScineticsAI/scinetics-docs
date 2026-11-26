"""Reader-based replay (300 entries each) for ppi_interface (current rule) and plinder_system; residue-count semantics; copy-vs-tree content equality; prio-aware base/split check for plinder. Counts only."""
import os, sys, json, re, random, collections, glob, time
os.environ["L1_V3_CATALOG"] = "/nas/nas3/users/wzc/datasets/_catalog-v3-draft"
sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import duckdb, pyarrow.parquet as pq
from ops.l1_v3 import reader as RD
O = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-16-facets-20261112"; ST = "/nas/nas6/users/wzc/datasets/training-items-v1/struct-pack-s20261111"
OUT = sys.argv[1]; R = {}; t0 = time.time()
con = duckdb.connect(); con.execute("PRAGMA threads=8; PRAGMA memory_limit='32GB'")
cat = pq.read_table("/nas/nas3/users/wzc/datasets/_catalog-v3-draft/units.parquet", columns=["dataset", "v3_unit"]).to_pylist()
files = [f for u in sorted(r["v3_unit"] for r in cat if r["dataset"] == "ppiref") for f in sorted(glob.glob(u + "/records/part-*.parquet"))]
con.execute("""CREATE TABLE r AS SELECT filename || '#' || file_row_number ukey, record_id rid, record_kind k, source_uri su, source_record_id sr, upper(coalesce(nullif(pdb_id,''), regexp_extract(regexp_extract(source_uri,'[^/]*$'),'^[.]?([0-9a-zA-Z]{4})',1))) pid, n_atoms, chains
   FROM read_parquet(%r, filename=true, file_row_number=true)""" % files)
# 1. copies vs tree: for non-tree rows with a same-name tree file, are (n_atoms, chains) identical?
con.execute(r"""CREATE TABLE tree AS SELECT regexp_replace(regexp_extract(su,'[^/]*$'),'^[.]','') base, k, n_atoms, CAST(chains AS VARCHAR) ch FROM r WHERE regexp_matches(su,'/ppiref/[^/]+/') AND su NOT LIKE '%.zip!%' AND regexp_extract(su,'/ppiref/([^/]*)',1) NOT LIKE '%.zip%'""")
con.execute(r"""CREATE TABLE cp AS SELECT regexp_replace(regexp_extract(su,'[^/]*$'),'^[.]','') base, k, n_atoms, CAST(chains AS VARCHAR) ch FROM r WHERE NOT (regexp_matches(su,'/ppiref/[^/]+/') AND su NOT LIKE '%.zip!%' AND regexp_extract(su,'/ppiref/([^/]*)',1) NOT LIKE '%.zip%')""")
R["copy_rows_structure_with_same_name_in_tree"] = con.execute("SELECT count(*) FROM cp WHERE k='structure' AND base IN (SELECT base FROM tree)").fetchone()[0]
R["copy_rows_structure_same_name_AND_same_n_atoms_and_chains(any tree row with that name)"] = con.execute("SELECT count(*) FROM cp c WHERE k='structure' AND EXISTS (SELECT 1 FROM tree t WHERE t.base=c.base AND t.n_atoms=c.n_atoms AND t.ch=c.ch)").fetchone()[0]
# 2. reader replay for ppi under the current rule
rows = con.execute("""SELECT ukey, rid, k, su, sr, pid, n_atoms, chains FROM r WHERE regexp_matches(su,'/ppiref/[^/]+/') AND su NOT LIKE '%.zip!%' AND regexp_extract(su,'/ppiref/([^/]*)',1) NOT LIKE '%.zip%' ORDER BY ukey""").fetchall()
ent = collections.defaultdict(list)
for ukey, rid, k, su, sr, pid, na, ch in rows: ent[pid].append((ukey, rid, k, su, sr))
seg = con.execute("SELECT anchor_value, append_text FROM read_parquet('%s/seg/ppi_interface/*.parquet')" % O).fetchall()
random.seed(17); samp = random.sample(seg, 600)
head = "PPIRef interface files for this entry (interface residues within the variant's distance cutoff; coordinates not repeated here):\n"
def pline(rid):
    rec = RD.read_record(rid, columns=["record_kind", "source_uri", "source_record_id", "n_atoms", "chains"])
    m = re.search(r"/ppiref/([^/]*)", rec["source_uri"]); var = m.group(1) if m else ""
    if rec["record_kind"] == "structure":
        mm = re.search(r"_([^_]+)_([^_]+)$", rec["source_record_id"]); c1, c2 = mm.group(1), mm.group(2)
        return (var, c1, c2, "- %s: chains %s+%s: %s interface residues, %s atoms" % (var, c1, c2, " + ".join(str(c["n_residues"]) for c in rec["chains"]), rec["n_atoms"]))
    return (var, "", "", "- %s: no protein-protein interface" % var)
ok = bad = skipped = 0; nrec = 0; nonunique_rid = 0; samp_used = []
for a, txt in samp:
    mem = ent[a.upper()]
    if len(mem) > 120: skipped += 1; continue          # keep the replay light; big entries are covered by the full recomposition
    if len(samp_used) >= 300: break
    L_ = []
    for ukey, rid, k, su, sr in mem:
        L_.append(pline(rid) + (ukey,)); nrec += 1
    seen = set(); keep = []
    for x in sorted(L_, key=lambda x: (x[0], x[1], x[2], x[4])):
        kk = (x[0], x[1], x[2], x[3] if x[1] == "" else "s")
        if kk in seen: continue
        seen.add(kk); keep.append(x)
    t = head + "\n".join(x[3] for x in keep[:64]) + "\n" + ("(%d more lines omitted)\n" % (len(keep) - 64) if len(keep) > 64 else "")
    samp_used.append(a); ok += int(t == txt); bad += int(t != txt)
R["ppi_reader_replay"] = dict(entries=len(samp_used), identical=ok, differ=bad, skipped_big=skipped, member_records_read=nrec, seed=17)
# 3. residue-count semantics: chains[].n_residues vs distinct (auth_seq_id, ins_code) in atoms, 60 structure records
random.seed(5); ids = random.sample([x[1] for v in ent.values() for x in v if x[2] == "structure"], 60); okr = tested = 0; ex = []
for rid in ids:
    rec = RD.read_record(rid); at = RD.children(rid, "atoms").to_pydict()
    if "auth_asym_id" not in at: continue
    S = collections.defaultdict(set)
    for ch_, sq, ic, rt in zip(at["auth_asym_id"], at["auth_seq_id"], at["ins_code"], at["record_type"]):
        if rt == "ATOM": S[ch_].add((sq, ic))
    tested += 1
    good = all(len(S.get(c["auth_asym_id"], ())) == c["n_residues"] for c in rec["chains"])
    okr += int(good)
    if not good and len(ex) < 3: ex.append([rec["source_record_id"], [(c["auth_asym_id"], c["n_residues"], len(S.get(c["auth_asym_id"], ()))) for c in rec["chains"]]])
R["ppi_residue_count_semantics"] = dict(tested=tested, n_residues_equals_distinct_ATOM_residues=okr, mismatch_examples=ex)
# 4. PLINDER reader replay (300 entries) + prio-aware base/split check
S_ = "/nas/nas2/users/wzc/datasets/source-3361f6950cf1/l1/20261101/"; PU = "/nas/nas5/users/wzc/datasets/_t9-16-work/plinder_units.parquet"
ua = con.execute("SELECT unit FROM '%s' WHERE source_uri LIKE '%%/index/annotation_table.parquet'" % PU).fetchone()[0]
ul = con.execute("SELECT unit FROM '%s' WHERE source_uri LIKE '%%/index/ligand_affinity.parquet'" % PU).fetchone()[0]
ann = con.execute("SELECT record_id, upper(payload.entry_pdb_id) pid, payload.system_id, payload.ligand_id FROM read_parquet('%s%s/records/part-*.parquet')" % (S_, ua)).fetchall()
affrid = dict(con.execute("SELECT payload.ligand_id, record_id FROM read_parquet('%s%s/records/part-*.parquet')" % (S_, ul)).fetchall())
pe = collections.defaultdict(list)
for rid, pid, sid, lid in ann: pe[pid].append((sid, lid, rid))
segp = con.execute("SELECT anchor_value, append_text, item_id, base_sha256, split FROM read_parquet('%s/seg/plinder_system/*.parquet')" % O).fetchall()
random.seed(23); sp = random.sample(segp, 300); okp = badp = 0
def nz(v, f): return f % v if v is not None else "?"
for a, txt, *_ in sp:
    ls = []
    for sid, lid, rid in sorted(pe[a.upper()], key=lambda x: (x[0], x[1], x[2]))[:32]:
        p = RD.read_record(rid, columns=["payload"])["payload"]; f = RD.read_record(affrid[lid], columns=["payload"])["payload"]
        if not isinstance(p, dict):
            import ast; p = ast.literal_eval(p); f = ast.literal_eval(f) if not isinstance(f, dict) else f
        ln = "- system %s (%s, receptor %s, %s protein chains, %s ligand chains, %s interactions): ligand %s (%s heavy atoms, MW %s, QED %s, %s)" % (
            p["system_id"], p["system_type"], p["system_receptor_type"], p["system_num_protein_chains"], p["system_num_ligand_chains"], p["system_num_interactions"], p["ligand_ccd_code"] or "?",
            p["ligand_num_heavy_atoms"] if p["ligand_num_heavy_atoms"] is not None else "?", nz(p["ligand_molecular_weight"], "%.1f"), nz(p["ligand_qed"], "%.2f"), "covalent" if p["ligand_is_covalent"] else "non-covalent")
        if f["ligand_binding_affinity"] is not None:
            ln += "; binding affinity %.2f (%s, %s measurements, as stored in PLINDER)" % (f["ligand_binding_affinity"], f["ligand_binding_affinity_endpoint"] or "?", f["ligand_binding_affinity_measurement_count"] if f["ligand_binding_affinity_measurement_count"] is not None else "?")
        ln += "; passes PLINDER validation" if p["system_pass_validation_criteria"] else "; fails PLINDER validation"
        ls.append(ln)
    n = len(pe[a.upper()])
    t = "PLINDER systems of this entry (annotation computed from the experimental structure by PLINDER; ligand rows):\n" + "\n".join(ls) + "\n" + ("(%d more lines omitted)\n" % (n - 32) if n > 32 else "")
    okp += int(t == txt); badp += int(t != txt)
R["plinder_reader_replay"] = dict(n=300, identical=okp, differ=badp, seed=23)
con.execute("CREATE TABLE sit AS SELECT upper(anchor_value) pid, arg_max(item_id, prio) item_id, arg_max(h, prio) h, arg_max(split, prio) split FROM (SELECT anchor_value, item_id, content_sha256 h, split, 1 prio FROM read_parquet('%s/items/B/struct-pack-v1/*.parquet') UNION ALL SELECT anchor_value, item_id, content_sha256, split, 2 FROM read_parquet('%s/patch/items/B/struct-pack-v2-protected/*.parquet')) GROUP BY 1" % (ST, ST))
R["plinder_base_item_split_mismatch_prio_aware"] = con.execute("SELECT count(*) FROM read_parquet('%s/seg/plinder_system/*.parquet') s LEFT JOIN sit i ON i.pid=upper(s.anchor_value) WHERE i.item_id IS NULL OR i.item_id<>s.item_id OR i.h<>s.base_sha256 OR i.split<>s.split" % O).fetchone()[0]
R["plinder_seg_by_split"] = dict(con.execute("SELECT split, count(*) FROM read_parquet('%s/seg/plinder_system/*.parquet') GROUP BY 1" % O).fetchall())
R["ppi_seg_by_split"] = dict(con.execute("SELECT split, count(*) FROM read_parquet('%s/seg/ppi_interface/*.parquet') GROUP BY 1" % O).fetchall())
R["seg_license_ids"] = {k: con.execute("SELECT license_id, evidence_level, count(*) FROM read_parquet('%s/seg/%s/*.parquet') GROUP BY 1,2" % (O, k)).fetchall() for k in ("ppi_interface", "plinder_system")}
R["seconds"] = round(time.time() - t0, 1)
json.dump(R, open(OUT, "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
