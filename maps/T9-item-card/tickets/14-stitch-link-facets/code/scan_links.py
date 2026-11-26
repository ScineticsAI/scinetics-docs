"""T9-14 phase 2: full scan of the 7,019,540,872 L1 link rows (3 columns). Per unit writes, atomically and skipping finished units:
  scan/hist/<key>.json   exact count per combined_score value, rows, rows with non-numeric score, min/max
  scan/chem/<key>.parquet  per (chemical) rows by score band: n_ge900, n_700_899, n_400_699, n_lt400, max_score
Executor-sharded (RESOURCE_SHARD_*); one duckdb connection per process, threads = RESOURCE_CPU_CORES / processes."""
import glob, json, os, sys, time
import duckdb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

def one(u, con, d):
    key = u["key"]
    fh, fc = f"{d}/hist/{key}.json", f"{d}/chem/{key}.parquet"
    if os.path.exists(fh) and os.path.exists(fc):
        return key, None
    files = sorted(glob.glob(u["output"] + "/records/part-*.parquet"))
    lst = "[" + ",".join("'" + f + "'" for f in files) + "]"
    t0 = time.time()
    con.execute("CREATE OR REPLACE TEMP TABLE r AS SELECT payload.fields.chemical AS ch, payload.fields.protein AS pr, try_cast(payload.fields.combined_score AS INTEGER) AS sc, payload.fields.combined_score AS raw FROM read_parquet(%s)" % lst)
    n = con.execute("SELECT count(*) FROM r").fetchone()[0]
    assert n == u["records"], (key, n, u["records"])
    bad = con.execute("SELECT count(*) FROM r WHERE sc IS NULL OR raw <> CAST(sc AS VARCHAR)").fetchone()[0]
    hist = con.execute("SELECT sc, count(*) FROM r WHERE sc IS NOT NULL GROUP BY 1 ORDER BY 1").fetchall()
    assert sum(c for _, c in hist) + (con.execute("SELECT count(*) FROM r WHERE sc IS NULL").fetchone()[0]) == n
    tmp = fc + ".tmp%d" % os.getpid()
    con.execute("COPY (SELECT ch, count(*) n, sum((sc>=900)::INT) n_ge900, sum((sc>=700 AND sc<900)::INT) n_700_899, sum((sc>=400 AND sc<700)::INT) n_400_699, sum((sc<400)::INT) n_lt400, max(sc) max_sc FROM r GROUP BY ch) TO '%s' (FORMAT PARQUET, COMPRESSION ZSTD)" % tmp)
    os.replace(tmp, fc)
    tmp = fh + ".tmp%d" % os.getpid()
    json.dump(dict(key=key, rows=n, nonnumeric_or_noncanonical=bad, hist=hist, seconds=time.time() - t0), open(tmp, "w")); os.replace(tmp, fh)
    return key, n

def main():
    d = C.BOUT + "/scan"
    for s in ("hist", "chem"): os.makedirs(f"{d}/{s}", exist_ok=True)
    si, sc = C.shard()
    us = [u for i, u in enumerate(C.link_units()) if i % sc == si]
    if len(sys.argv) > 1 and sys.argv[1] == 'reverse': us = us[::-1]   # second job walks the list from the end; finished units are skipped, a unit hit by both is written twice atomically
    nproc = int(os.environ.get("T914_PROCS", max(1, C.cores() // 2))); th = max(1, C.cores() // nproc)
    from multiprocessing import Pool
    def init():
        global CON
        CON = duckdb.connect(); CON.execute("SET threads=%d" % th); CON.execute("SET memory_limit='%dGB'" % int(os.environ.get("T914_MEM_PER_PROC", 6)))
        CON.execute("SET temp_directory='%s/tmp%d'" % (d, os.getpid())); CON.execute("SET preserve_insertion_order=false")
    t0 = time.time(); rows = 0; done = 0
    with Pool(nproc, initializer=init) as p:
        for key, n in p.imap_unordered(_job, [(u, d) for u in us]):
            done += 1; rows += n or 0
            rd = os.environ.get("RESOURCE_RUN_DIR", ".")
            json.dump({"at": time.time(), "completed": done, "of": len(us), "accepted": rows, "elapsed": time.time() - t0, "throughput": rows / max(1e-9, time.time() - t0), "unit": "rows/s"}, open(rd + "/metrics.json.tmp", "w")); os.replace(rd + "/metrics.json.tmp", rd + "/metrics.json")
    print("done", done, rows, time.time() - t0)

def _job(a):
    u, d = a
    return one(u, CON, d)

if __name__ == "__main__":
    main()
