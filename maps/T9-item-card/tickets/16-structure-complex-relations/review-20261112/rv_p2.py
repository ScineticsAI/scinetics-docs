import duckdb, glob, json, sys, os
O = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-16-facets-20261112"; C = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111"; W = "/nas/nas5/users/wzc/datasets/_t9-16-review-tmp/p"
OUT = sys.argv[1]; R = {}
con = duckdb.connect(); con.execute("PRAGMA threads=12; PRAGMA memory_limit='48GB'; PRAGMA temp_directory='%s/tmp2'" % W)
tot = [t for f in glob.glob(W + "/tot_*.json") for t in json.load(open(f))]
R["units"] = len(tot); R["l1_rows"] = sum(t[1] for t in tot); R["rows_distinct_unit_row_sum"] = sum(t[3] for t in tot); R["join_rows_sum"] = sum(t[2] for t in tot); R["atoms_total"] = sum(t[4] or 0 for t in tot)
R["subset_records"] = sum(t[5] or 0 for t in tot); R["subset_atoms_all_conformers"] = sum(t[6] or 0 for t in tot); R["bad_atoms_rows"] = sum(t[7] or 0 for t in tot)
con.execute("CREATE TABLE sub AS SELECT * FROM read_parquet('%s/sub_*.parquet')" % W)
con.execute("CREATE TABLE it AS SELECT anchor_value::BIGINT cid, item_id, content_sha256 h, split FROM read_parquet('%s/items/build3/*.parquet')" % C)
con.execute("CREATE TABLE held AS SELECT cid::BIGINT cid FROM read_parquet('%s/patch/isolation_hold/held_cids.parquet') UNION SELECT cid::BIGINT FROM read_parquet('%s/patch/isolation_hold/held_dev_test.parquet')" % (C, C))
con.execute("CREATE TABLE prot AS SELECT inchikey FROM read_parquet('%s/patch/isolation_hold/protected_keys.parquet')" % C)
con.execute("CREATE TABLE ai AS SELECT cid::BIGINT cid, inchikey FROM read_parquet('%s/anchor_index/*.parquet')" % C)
con.execute("CREATE TABLE pk AS SELECT DISTINCT a.cid FROM ai a JOIN prot p ON p.inchikey = a.inchikey")
con.execute("CREATE TABLE s1 AS SELECT s.*, i.item_id, (h.cid IS NOT NULL) held, (pk.cid IS NOT NULL) pkey FROM sub s LEFT JOIN it i ON i.cid = s.cid::BIGINT LEFT JOIN held h ON h.cid = s.cid::BIGINT LEFT JOIN pk ON pk.cid = s.cid::BIGINT")
con.execute("CREATE TABLE s2 AS SELECT *, CASE WHEN item_id IS NULL THEN 2 WHEN held THEN 4 ELSE 0 END st0 FROM s1")
con.execute("CREATE TABLE s3 AS SELECT *, CASE WHEN st0 = 0 THEN (CASE WHEN row_number() OVER (PARTITION BY item_id ORDER BY record_id) = 1 THEN 1 ELSE 6 END) ELSE st0 END st FROM s2")
R["my_subset_states"] = dict(con.execute("SELECT st, count(*) FROM s3 GROUP BY 1 ORDER BY 1").fetchall())
R["my_state5_not_in_subset"] = R["l1_rows"] - R["subset_records"] - R["bad_atoms_rows"]
con.execute("CREATE TABLE led AS SELECT unit_id, unit_row, state FROM read_parquet('%s/ledger/conformer3d-pubchem-3d/*.parquet')" % O)
R["ledger_rows_distinct_keys"] = con.execute("SELECT count(*), count(DISTINCT (unit_id, unit_row)) FROM led").fetchone()
R["ledger_states"] = dict(con.execute("SELECT state, count(*) FROM led GROUP BY 1 ORDER BY 1").fetchall())
R["ledger_rows_per_unit_ne_L1_records"] = con.execute("SELECT count(*) FROM (SELECT unit_id, count(*) n FROM led GROUP BY 1) l JOIN (SELECT unnest(?) AS j) ON false", [[]]).fetchone()[0] if False else None
tu = {t[0]: t[1] for t in tot}
con.execute("CREATE TABLE tu(unit_id VARCHAR, n BIGINT)"); con.executemany("INSERT INTO tu VALUES (?,?)", list(tu.items()))
R["units_whose_ledger_row_count_differs_from_L1"] = con.execute("SELECT count(*) FROM tu LEFT JOIN (SELECT unit_id, count(*) c FROM led GROUP BY 1) l USING (unit_id) WHERE coalesce(l.c, -1) <> tu.n").fetchone()[0]
R["subset_rows_state_disagreements"] = con.execute("SELECT count(*) FROM s3 JOIN led USING (unit_id, unit_row) WHERE led.state <> s3.st").fetchone()[0]
R["subset_rows_missing_in_ledger"] = con.execute("SELECT count(*) FROM s3 WHERE NOT EXISTS (SELECT 1 FROM led WHERE led.unit_id = s3.unit_id AND led.unit_row = s3.unit_row)").fetchone()[0]
R["ledger_state5_rows_that_are_in_my_subset"] = con.execute("SELECT count(*) FROM led JOIN s3 USING (unit_id, unit_row) WHERE led.state = 5").fetchone()[0]
sf = glob.glob(O + "/seg/conformer3d-pubchem-3d/*.parquet")
con.execute("CREATE TABLE seg AS SELECT item_id, anchor_value, base_sha256, split, append_sha256, append_text, n_bytes, src_record_id, n_atoms, n_heavy, n_kept, truncated FROM read_parquet(%r)" % sf)
R["seg_rows"] = con.execute("SELECT count(*), count(DISTINCT item_id), count(DISTINCT src_record_id) FROM seg").fetchone()
R["seg_equals_my_state1"] = con.execute("SELECT count(*) FROM seg s JOIN s3 ON s3.record_id = s.src_record_id AND s3.st = 1 AND s3.item_id = s.item_id AND s3.cid::VARCHAR = s.anchor_value AND s3.n_atoms = s.n_atoms").fetchone()[0]
R["my_state1_not_in_seg"] = con.execute("SELECT count(*) FROM s3 WHERE st = 1 AND record_id NOT IN (SELECT src_record_id FROM seg)").fetchone()[0]
R["seg_base_split_ok"] = con.execute("SELECT count(*) FROM seg s JOIN it i ON i.item_id = s.item_id WHERE i.h = s.base_sha256 AND i.split = s.split").fetchone()[0]
R["seg_sha_ok"] = con.execute("SELECT count(*) FROM seg WHERE sha256(append_text) = append_sha256").fetchone()[0]
R["seg_held_cid"] = con.execute("SELECT count(*) FROM seg s JOIN held h ON h.cid = s.anchor_value::BIGINT").fetchone()[0]
R["seg_cid_with_protected_anchor_key"] = con.execute("SELECT count(*) FROM seg s JOIN pk ON pk.cid = s.anchor_value::BIGINT").fetchone()[0]
R["control_subset_records_with_protected_key_cid"] = con.execute("SELECT count(*) FROM s3 WHERE pkey").fetchone()[0]
R["control_subset_records_held(st4)"] = R["my_subset_states"].get(4)
R["control_subset_protkey_records_in_state1"] = con.execute("SELECT count(*) FROM s3 WHERE pkey AND st = 1").fetchone()[0]
R["control_held_by_split"] = con.execute("SELECT split, count(*) FROM s3 JOIN it USING (item_id) WHERE st = 4 GROUP BY 1").fetchall() if False else None
R["seg_split"] = dict(con.execute("SELECT split, count(*) FROM seg GROUP BY 1").fetchall())
t = con.execute("SELECT sum(n_bytes), sum(n_atoms), sum(n_heavy), sum(n_kept), sum(truncated::INT), max(n_heavy) FROM seg").fetchone()
R["seg_totals"] = dict(zip(["bytes", "atoms_of_rendered_records", "heavy", "kept_lines", "truncated_rows", "max_heavy"], t))
R["share"] = dict(kept_lines_over_group_atoms=t[3] / R["atoms_total"], kept_lines_over_subset_cid_conformer_atoms=t[3] / R["subset_atoms_all_conformers"], rendered_records_over_group_records=R["seg_rows"][0] / R["l1_rows"],
                  hydrogen_free_fraction_of_rendered_atoms=t[2] / t[1], cids_in_group=None)
R["negative_zero_in_coordinate_lines"] = con.execute(r"SELECT count(*) FROM seg WHERE regexp_matches(append_text, '\n[A-Za-z]{1,2} (-0\.000|[-0-9.]+ -0\.000|[-0-9.]+ [-0-9.]+ -0\.000)\n')").fetchone()[0]
json.dump(R, open(OUT, "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
