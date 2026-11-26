"""Reviewer's own recomposition of ppi_interface and plinder_system for ALL entries (pure Python composer through ops/l1_v3/reader.py for PPIRef; L1 v2 payload tables for PLINDER).
Counts only. usage: rv_b.py OUT.json"""
import os, sys, json, re, time, collections
os.environ["L1_V3_CATALOG"] = "/nas/nas3/users/wzc/datasets/_catalog-v3-draft"
sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import duckdb, pyarrow.parquet as pq
from ops.l1_v3 import reader as RD
O = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-16-facets-20261112"
ST = "/nas/nas6/users/wzc/datasets/training-items-v1/struct-pack-s20261111"
PROT = "/nas/nas3/users/wzc/datasets/three-pools-v1/screen-v1/protected"
OUT = sys.argv[1]; R = {}; t0 = time.time()
con = duckdb.connect(); con.execute("PRAGMA threads=12; PRAGMA memory_limit='40GB'")
prot = set(x.upper() for x in json.load(open(PROT + "/pdb_ids.json")))
R["protected_ids"] = len(prot)
# pack side
con.execute("""CREATE TABLE sit AS SELECT upper(anchor_value) pid, item_id, content_sha256 h, split FROM read_parquet('%s/items/B/struct-pack-v1/*.parquet')""" % ST)
R["struct_items"] = con.execute("SELECT count(*), count(DISTINCT pid) FROM sit").fetchone()
hold = set(r[0] for r in con.execute("SELECT upper(replace(item_id,'B:pdb:','')) FROM read_parquet('%s/patch/hold/isolation_hold.parquet')" % ST).fetchall())
R["hold_ids"] = len(hold); R["protected_minus_hold"] = len(prot - hold); R["hold_minus_protected"] = len(hold - prot)
R["protected_not_struct_item"] = len([p for p in prot if not con.execute("SELECT 1 FROM sit WHERE pid=?", [p]).fetchone()])
items = {r[0]: r for r in con.execute("SELECT pid, item_id, h, split FROM sit").fetchall()}
pitems = {r[0]: r for r in con.execute("SELECT upper(anchor_value), item_id, content_sha256, split FROM read_parquet('%s/patch/items/B/struct-pack-v2-protected/*.parquet')" % ST).fetchall()}
R["patch_items_v2_protected"] = len(pitems)
# ---------------- PPIRef ----------------
cat = pq.read_table("/nas/nas3/users/wzc/datasets/_catalog-v3-draft/units.parquet", columns=["dataset", "v3_unit", "records"]).to_pylist()
units = [(r["v3_unit"], r["records"]) for r in cat if r["dataset"] == "ppiref"]
R["ppi_units"] = len(units); R["ppi_catalog_records"] = sum(n for _, n in units)
ent = collections.defaultdict(list); kinds = collections.Counter(); nrec = 0; mism = collections.Counter(); ex_mark = []
recs_ids = []
for u, n in units:
    got = 0
    for tb in RD.scan_unit(u, columns=["record_id", "record_kind", "source_uri", "source_record_id", "pdb_id", "n_atoms", "chains"]):
        d = tb.to_pydict(); got += tb.num_rows
        for rid, k, su, srid, pid, na, ch in zip(d["record_id"], d["record_kind"], d["source_uri"], d["source_record_id"], d["pdb_id"], d["n_atoms"], d["chains"]):
            kinds[k] += 1; nrec += 1
            m = re.search(r"/ppiref/([^/]+)/", su); var = m.group(1) if m else "?"
            fn = su.rsplit("/", 1)[-1]
            if k == "structure":
                mm = re.search(r"_([^_]+)_([^_]+)$", srid or ""); c1, c2 = (mm.group(1), mm.group(2)) if mm else ("?", "?")
                fid = re.match(r"^([0-9a-zA-Z]{4})", fn).group(1).upper()
                p = (pid or "").upper()
                if p and p != fid: mism["pdb_id_field_vs_filename"] += 1
                p = p or fid
                if ch is None or len(ch) != 2: mism["chains_len_not_2"] += 1
                else:
                    if (ch[0]["auth_asym_id"], ch[1]["auth_asym_id"]) != (c1, c2): mism["chain_order_vs_filename"] += 1
                nr = " + ".join(str(c["n_residues"]) for c in ch) if ch else "?"
                line = "- %s: chains %s+%s: %s interface residues, %s atoms" % (var, c1, c2, nr, na)
                ent[p].append((var, c1, c2, rid, line))
            else:
                mk = re.match(r"^\.?([0-9a-zA-Z]{4})", fn)
                if k == "source-status-marker" and mk:
                    ent[mk.group(1).upper()].append((var, "", "", rid, "- %s: no protein-protein interface" % var))
                else:
                    mism["unparsed_non_structure_" + k] += 1
                if len(ex_mark) < 3 and k == "source-status-marker": ex_mark.append(fn)
    if got != n: mism["unit_count_vs_catalog"] += 1
R["ppi_records_scanned"] = nrec; R["ppi_kinds"] = dict(kinds); R["ppi_mismatch_counters"] = dict(mism); R["marker_filename_examples"] = ex_mark
R["ppi_entries_with_rows"] = len(ent)
head = "PPIRef interface files for this entry (interface residues within the variant's distance cutoff; coordinates not repeated here):\n"
CAP = 64
own = {}; st = collections.Counter(); ledg = {}
for p, rows in ent.items():
    rows.sort(key=lambda r: (r[0], r[1], r[2], r[3]))
    kept = rows[:CAP]
    t = head + "\n".join(r[4] for r in kept) + "\n" + ("(%d more lines omitted)\n" % (len(rows) - CAP) if len(rows) > CAP else "")
    own[p] = (t, len(rows), len(kept))
seg = con.execute("SELECT anchor_value, item_id, append_text, base_sha256, n_kept, truncated, split FROM read_parquet('%s/seg/ppi_interface/*.parquet')" % O).fetchall()
R["ppi_seg_rows"] = len(seg); R["ppi_seg_distinct_anchor"] = len(set(r[0] for r in seg))
bad = 0; missing = 0; base_bad = 0; split_bad = 0; held_hit = 0; prot_hit = 0; noitem_hit = 0
segset = set()
for a, iid, txt, bsha, nk, tr, sp in seg:
    segset.add(a.upper())
    o = own.get(a.upper())
    if o is None: missing += 1
    elif o[0] != txt: bad += 1
    it = items.get(a.upper()) or pitems.get(a.upper())
    if it is None: noitem_hit += 1
    else:
        if it[1] != iid: base_bad += 1
        if (items.get(a.upper()) or [None]*4)[2] != bsha: base_bad += 1000000
        if it[3] != sp: split_bad += 1
    if a.upper() in hold: held_hit += 1
    if a.upper() in prot: prot_hit += 1
R["ppi_compare"] = dict(seg_text_differs=bad, seg_entry_not_in_my_composition=missing, base_or_item_mismatch=base_bad, split_mismatch=split_bad, seg_in_hold=held_hit, seg_in_protected=prot_hit, seg_not_a_struct_item=noitem_hit)
# which entries should have been rendered under my rule
exp = [p for p in own if p in items and p not in hold and p not in prot]
R["ppi_expected_entries"] = len(exp); R["ppi_expected_not_in_seg"] = len([p for p in exp if p not in segset])
R["ppi_entries_no_item"] = len([p for p in own if p not in items and p not in pitems])
R["ppi_entries_held_or_protected_with_rows(control)"] = len([p for p in own if p in hold or p in prot]); R["ppi_held_entries_with_seg(control)"] = len([p for p in own if (p in hold or p in prot) and p in segset])
# own ledger
tot = sum(v[1] for v in own.values())
cut = sum(max(0, v[1] - CAP) for p, v in own.items() if p in exp)
R["ppi_my_ledger"] = dict(records_in_entries=tot, rendered=sum(v[2] for p, v in own.items() if p in exp), cut_by_cap=cut,
                          held_or_protected=sum(v[1] for p, v in own.items() if (p in hold or p in prot) and p in items), no_item=sum(v[1] for p, v in own.items() if p not in items))
R["ppi_my_ledger"]["sum"] = R["ppi_my_ledger"]["rendered"] + cut + R["ppi_my_ledger"]["held_or_protected"] + R["ppi_my_ledger"]["no_item"]
# worker's ledger vs mine: record_id sets
led = con.execute("SELECT count(*), count(DISTINCT record_id) FROM read_parquet('%s/ledger/ppi_interface/records.parquet')" % O).fetchone()
R["ppi_ledger_rows_distinct"] = led
allrid = set(r[3] for v in ent.values() for r in v)
con.execute("CREATE TABLE ppiled AS SELECT record_id, state FROM read_parquet('%s/ledger/ppi_interface/records.parquet')" % O)
lid = set(r[0] for r in con.execute("SELECT record_id FROM ppiled").fetchall())
R["ppi_ledger_minus_mine"] = len(lid - allrid); R["ppi_mine_minus_ledger"] = len(allrid - lid)
# rows with no usable pdb id -> not in any entry
R["ppi_records_not_in_my_entries"] = nrec - len(allrid)
# residue-count semantics: does n_residues equal the number of distinct residues of that chain in the atoms child? (n=40 records, reader.children)
import random
random.seed(11)
sample_ids = random.sample(sorted(allrid), 40); ok = 0; tested = 0
for rid in sample_ids:
    rec = RD.read_record(rid)
    if rec.get("record_kind") != "structure": continue
    at = RD.children(rid, "atoms").to_pydict(); cols = list(at)
    ch = rec["chains"]; tested += 1
    cc = [c for c in cols if "chain" in c]; rc = [c for c in cols if "res" in c and ("seq" in c or "num" in c or "id" in c)]
    if not (cc and rc): R.setdefault("atoms_cols", cols); continue
    S = collections.defaultdict(set)
    for a_, b_ in zip(at[cc[0]], at[rc[0]]): S[a_].add(b_)
    if all(len(S.get(c["auth_asym_id"], ())) == c["n_residues"] for c in ch): ok += 1
R["ppi_residue_semantics_sample"] = dict(tested=tested, chain_residue_counts_match_atoms=ok, cols_used=(cc[:1], rc[:1]) if tested else None)
json.dump(R, open(OUT, 'w'), indent=1, default=str)
# 300-entry reader replay: re-read the member records of sampled seg entries with read_record and recompose
random.seed(7)
samp = random.sample(seg, 300); mm = 0
for a, iid, txt, *_ in samp:
    lines = []
    for var, c1, c2, rid, ln in sorted(ent[a.upper()], key=lambda r: (r[0], r[1], r[2], r[3])):
        rec = RD.read_record(rid, columns=["record_kind", "source_uri", "source_record_id", "n_atoms", "chains"])
        m_ = re.search(r"/ppiref/([^/]+)/", rec["source_uri"]); v_ = m_.group(1) if m_ else "?"
        if rec["record_kind"] == "structure":
            nr = " + ".join(str(c["n_residues"]) for c in rec["chains"])
            mm_ = re.search(r"_([^_]+)_([^_]+)$", rec["source_record_id"] or "")
            lines.append("- %s: chains %s+%s: %s interface residues, %s atoms" % (v_, mm_.group(1) if mm_ else "?", mm_.group(2) if mm_ else "?", nr, rec["n_atoms"]))
        else:
            lines.append("- %s: no protein-protein interface" % v_)
    t = head + "\n".join(lines[:CAP]) + "\n" + ("(%d more lines omitted)\n" % (len(lines) - CAP) if len(lines) > CAP else "")
    mm += int(t != txt)
R["ppi_read_record_replay"] = dict(n=300, differ=mm, seed=7)
# share represented
tot_atoms = con.execute("SELECT 0").fetchone()
R["ppi_share"] = dict(records=nrec, structures=kinds.get("structure", 0), markers=kinds.get("source-status-marker", 0), lines_rendered=R["ppi_my_ledger"]["rendered"], cut=cut,
                      share_records_in_bodies=R["ppi_my_ledger"]["rendered"] / nrec, share_structure_records_in_bodies="see ledger")
R["ppi_seconds"] = round(time.time() - t0, 1)
json.dump(R, open(OUT, "w"), indent=1, default=str)
# ---------------- PLINDER ----------------
S = "/nas/nas2/users/wzc/datasets/source-3361f6950cf1/l1/20261101/"
PU = "/nas/nas5/users/wzc/datasets/_t9-16-work/plinder_units.parquet"
ua = con.execute("SELECT unit FROM '%s' WHERE source_uri LIKE '%%/index/annotation_table.parquet'" % PU).fetchall()
ul = con.execute("SELECT unit FROM '%s' WHERE source_uri LIKE '%%/index/ligand_affinity.parquet'" % PU).fetchall()
R["plinder_unit_counts"] = (len(ua), len(ul))
ann = con.execute("""SELECT record_id, upper(payload.entry_pdb_id), payload.system_id, payload.ligand_id, payload.system_type, payload.system_receptor_type, payload.system_num_protein_chains,
   payload.system_num_ligand_chains, payload.system_num_interactions, payload.ligand_ccd_code, payload.ligand_num_heavy_atoms, payload.ligand_molecular_weight, payload.ligand_qed, payload.ligand_is_covalent,
   payload.system_pass_validation_criteria FROM read_parquet('%s%s/records/part-*.parquet')""" % (S, ua[0][0])).fetchall()
aff = {r[0]: r[1:] for r in con.execute("SELECT payload.ligand_id, payload.ligand_binding_affinity, payload.ligand_binding_affinity_endpoint, payload.ligand_binding_affinity_measurement_count FROM read_parquet('%s%s/records/part-*.parquet')" % (S, ul[0][0])).fetchall()}
R["plinder_ann_rows"] = len(ann); R["plinder_aff_rows"] = len(aff)
annlig = set(a[3] for a in ann)
R["plinder_aff_not_in_ann"] = len(set(aff) - annlig); R["plinder_ann_not_in_aff"] = len(annlig - set(aff))
R["plinder_aff_with_value"] = sum(1 for v in aff.values() if v[0] is not None)
# does ligand_id start with the entry pdb id? (join-key sanity)
R["plinder_ligid_prefix_ne_entry"] = sum(1 for a in ann if not a[3].lower().startswith(a[1].lower()))
R["plinder_systemid_prefix_ne_entry"] = sum(1 for a in ann if not a[2].lower().startswith(a[1].lower()))
def nz(v, f="%s"): return f % v if v is not None else "?"
pe = collections.defaultdict(list)
for rid, pid, sid, lid, stype, rtype, npc, nlc, ninter, ccd, nha, mw, qed, cov, pas in ann:
    ln = "- system %s (%s, receptor %s, %s protein chains, %s ligand chains, %s interactions): ligand %s (%s heavy atoms, MW %s, QED %s, %s)" % (
        sid, stype, rtype, npc, nlc, ninter, ccd or "?", (str(nha) if nha is not None else "?"), nz(mw, "%.1f"), nz(qed, "%.2f"), "covalent" if cov else "non-covalent")
    a_ = aff.get(lid)
    if a_ and a_[0] is not None:
        ln += "; binding affinity %.2f (%s, %s measurements, as stored in PLINDER)" % (a_[0], a_[1] or "?", a_[2] if a_[2] is not None else "?")
    ln += "; passes PLINDER validation" if pas else "; fails PLINDER validation"
    pe[pid].append((sid, lid, rid, ln))
headp = "PLINDER systems of this entry (annotation computed from the experimental structure by PLINDER; ligand rows):\n"; CAPP = 32
ownp = {}
for p, rows in pe.items():
    rows.sort(key=lambda r: (r[0], r[1], r[2])); k = rows[:CAPP]
    ownp[p] = (headp + "\n".join(r[3] for r in k) + "\n" + ("(%d more lines omitted)\n" % (len(rows) - CAPP) if len(rows) > CAPP else ""), len(rows), len(k))
segp = con.execute("SELECT anchor_value, item_id, append_text, base_sha256, split FROM read_parquet('%s/seg/plinder_system/*.parquet')" % O).fetchall()
bad = missing = bb = 0; spp = set()
for a, iid, txt, bsha, sp in segp:
    spp.add(a.upper()); o = ownp.get(a.upper())
    if o is None: missing += 1
    elif o[0] != txt: bad += 1
    it = items.get(a.upper())
    if it is None or it[1] != iid or it[2] != bsha or it[3] != sp: bb += 1
R["plinder_compare"] = dict(seg_rows=len(segp), seg_text_differs=bad, not_in_mine=missing, base_item_split_mismatch=bb, seg_in_hold=sum(1 for r in segp if r[0].upper() in hold), seg_in_protected=sum(1 for r in segp if r[0].upper() in prot))
expp = [p for p in ownp if p in items and p not in hold and p not in prot]
R["plinder_entries"] = len(ownp); R["plinder_expected"] = len(expp); R["plinder_expected_not_in_seg"] = len([p for p in expp if p not in spp])
R["plinder_no_item"] = len([p for p in ownp if p not in items]); R["plinder_held_with_rows(control)"] = len([p for p in ownp if p in hold or p in prot])
R["plinder_held_with_seg(control)"] = len([p for p in ownp if (p in hold or p in prot) and p in spp])
rend = sum(v[2] for p, v in ownp.items() if p in expp); cutp = sum(v[1] - v[2] for p, v in ownp.items() if p in expp)
R["plinder_my_ledger"] = dict(rendered=rend, cut=cutp, held=sum(v[1] for p, v in ownp.items() if (p in hold or p in prot) and p in items), no_item=sum(v[1] for p, v in ownp.items() if p not in items))
R["plinder_my_ledger"]["sum"] = sum(R["plinder_my_ledger"].values())
R["plinder_aff_in_rendered_lines"] = sum(1 for p in expp for r in sorted(pe[p], key=lambda r: (r[0], r[1], r[2]))[:CAPP] if "binding affinity" in r[3])
R["plinder_aff_value_rows_total"] = R["plinder_aff_with_value"]
led = dict(con.execute("SELECT state, count(*) FROM read_parquet('%s/ledger/plinder_system/records.parquet') GROUP BY 1" % O).fetchall())
R["plinder_worker_ledger_states"] = led
lidset = set(r[0] for r in con.execute("SELECT record_id FROM read_parquet('%s/ledger/plinder_system/records.parquet')" % O).fetchall())
R["plinder_ledger_vs_ann_ids"] = dict(ledger=len(lidset), ann=len(ann), ledger_minus_ann=len(lidset - set(a[0] for a in ann)), ann_minus_ledger=len(set(a[0] for a in ann) - lidset))
R["plinder_seconds"] = round(time.time() - t0, 1)
json.dump(R, open(OUT, "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
