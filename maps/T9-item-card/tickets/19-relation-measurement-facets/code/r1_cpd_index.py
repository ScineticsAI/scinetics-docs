"""T9-19 stage R1: index of the compound pack (T9-05 main table, read-only) for the joins.
Writes OUT/idx/cpd_items.parquet (cid, inchikey, base_sha256 hex, split, recipe_version, item_id, held), OUT/idx/cpd_key.parquet (inchikey -> n_cid, cid when unique),
OUT/idx/protected_keys.parquet (T1-18 molecule register, RDKit full keys, copied from the T9-05 isolation patch) and OUT/idx/cpd_index.json.
held = item whose molecule is in the protected-molecule register (T9-05 patch/isolation_hold: held_cids + held_dev_test): such items get no appended section.
usage: r1_cpd_index.py THREADS MEM_GIB"""
import duckdb, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t919 as T
thr, mem = int(sys.argv[1]), int(sys.argv[2])
out = T.OUT; os.makedirs(out + "/idx/_tmp", exist_ok=True)
con = duckdb.connect(); con.execute("PRAGMA threads=%d; PRAGMA memory_limit='%dGB'; PRAGMA temp_directory='%s/idx/_tmp'" % (thr, mem, out))
C = T.CPD; t0 = time.time(); R = {}
con.execute("CREATE TABLE ai AS SELECT cid::BIGINT cid, inchikey, unit_id, unit_row FROM read_parquet('%s/anchor_index/*.parquet')" % C)
R["anchor_index_rows"] = con.execute("SELECT count(*) FROM ai").fetchone()[0]
con.execute("""CREATE TABLE held AS SELECT cid::BIGINT cid FROM read_parquet('%s/patch/isolation_hold/held_cids.parquet')
  UNION SELECT cid::BIGINT FROM read_parquet('%s/patch/isolation_hold/held_dev_test.parquet')""" % (C, C))
R["held_cids"] = con.execute("SELECT count(*) FROM held").fetchone()[0]
con.execute("""CREATE TABLE it AS SELECT anchor_value::BIGINT cid, content_sha256 base_sha256, split, recipe_version, item_id FROM read_parquet('%s/items/build3/*.parquet')""" % C)
R["items_rows"] = con.execute("SELECT count(*) FROM it").fetchone()[0]
R["items_distinct_cid"] = con.execute("SELECT count(DISTINCT cid) FROM it").fetchone()[0]
# item key = key of the anchor row with the lowest (unit_id, unit_row) of the cid (T9-16 rule)
con.execute("CREATE TABLE ik AS SELECT cid, arg_min(inchikey, (unit_id, unit_row)) inchikey FROM ai WHERE inchikey IS NOT NULL AND inchikey <> '' GROUP BY cid")
con.execute("""COPY (SELECT it.cid, ik.inchikey, hex(it.base_sha256) base_sha256_hex, it.base_sha256, it.split, it.recipe_version, it.item_id, (held.cid IS NOT NULL) held
   FROM it LEFT JOIN ik USING (cid) LEFT JOIN held USING (cid) ORDER BY it.cid) TO '%s/idx/cpd_items.parquet' (FORMAT PARQUET, COMPRESSION ZSTD, ROW_GROUP_SIZE 1000000)""" % out)
# every anchor key of an ITEM cid (a cid has one item, but several anchor rows may carry different keys): key -> distinct item cids
con.execute("CREATE TABLE kc AS SELECT DISTINCT ai.inchikey, ai.cid FROM ai JOIN it USING (cid) WHERE ai.inchikey IS NOT NULL AND ai.inchikey <> ''")
con.execute("""COPY (SELECT inchikey, count(*) n_cid, min(cid) cid FROM kc GROUP BY inchikey ORDER BY inchikey) TO '%s/idx/cpd_key.parquet' (FORMAT PARQUET, COMPRESSION ZSTD, ROW_GROUP_SIZE 1000000)""" % out)
R["distinct_keys"] = con.execute("SELECT count(DISTINCT inchikey) FROM kc").fetchone()[0]
R["keys_with_several_item_cids"] = con.execute("SELECT count(*) FROM (SELECT inchikey FROM kc GROUP BY inchikey HAVING count(*) > 1)").fetchone()[0]
R["items_without_inchikey"] = con.execute("SELECT count(*) FROM it LEFT JOIN ik USING (cid) WHERE ik.inchikey IS NULL").fetchone()[0]
R["items_held"] = con.execute("SELECT count(*) FROM it JOIN held USING (cid)").fetchone()[0]
R["recipe_versions"] = dict(con.execute("SELECT recipe_version, count(*) FROM it GROUP BY 1").fetchall())
R["splits"] = dict(con.execute("SELECT split, count(*) FROM it GROUP BY 1").fetchall())
con.execute("COPY (SELECT * FROM read_parquet('%s/patch/isolation_hold/protected_keys.parquet')) TO '%s/idx/protected_keys.parquet' (FORMAT PARQUET)" % (C, out))
R["protected_keys"] = con.execute("SELECT count(*) FROM read_parquet('%s/idx/protected_keys.parquet')" % out).fetchone()[0]
R["seconds"] = round(time.time() - t0, 1)
T.write_json(R, out + "/idx/cpd_index.json"); print(R)
