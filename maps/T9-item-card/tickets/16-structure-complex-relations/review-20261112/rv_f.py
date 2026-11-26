"""Join-key quality of qc_b3lyp: record InChIKey (from the row JSON) vs the pack anchor InChIKey(s) of the same CID, by InChIKey block. Counts + a few key pairs (keys are public molecule identifiers)."""
import duckdb, glob, json, sys
OUT = sys.argv[1]
O = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-16-facets-20261112"; C = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111"
ROOT = "/nas/nas6/users/wzc/datasets/pubchemqc-jcim2017-b3lyp/l1/20261103-pg12-logical"
con = duckdb.connect(); con.execute("PRAGMA threads=12; PRAGMA memory_limit='40GB'")
files = sorted(glob.glob(ROOT + "/input-*/records/part-*.parquet"))
con.execute("CREATE TABLE l1 AS SELECT record_id, payload.cid::BIGINT cid, regexp_replace(json_extract_string(payload.data, '$.inchikey'), '\\s+$', '') ik FROM read_parquet(%r)" % files)
con.execute("CREATE TABLE seg AS SELECT src_record_id rid, anchor_value::BIGINT cid, split FROM read_parquet('%s/seg/qc_b3lyp/*.parquet')" % O)
con.execute("CREATE TABLE ai AS SELECT cid::BIGINT cid, inchikey FROM read_parquet('%s/anchor_index/*.parquet') WHERE inchikey IS NOT NULL AND inchikey<>''" % C)
con.execute("""CREATE TABLE cmp AS SELECT s.rid, s.cid, s.split, l.ik rk,
  bool_or(a.inchikey = l.ik) full_eq, bool_or(substr(a.inchikey,1,14) = substr(l.ik,1,14)) b1_eq, bool_or(substr(a.inchikey,1,25) = substr(l.ik,1,25)) b12_eq, any_value(a.inchikey) ak, count(a.inchikey) n_anchor_keys
  FROM seg s JOIN l1 l ON l.record_id = s.rid LEFT JOIN ai a ON a.cid = s.cid GROUP BY s.rid, s.cid, s.split, l.ik""")
R = {}
R["rows"] = con.execute("SELECT count(*) FROM cmp").fetchone()[0]
R["classes"] = dict(con.execute("""SELECT CASE WHEN full_eq THEN '1 identical full key' WHEN b12_eq THEN '2 same blocks 1-2, last block differs' WHEN b1_eq THEN '3 same connectivity block, stereo block differs' ELSE '4 connectivity block differs' END c, count(*) FROM cmp GROUP BY 1 ORDER BY 1""").fetchall())
R["classes_by_split"] = [(a, b, n) for a, b, n in con.execute("""SELECT split, CASE WHEN full_eq THEN 'full' WHEN b1_eq THEN 'b1' ELSE 'none' END c, count(*) FROM cmp GROUP BY 1,2 ORDER BY 1,2""").fetchall()]
R["examples_b1_differs"] = con.execute("SELECT cid, rk, ak FROM cmp WHERE NOT b1_eq ORDER BY cid LIMIT 6").fetchall()
R["examples_stereo_differs"] = con.execute("SELECT cid, rk, ak FROM cmp WHERE b1_eq AND NOT b12_eq ORDER BY cid LIMIT 4").fetchall()
R["examples_last_block_differs"] = con.execute("SELECT cid, rk, ak FROM cmp WHERE b12_eq AND NOT full_eq ORDER BY cid LIMIT 4").fetchall()
json.dump(R, open(OUT, "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
