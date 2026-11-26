"""Reviewer, pubchem-3d step 1 (sharded over units): per unit join records+index, apply the hash subset, write the subset rows and per-unit totals."""
import duckdb, pyarrow.parquet as pq, glob, json, os, sys, multiprocessing as mp
W = "/nas/nas5/users/wzc/datasets/_t9-16-review-tmp/p"
cat = pq.read_table("/nas/nas3/users/wzc/datasets/_catalog-v3-draft/units.parquet", columns=["unit_id", "dataset", "v3_unit", "records"]).to_pylist()
us = sorted((r["unit_id"], r["v3_unit"], r["records"]) for r in cat if r["dataset"] == "pubchem-3d")
def work(si):
    con = duckdb.connect(); con.execute("PRAGMA threads=1; PRAGMA memory_limit='3GB'")
    sub = []; tot = []
    for k, (uid, u, n) in enumerate(us):
        if k % 16 != si: continue
        con.execute("""CREATE OR REPLACE TEMP TABLE x AS SELECT '%s' unit_id, i.unit_row, r.record_id, r.source_record_id cid, r.n_atoms
            FROM read_parquet('%s/records/part-*.parquet') r JOIN read_parquet('%s/index.parquet') i USING (record_id)""" % (uid, u, u))
        a = con.execute("SELECT count(*), count(DISTINCT unit_row), sum(n_atoms), sum((n_atoms > 0 AND (('0x' || substr(sha256('conf3d|' || cid), 1, 8))::BIGINT) % 4 = 0)::INT), sum(CASE WHEN n_atoms > 0 AND (('0x' || substr(sha256('conf3d|' || cid), 1, 8))::BIGINT) % 4 = 0 THEN n_atoms ELSE 0 END), sum((n_atoms IS NULL OR n_atoms <= 0)::INT) FROM x").fetchone()
        tot.append((uid, n) + tuple(a))
        con.execute("COPY (SELECT * FROM x WHERE n_atoms > 0 AND (('0x' || substr(sha256('conf3d|' || cid), 1, 8))::BIGINT) %% 4 = 0) TO '%s/sub_%05d.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)" % (W, k))
    json.dump(tot, open("%s/tot_%02d.json" % (W, si), "w"))
    return si
if __name__ == "__main__":
    with mp.Pool(16) as p: print(p.map(work, range(16)))
