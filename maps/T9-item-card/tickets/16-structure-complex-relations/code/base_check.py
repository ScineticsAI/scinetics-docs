"""The base body of an item is unchanged only by construction (base_sha256 is read from the pack table). Check on every segment row whose item is among the 3.8M bodies rebuilt by T9-05
(bodies/rebuild, 12 units: item_id, body): sha256(body) == base_sha256, and the final body hash sha256(body + append_text) is computed and counted. usage: base_check.py OUT OUTJSON KIND...
Only for compound-pack kinds (qc_b3lyp, conformer3d-*)."""
import duckdb, glob, json, sys
out, oj, kinds = sys.argv[1], sys.argv[2], sys.argv[3:]
con = duckdb.connect(); con.execute("PRAGMA threads=16; PRAGMA memory_limit='60GB'")
B = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111/bodies/rebuild/*.parquet"
con.execute("CREATE TABLE b AS SELECT item_id, lower(sha256(body)) h, body FROM read_parquet('%s')" % B)
R = {"base_bodies_available": con.execute("SELECT count(*) FROM b").fetchone()[0]}
for k in kinds:
    g = "%s/seg/%s/*.parquet" % (out, k) if not k.startswith("/") else k + "/*.parquet"
    r = con.execute("""SELECT count(*), count(*) FILTER (WHERE b.h = s.base_sha256), count(*) FILTER (WHERE b.h <> s.base_sha256),
         count(DISTINCT lower(sha256(b.body || s.append_text))) FROM read_parquet('%s', union_by_name=true) s JOIN b USING (item_id)""" % g).fetchone()
    R[k] = dict(rows_with_rebuilt_base=r[0], base_hash_equal=r[1], base_hash_different=r[2], distinct_final_hashes=r[3])
json.dump(R, open(oj, "w"), indent=1); print(R)
