"""Index of the compound pack for the T9-16 joins (one DuckDB job).
Writes OUT/idx/cpd_items.parquet (cid, inchikey, base_sha256 hex, split, recipe_version, held) and OUT/idx/cpd_key_mincid.parquet (inchikey -> min cid of ALL anchors)
and OUT/idx/cpd_index.json (counts). held = full-InChIKey match with the protected-molecule register (T9-05 patch/isolation_hold: held_cids + held_dev_test).
usage: cpd_index.py OUT THREADS MEM_GIB"""
import duckdb, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t16lib as L
out, thr, mem = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
os.makedirs(out + "/idx", exist_ok=True)
con = duckdb.connect(); con.execute("PRAGMA threads=%d; PRAGMA memory_limit='%dGB'; PRAGMA temp_directory='%s/idx/_tmp'" % (thr, mem, out))
C = L.CPD; t0 = time.time(); R = {}
con.execute("CREATE TABLE ai AS SELECT cid::BIGINT cid, inchikey, unit_id, unit_row FROM read_parquet('%s/anchor_index/*.parquet')" % C)
R["anchor_index_rows"] = con.execute("SELECT count(*) FROM ai").fetchone()[0]
R["anchor_index_distinct_cid"] = con.execute("SELECT count(DISTINCT cid) FROM ai").fetchone()[0]
con.execute("""CREATE TABLE held AS SELECT cid::BIGINT cid FROM read_parquet('%s/patch/isolation_hold/held_cids.parquet')
  UNION SELECT cid::BIGINT FROM read_parquet('%s/patch/isolation_hold/held_dev_test.parquet')""" % (C, C))
R["held_cids"] = con.execute("SELECT count(*) FROM held").fetchone()[0]
con.execute("""CREATE TABLE it AS SELECT anchor_value::BIGINT cid, content_sha256 base_sha256, split, recipe_version, item_id FROM read_parquet('%s/items/build3/*.parquet')""" % C)
R["items_rows"] = con.execute("SELECT count(*) FROM it").fetchone()[0]
R["items_distinct_cid"] = con.execute("SELECT count(DISTINCT cid) FROM it").fetchone()[0]
# canonical anchor per cid: lowest (unit_id, unit_row) -- the same rule as T9-05 (first row per cid in file order is not reproducible here,
# so ik is taken from the anchor row of the item's own l1 position)
con.execute("""CREATE TABLE ik AS SELECT cid, arg_min(inchikey, (unit_id, unit_row)) inchikey FROM ai WHERE inchikey IS NOT NULL AND inchikey <> '' GROUP BY cid""")
con.execute("""COPY (SELECT it.cid, ik.inchikey, it.base_sha256, it.split, it.recipe_version, it.item_id, (held.cid IS NOT NULL) held
   FROM it LEFT JOIN ik USING (cid) LEFT JOIN held USING (cid) ORDER BY it.cid) TO '%s/idx/cpd_items.parquet' (FORMAT PARQUET, COMPRESSION ZSTD, ROW_GROUP_SIZE 1000000)""" % out)
con.execute("""COPY (SELECT inchikey, min(cid) min_cid, count(*) n_cid FROM ik GROUP BY inchikey ORDER BY inchikey) TO '%s/idx/cpd_key_mincid.parquet' (FORMAT PARQUET, COMPRESSION ZSTD, ROW_GROUP_SIZE 1000000)""" % out)
R["items_without_inchikey"] = con.execute("SELECT count(*) FROM it LEFT JOIN ik USING (cid) WHERE ik.inchikey IS NULL").fetchone()[0]
R["items_held"] = con.execute("SELECT count(*) FROM it JOIN held USING (cid)").fetchone()[0]
R["recipe_versions"] = dict(con.execute("SELECT recipe_version, count(*) FROM it GROUP BY 1").fetchall())
R["splits"] = dict(con.execute("SELECT split, count(*) FROM it GROUP BY 1").fetchall())
R["seconds"] = round(time.time() - t0, 1)
json.dump(R, open(out + "/idx/cpd_index.json", "w"), indent=1); print(R)
