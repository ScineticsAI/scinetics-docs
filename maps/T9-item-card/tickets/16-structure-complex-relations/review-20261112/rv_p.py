"""Reviewer check of conformer3d-pubchem-3d: ledger from L1 + hash subset + pack tables, segment checks, coordinate share, controls. Counts only."""
import duckdb, pyarrow.parquet as pq, glob, json, sys, time, re
O = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-16-facets-20261112"; C = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111"
OUT = sys.argv[1]; R = {}; t0 = time.time()
con = duckdb.connect(); con.execute("PRAGMA threads=14; PRAGMA memory_limit='56GB'; PRAGMA temp_directory='/nas/nas5/users/wzc/datasets/_t9-16-review-tmp'")
cat = pq.read_table("/nas/nas3/users/wzc/datasets/_catalog-v3-draft/units.parquet", columns=["unit_id", "dataset", "v3_unit", "records"]).to_pylist()
us = [r for r in cat if r["dataset"] == "pubchem-3d"]
R["catalog_units"] = len(us); R["catalog_records"] = sum(r["records"] for r in us)
con.execute("CREATE TABLE um(unit_id VARCHAR, v3 VARCHAR)")
con.executemany("INSERT INTO um VALUES (?,?)", [(r["unit_id"], r["v3_unit"]) for r in us])
rf = [f for r in us for f in sorted(glob.glob(r["v3_unit"] + "/records/part-*.parquet"))]
xf = [r["v3_unit"] + "/index.parquet" for r in us]
con.execute("CREATE TABLE rec AS SELECT regexp_replace(filename, '/records/part-[0-9]+\\.parquet$', '') u3, record_id, source_record_id cid, n_atoms FROM read_parquet(%r, filename=true)" % rf)
con.execute("CREATE TABLE ix AS SELECT regexp_replace(filename, '/index\\.parquet$', '') u3, record_id, unit_row FROM read_parquet(%r, filename=true)" % xf)
R["l1_rows"] = con.execute("SELECT count(*) FROM rec").fetchone()[0]; R["index_rows"] = con.execute("SELECT count(*) FROM ix").fetchone()[0]
R["l1_distinct_record_id"] = con.execute("SELECT count(DISTINCT record_id) FROM rec").fetchone()[0]
R["l1_atoms_total"] = con.execute("SELECT sum(n_atoms) FROM rec").fetchone()[0]
R["l1_distinct_cid"] = con.execute("SELECT count(DISTINCT cid) FROM rec").fetchone()[0]
con.execute("CREATE TABLE r2 AS SELECT um.unit_id, ix.unit_row, rec.record_id, rec.cid, rec.n_atoms FROM rec JOIN ix USING (u3, record_id) JOIN um ON um.v3 = rec.u3")
R["joined_rows"] = con.execute("SELECT count(*), count(DISTINCT (unit_id, unit_row)) FROM r2").fetchone()
con.execute("CREATE TABLE it AS SELECT anchor_value::BIGINT cid, item_id, content_sha256 h, split FROM read_parquet('%s/items/build3/*.parquet')" % C)
con.execute("CREATE TABLE held AS SELECT cid::BIGINT cid FROM read_parquet('%s/patch/isolation_hold/held_cids.parquet') UNION SELECT cid::BIGINT FROM read_parquet('%s/patch/isolation_hold/held_dev_test.parquet')" % (C, C))
con.execute("CREATE TABLE prot AS SELECT inchikey FROM read_parquet('%s/patch/isolation_hold/protected_keys.parquet')" % C)
con.execute("CREATE TABLE ai AS SELECT cid::BIGINT cid, inchikey FROM read_parquet('%s/anchor_index/*.parquet')" % C)
con.execute("""CREATE TABLE s0 AS SELECT r.*, (r.n_atoms > 0 AND (('0x' || substr(sha256('conf3d|' || r.cid), 1, 8))::BIGINT) % 4 = 0) insub, i.item_id, (h.cid IS NOT NULL) held
  FROM r2 r LEFT JOIN it i ON i.cid = r.cid::BIGINT LEFT JOIN held h ON h.cid = r.cid::BIGINT""")
con.execute("""CREATE TABLE s1 AS SELECT *, CASE WHEN NOT insub THEN 5 WHEN item_id IS NULL THEN 2 WHEN held THEN 4 ELSE 0 END st0 FROM s0""")
con.execute("""CREATE TABLE s2 AS SELECT unit_id, unit_row, record_id, cid, n_atoms, item_id, CASE WHEN st0 = 0 THEN (CASE WHEN row_number() OVER (PARTITION BY item_id ORDER BY record_id) = 1 THEN 1 ELSE 6 END) ELSE st0 END st FROM s1""")
R["my_states"] = dict(con.execute("SELECT st, count(*) FROM s2 GROUP BY 1 ORDER BY 1").fetchall())
con.execute("CREATE TABLE led AS SELECT unit_id, unit_row, state FROM read_parquet('%s/ledger/conformer3d-pubchem-3d/*.parquet')" % O)
R["ledger_rows"] = con.execute("SELECT count(*), count(DISTINCT (unit_id, unit_row)) FROM led").fetchone()
R["ledger_states"] = dict(con.execute("SELECT state, count(*) FROM led GROUP BY 1 ORDER BY 1").fetchall())
R["ledger_vs_mine_disagree"] = con.execute("SELECT count(*) FROM s2 JOIN led USING (unit_id, unit_row) WHERE s2.st <> led.state").fetchone()[0]
R["ledger_keys_not_in_L1"] = con.execute("SELECT count(*) FROM led WHERE NOT EXISTS (SELECT 1 FROM s2 WHERE s2.unit_id=led.unit_id AND s2.unit_row=led.unit_row)").fetchone()[0]
R["L1_keys_not_in_ledger"] = con.execute("SELECT count(*) FROM s2 WHERE NOT EXISTS (SELECT 1 FROM led WHERE s2.unit_id=led.unit_id AND s2.unit_row=led.unit_row)").fetchone()[0]
# segment
sf = glob.glob(O + "/seg/conformer3d-pubchem-3d/*.parquet"); R["seg_files"] = len(sf)
con.execute("CREATE TABLE seg AS SELECT item_id, anchor_value, base_sha256, split, append_text, append_sha256, n_bytes, src_record_id, n_atoms, n_heavy, n_kept, truncated, license_id, evidence_level FROM read_parquet(%r)" % sf)
R["seg_rows"] = con.execute("SELECT count(*), count(DISTINCT item_id), count(DISTINCT src_record_id) FROM seg").fetchone()
R["seg_vs_my_state1"] = con.execute("SELECT count(*) FROM seg s JOIN s2 ON s2.record_id = s.src_record_id AND s2.st = 1 AND s2.item_id = s.item_id AND s2.cid::VARCHAR = s.anchor_value").fetchone()[0]
R["my_state1_not_in_seg"] = con.execute("SELECT count(*) FROM s2 WHERE st=1 AND record_id NOT IN (SELECT src_record_id FROM seg)").fetchone()[0]
R["seg_base_split_ok"] = con.execute("SELECT count(*) FROM seg s JOIN it i ON i.item_id = s.item_id WHERE i.h = s.base_sha256 AND i.split = s.split").fetchone()[0]
R["seg_sha_bytes_ok"] = con.execute("SELECT count(*) FROM seg WHERE sha256(append_text) = append_sha256 AND strlen(append_text) >= 1 AND octet_length(encode(append_text)) = n_bytes").fetchone()[0]
R["seg_n_atoms_equals_L1"] = con.execute("SELECT count(*) FROM seg s JOIN r2 ON r2.record_id = s.src_record_id AND r2.n_atoms = s.n_atoms").fetchone()[0]
R["seg_held_cid"] = con.execute("SELECT count(*) FROM seg s JOIN held h ON h.cid = s.anchor_value::BIGINT").fetchone()[0]
R["seg_any_anchor_ik_protected"] = con.execute("SELECT count(DISTINCT s.item_id) FROM seg s JOIN ai a ON a.cid = s.anchor_value::BIGINT JOIN prot p ON p.inchikey = a.inchikey").fetchone()[0]
R["control_all_L1_records_whose_cid_has_protected_anchor_key"] = con.execute("SELECT count(*) FROM r2 JOIN (SELECT DISTINCT a.cid FROM ai a JOIN prot p ON p.inchikey=a.inchikey) x ON x.cid = r2.cid::BIGINT").fetchone()[0]
R["control_held_records_in_subset(my st=4)"] = R["my_states"].get(4)
R["control_protected_key_cid_records_in_subset_not_held"] = con.execute("SELECT count(*) FROM s2 JOIN (SELECT DISTINCT a.cid FROM ai a JOIN prot p ON p.inchikey=a.inchikey) x ON x.cid = s2.cid::BIGINT WHERE s2.st = 1").fetchone()[0]
R["seg_split"] = dict(con.execute("SELECT split, count(*) FROM seg GROUP BY 1").fetchall())
R["seg_license_ev"] = con.execute("SELECT license_id, evidence_level, count(*) FROM seg GROUP BY 1,2").fetchall()
# shares
sh = con.execute("SELECT sum(n_bytes), sum(n_atoms), sum(n_heavy), sum(n_kept), sum(truncated::INT), sum((n_heavy > 64)::INT), max(n_kept) FROM seg").fetchone()
R["seg_totals"] = dict(zip(["bytes", "atoms_of_rendered_records", "heavy_of_rendered", "kept_coordinate_lines", "truncated_rows", "rows_gt64_heavy", "max_kept"], sh))
R["share"] = dict(items_with_facet=R["seg_rows"][0], cids_in_L1=R["l1_distinct_cid"], cids_in_hash_subset=con.execute("SELECT count(DISTINCT cid) FROM s0 WHERE insub").fetchone()[0],
                  atoms_total_L1=R["l1_atoms_total"], atoms_of_subset_cids_all_conformers=con.execute("SELECT sum(n_atoms) FROM s0 WHERE insub").fetchone()[0],
                  atoms_of_all_records_of_rendered_cids=con.execute("SELECT sum(n_atoms) FROM s0 WHERE cid IN (SELECT anchor_value::BIGINT FROM seg)").fetchone()[0] if False else None)
R["share"]["records_per_cid_mean"] = R["l1_rows"] / R["l1_distinct_cid"]
R["share"]["heavy_atoms_in_L1_unknown(cap and hydrogens)"] = "see seg_totals"
R["seconds"] = round(time.time() - t0, 1)
json.dump(R, open(OUT, "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
