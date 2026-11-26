"""Entry-level facets on struct-pack items (anchor B:pdb:<ID>): `ppi_interface` (PPIRef) and `plinder_system` (PLINDER index tables).
usage: struct_facets.py KIND WORK OUT THREADS MEM_GIB      KIND = ppi_interface | plinder_system
Reads only L1 record columns (no atom coordinates are read or rendered). Catalog/readers: ppiref units from CATALOG (explicit path in t16lib), PLINDER units from
WORK/plinder_units.parquet (plinder_units.py over /nas/nas2/.../source-3361f6950cf1/l1/20261101).
ppi_interface line per PPIRef file:  "- <variant>: chains <A>+<B>: <n1> + <n2> interface residues, <n> atoms"   (cap 64 lines per entry, order variant, chain pair)
                      per status marker (.noppi): "- <variant>: no protein-protein interface"
plinder_system line per (system, ligand) row of annotation_table joined to ligand_affinity (cap 32 lines per entry, order system_id, ligand_id).
Held: entries in struct-pack patch/hold (protected PDB id), protected PDB ids (screen-v1 pdb_ids.json), entries not in struct-pack (no_item).
Ledger states: 1 rendered, 2 no_item, 3 held, 4 cut_by_cap, 5 screen_hit (text13/secret/pdb-id), 6 other (unused)."""
import duckdb, glob, json, os, re, sys, time
import pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t16lib as L
sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
from ops.pool_mvp_v1 import screen_v1 as S

kind, work, out, thr, mem = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
for d in ("seg/" + kind, "ledger/" + kind, "stats"):
    os.makedirs(out + "/" + d, exist_ok=True)
con = duckdb.connect(); con.execute("PRAGMA threads=%d; PRAGMA memory_limit='%dGB'; PRAGMA temp_directory='%s/_tmp_%s'" % (thr, mem, work, kind))
T0 = time.time(); R = {"catalog": L.CATALOG}
H = "CASE WHEN typeof(content_sha256) = 'BLOB' THEN lower(hex(content_sha256)) ELSE content_sha256 END"
con.execute("""CREATE TABLE sit AS SELECT upper(anchor_value) pid, arg_max(item_id, prio) item_id, arg_max(h, prio) base_sha256, arg_max(split, prio) split, arg_max(rv, prio) rv FROM (
  SELECT anchor_value, item_id, %s h, split, recipe_version::VARCHAR rv, 1 prio FROM read_parquet('%s/items/B/struct-pack-v1/*.parquet')
  UNION ALL SELECT anchor_value, item_id, %s, split, recipe_version::VARCHAR, 2 FROM read_parquet('%s/patch/items/B/struct-pack-v2-protected/*.parquet')) GROUP BY 1""" % (H, L.STRUCT, H, L.STRUCT))
con.execute("CREATE TABLE hold AS SELECT upper(replace(item_id, 'B:pdb:', '')) pid FROM read_parquet('%s/patch/hold/isolation_hold.parquet')" % L.STRUCT)
prot = set(x.upper() for x in json.load(open(L.PROTECTED + "/pdb_ids.json")))
con.execute("CREATE TABLE prot AS SELECT * FROM (VALUES %s) t(pid)" % ",".join("('%s')" % p for p in sorted(prot)))
R["items"] = con.execute("SELECT count(*) FROM sit").fetchone()[0]; R["hold"] = con.execute("SELECT count(*) FROM hold").fetchone()[0]

if kind == "ppi_interface":
    units = [r["v3_unit"] for r in pq.read_table(L.CATALOG, columns=["dataset", "v3_unit"]).to_pylist() if r["dataset"] == "ppiref"]
    R["units"] = len(units)
    files = [f for u in sorted(units) for f in sorted(glob.glob(u + "/records/part-*.parquet"))]
    # record_id is not unique across the v3 units of ppiref (4,763,030 rows, 4,543,865 distinct ids); the ledger key is <full records file path>#<row in file> (unique: checked in finalize.py)
    con.execute("""CREATE TABLE rec AS SELECT filename || '#' || file_row_number AS record_id, record_kind, source_uri, source_record_id, pdb_id, n_atoms, chains,
        regexp_extract(source_uri, '/ppiref/([^/]+)/', 1) variant FROM read_parquet(%r, filename = true, file_row_number = true)""" % files)
    R["records"] = con.execute("SELECT count(*) FROM rec").fetchone()[0]
    R["kinds"] = dict(con.execute("SELECT record_kind, count(*) FROM rec GROUP BY 1").fetchall())
    # pdb id: structure files carry pdb_id; markers: file name .<id>.noppi or .<id>-final-tot.noppi
    con.execute("""CREATE TABLE r2 AS SELECT record_id, record_kind, variant,
        upper(coalesce(nullif(pdb_id, ''), regexp_extract(regexp_extract(source_uri, '[^/]*$'), '^[.]?([0-9a-zA-Z]{4})', 1))) pid,
        CASE WHEN record_kind = 'structure' THEN coalesce(nullif(chains[1].auth_asym_id, ''), regexp_extract(source_record_id, '_([^_]+)_([^_]+)$', 1)) END c1,
        CASE WHEN record_kind = 'structure' THEN coalesce(nullif(chains[2].auth_asym_id, ''), regexp_extract(source_record_id, '_([^_]+)_([^_]+)$', 2)) END c2,
        source_record_id sid,
        n_atoms, chains FROM rec""")
    con.execute("""CREATE TABLE lines AS SELECT record_id, record_kind, sid, pid, variant, c1, c2,
        CASE WHEN record_kind = 'structure'
          THEN '- ' || variant || ': chains ' || c1 || '+' || c2 || ': ' || coalesce(list_aggregate(list_transform(chains, x -> x.n_residues::VARCHAR), 'string_agg', ' + '), '?') || ' interface residues, ' || n_atoms || ' atoms'
          ELSE '- ' || variant || ': no protein-protein interface' END txt
        FROM r2""")
    # records without a variant in source_uri (members of the zip copies) or from '<variant>.zip!' paths are copies of files of the extracted tree (checked: 1,965,363 of 2,122,192
    # structure rows have a same-name row in the extracted tree; 156,829 do not and are NOT represented) -> ledger state 6, not rendered
    con.execute("CREATE TABLE extsid AS SELECT DISTINCT sid FROM lines WHERE record_kind = 'structure' AND NOT (variant = '' OR variant LIKE '%zip!')")
    con.execute("CREATE TABLE extmk AS SELECT DISTINCT pid FROM lines WHERE record_kind <> 'structure' AND NOT (variant = '' OR variant LIKE '%zip!')")
    # state 6 = copy of a file/marker that exists in the extracted tree; state 7 = zip-only record with no same-name file or marker in the extracted tree (in no body)
    con.execute("""CREATE TABLE copyrows AS SELECT l.record_id, l.pid, CASE WHEN (l.record_kind = 'structure' AND l.sid IN (SELECT sid FROM extsid)) OR (l.record_kind <> 'structure' AND l.pid IN (SELECT pid FROM extmk)) THEN 6 ELSE 7 END::TINYINT st
        FROM lines l WHERE l.variant = '' OR l.variant LIKE '%zip!'""")
    con.execute("CREATE TABLE dupk AS SELECT record_id FROM (SELECT record_id, row_number() OVER (PARTITION BY pid, variant, c1, c2, CASE WHEN c1 = '' THEN 'm' ELSE 's' END ORDER BY record_id) k FROM lines WHERE NOT (variant = '' OR variant LIKE '%zip!')) WHERE k > 1")
    con.execute("CREATE TABLE ranked AS SELECT *, rn ord, rn <= 64 keep FROM (SELECT *, row_number() OVER (PARTITION BY pid ORDER BY variant, c1, c2, record_id) rn FROM lines WHERE NOT (variant = '' OR variant LIKE '%zip!') AND record_id NOT IN (SELECT record_id FROM dupk))")
    R["copy_rows_not_rendered"] = con.execute("SELECT count(*) FROM copyrows").fetchone()[0]; R["duplicate_rows_in_tree"] = con.execute("SELECT count(*) FROM dupk").fetchone()[0]
    CAP = 64; head = "PPIRef interface files for this entry (interface residues within the variant's distance cutoff; coordinates not repeated here):\n"; ev = 3; lic = "ppiref"; ds = "ppiref"
    src_tbl = "ranked"
else:
    pu = "%s/plinder_units.parquet" % work
    u = lambda f: con.execute("SELECT unit FROM '%s' WHERE source_uri LIKE '%%/index/%s.parquet'" % (pu, f)).fetchone()[0]
    ROOT = "/nas/nas2/users/wzc/datasets/source-3361f6950cf1/l1/20261101/"
    ua, ul = u("annotation_table"), u("ligand_affinity")
    for nm, un in (("ann", ua), ("aff", ul)):
        con.execute("CREATE TABLE %s AS SELECT record_id, payload FROM read_parquet('%s%s/records/part-*.parquet')" % (nm, ROOT, un))
    R["units"] = {"annotation_table": ua, "ligand_affinity": ul}
    R["records"] = con.execute("SELECT (SELECT count(*) FROM ann) + (SELECT count(*) FROM aff)").fetchone()[0]
    con.execute("""CREATE TABLE ranked0 AS SELECT a.record_id, upper(a.payload.entry_pdb_id) pid, a.payload.system_id sid, a.payload.ligand_id lid,
        '- system ' || a.payload.system_id || ' (' || a.payload.system_type || ', receptor ' || a.payload.system_receptor_type || ', ' || a.payload.system_num_protein_chains || ' protein chains, '
        || a.payload.system_num_ligand_chains || ' ligand chains, ' || a.payload.system_num_interactions || ' interactions): ligand ' || coalesce(a.payload.ligand_ccd_code, '?')
        || ' (' || coalesce(a.payload.ligand_num_heavy_atoms::VARCHAR, '?') || ' heavy atoms, MW ' || coalesce(printf('%.1f', a.payload.ligand_molecular_weight), '?') || ', QED ' || coalesce(printf('%.2f', a.payload.ligand_qed), '?')
        || ', ' || CASE WHEN a.payload.ligand_is_covalent THEN 'covalent' ELSE 'non-covalent' END || ')'
        || CASE WHEN f.payload.ligand_binding_affinity IS NOT NULL THEN '; binding affinity ' || printf('%.2f', f.payload.ligand_binding_affinity) || ' (' || coalesce(f.payload.ligand_binding_affinity_endpoint, '?') || ', ' || coalesce(f.payload.ligand_binding_affinity_measurement_count::VARCHAR, '?') || ' measurements, as stored in PLINDER)' ELSE '' END
        || CASE WHEN a.payload.system_pass_validation_criteria THEN '; passes PLINDER validation' ELSE '; fails PLINDER validation' END txt
        FROM ann a LEFT JOIN aff f ON f.payload.ligand_id = a.payload.ligand_id""")
    ub = u("bindingdb_measurements")
    con.execute("CREATE TABLE bdb AS SELECT record_id, payload FROM read_parquet('%s%s/records/part-*.parquet')" % (ROOT, ub))
    R["units"]["bindingdb_measurements"] = ub
    R["records"] += con.execute("SELECT count(*) FROM bdb").fetchone()[0]
    con.execute("""CREATE TABLE meas0 AS SELECT record_id, upper(payload.pdb_id) pid, payload.ligand_het_id sid, coalesce(payload.endpoint, '') lid,
        '- ligand ' || coalesce(payload.ligand_het_id, '?') || ': ' || coalesce(payload.endpoint, '?') || ' ' || coalesce(payload.relation, '?') || ' ' || coalesce(payload.raw_value::VARCHAR, '?')
        || ' (' || coalesce(payload.value_nm::VARCHAR, '?') || ' nM' || CASE WHEN payload.pchembl IS NOT NULL THEN '; pChEMBL ' || printf('%.2f', payload.pchembl::DOUBLE) ELSE '' END || ')'
        || CASE WHEN payload.article_doi IS NOT NULL AND payload.article_doi <> '' THEN '; DOI ' || payload.article_doi ELSE '' END txt FROM bdb""")
    con.execute("""CREATE TABLE ranked AS
        SELECT record_id, pid, txt, rn ord, rn <= 32 keep FROM (SELECT *, row_number() OVER (PARTITION BY pid ORDER BY sid, lid, record_id) rn FROM ranked0)
        UNION ALL
        SELECT record_id, pid, CASE WHEN rn = 1 THEN 'BindingDB measurements for ligands of this entry (measured, as stored in PLINDER):' || chr(10) ELSE '' END || txt, 1000 + rn, rn <= 32
        FROM (SELECT *, row_number() OVER (PARTITION BY pid ORDER BY sid, lid, record_id) rn FROM meas0)""")
    con.execute("CREATE TABLE aff_used AS SELECT DISTINCT payload.ligand_id lid FROM aff")
    CAP = 32; head = "PLINDER systems of this entry (annotation computed from the experimental structure by PLINDER; ligand rows):\n"; ev = 3; lic = "plinder"; ds = "source-3361f6950cf1"
    src_tbl = "ranked"
# entries with their capped text
con.execute("""CREATE TABLE ent AS SELECT r.pid, i.item_id, i.base_sha256, i.split, i.rv, (h.pid IS NOT NULL OR p.pid IS NOT NULL) held,
    string_agg(r.txt, chr(10) ORDER BY r.ord) FILTER (WHERE r.keep) body, count(*) n_total, count(*) FILTER (WHERE r.keep) n_kept
    FROM %s r LEFT JOIN sit i ON i.pid = r.pid LEFT JOIN hold h ON h.pid = r.pid LEFT JOIN prot p ON p.pid = r.pid GROUP BY r.pid, i.item_id, i.base_sha256, i.split, i.rv, held""" % (src_tbl,))
R["entries_with_rows"] = con.execute("SELECT count(*) FROM ent").fetchone()[0]
R["entries_no_item"] = con.execute("SELECT count(*) FROM ent WHERE item_id IS NULL").fetchone()[0]
R["entries_held"] = con.execute("SELECT count(*) FROM ent WHERE item_id IS NOT NULL AND held").fetchone()[0]
SC = S.Screener(S.B + "/screen-v1")
SECRET = [re.compile(p, re.I) for p in [r"BEGIN [A-Z ]*PRIVATE KEY", r"\b(password|passwd|pwd|secret|api[_-]?key|token)\s*[=:]\s*\S", r"\bAKIA[0-9A-Z]{16}\b", r"bearer\s+[A-Za-z0-9+/=_-]{40,}"]]
PDBTOK = re.compile(r"(?<![A-Za-z0-9])([0-9][A-Za-z0-9]{3})(?![A-Za-z0-9])")
st = dict(rendered=0, screen_text13=0, screen_secret=0, screen_pdbid=0, lines_total=0, lines_kept=0, bytes=0)
bad = set(); seg = []; part = 0
q = con.execute("SELECT pid, item_id, base_sha256, split, rv, body, n_total, n_kept FROM ent WHERE item_id IS NOT NULL AND NOT held ORDER BY pid")
def flush():
    global seg, part
    if seg:
        pq.write_table(pa.Table.from_pylist(seg), "%s/seg/%s/part-%03d.parquet" % (out, kind, part), compression="zstd"); part += 1; seg = []
while True:
    rows = q.fetchmany(50000)
    if not rows:
        break
    for pid, item_id, bsha, split, rv, body, nt, nk in rows:
        t = head + body + "\n" + ("(%d more lines omitted)\n" % (nt - nk) if nt > nk else "")
        r = SC.text(t)
        own = {pid}
        if r is not None and r[0] == "HIT_EXACT": st["screen_text13"] += 1; bad.add(pid); continue
        if any(p.search(t) for p in SECRET): st["screen_secret"] += 1; bad.add(pid); continue
        if any(m.upper() in prot and m.upper() not in own for m in PDBTOK.findall(t)): st["screen_pdbid"] += 1; bad.add(pid); continue
        st["rendered"] += 1; st["lines_total"] += nt; st["lines_kept"] += nk; st["bytes"] += len(t.encode())
        seg.append(dict(item_id=item_id, anchor_ns="pdb", anchor_value=pid, kind=kind, base_sha256=bsha, base_recipe="struct-pack", base_recipe_version=str(rv), append_text=t, append_sha256=L.sha256_hex(t),
                        n_bytes=len(t.encode()), split=split, evidence_level=ev, license_id=lic, src_dataset=ds, src_record_id="", n_atoms=0, n_heavy=0, n_kept=nk, truncated=bool(nt > nk), build_id=L.BUILD_ID, seed=L.SEED))
    flush()
flush()
R["stats"] = st; R["screen_dropped_entries"] = len(bad)
if bad:
    con.execute("CREATE TABLE badp AS SELECT * FROM (VALUES %s) t(pid)" % ",".join("('%s')" % p for p in sorted(bad)))
else:
    con.execute("CREATE TABLE badp(pid VARCHAR)")
EXTRA = ("UNION ALL SELECT record_id, 6::TINYINT FROM copyrows UNION ALL SELECT record_id, 6::TINYINT FROM dupk" if kind == "ppi_interface" else "")
con.execute("""COPY (SELECT r.record_id, CASE WHEN e.item_id IS NULL THEN 2 WHEN e.held THEN 3 WHEN b.pid IS NOT NULL THEN 5 WHEN NOT r.keep THEN 4 ELSE 1 END::TINYINT state
   FROM %s r JOIN ent e ON e.pid = r.pid LEFT JOIN badp b ON b.pid = r.pid) TO '%s/ledger/%s/records.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)""" % (src_tbl, out, kind))
if EXTRA:
    con.execute("COPY (SELECT record_id, st state FROM copyrows UNION ALL SELECT record_id, 8::TINYINT FROM dupk) TO '%s/ledger/%s/copies.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)" % (out, kind))
R["ledger_states"] = dict(con.execute("SELECT state, count(*) FROM read_parquet('%s/ledger/%s/*.parquet') GROUP BY 1" % (out, kind)).fetchall())
R["ledger_rows"] = sum(R["ledger_states"].values())
if kind == "plinder_system":
    R["note"] = "ledger covers annotation_table rows; ligand_affinity rows (%s) are joined into the lines, counted as cited (not a separate state)" % con.execute("SELECT count(*) FROM aff").fetchone()[0]
R["seconds"] = round(time.time() - T0, 1)
json.dump(R, open("%s/stats/%s.json" % (out, kind), "w"), indent=1, default=str); print(json.dumps(R, default=str)[:2500])
