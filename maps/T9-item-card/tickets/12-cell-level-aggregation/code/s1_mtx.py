"""T9-12 stage 1: MatrixMarket entry records -> per-(unit, part) partial statistics (exact, order-fixed).
One L1 record = one non-zero entry (row = gene index, col = cell index, value). Per part file: per-gene count of entries with value>0, sum, sum of squares;
per-cell count of entries in the cell's column range; entry counts; index violations. Row-group order is file order, accumulation float64.
usage: s1_mtx.py OUT [--limit-units N] [--only KEY16]; shards by RESOURCE_SHARD_INDEX/COUNT over the sorted task list; P processes per worker (env T912_PROCS)."""
import os, sys, json, glob, time, multiprocessing as mp
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
pa.set_cpu_count(1)
OUT = sys.argv[1]
units = pq.read_table(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "units.parquet"), filters=[("kind", "=", "mtx")]).to_pylist()
units.sort(key=lambda u: u["key"])
only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
lim = int(sys.argv[sys.argv.index("--limit-units") + 1]) if "--limit-units" in sys.argv else None
if only: units = [u for u in units if u["key"].startswith(only)]
if lim: units = units[:lim]
tasks = []
for u in units:
    for pi, f in enumerate(sorted(glob.glob(u["read_output"] + "/records/part-*.parquet"))):
        tasks.append((u["key"], pi, f))
sh = int(os.environ.get("RESOURCE_SHARD_INDEX", 0)); n = int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
if "--shard" in sys.argv: sh, n = map(int, sys.argv[sys.argv.index("--shard") + 1].split("/"))
tasks = [t for i, t in enumerate(tasks) if i % n == sh]
hdr = {}
def dims(f):
    md = pq.ParquetFile(f).schema_arrow.metadata or {}
    return json.loads(md[b"mtx_header"])["size"]
def work(t):
    key, pi, f = t
    op = f"{OUT}/mtx/{key[:16]}/p{pi:05d}.npz"
    if os.path.exists(op): return (key, pi, 0, 0.0, "skip")
    t0 = time.time(); pf = pq.ParquetFile(f)
    nr, nc, nnz = json.loads(pf.schema_arrow.metadata[b"mtx_header"])["size"]
    gpos = np.zeros(nr + 1, np.int64); gsum = np.zeros(nr + 1); gsq = np.zeros(nr + 1)
    cmin, cmax = nc + 1, 0; cells = []  # per row group: (cmin, bincount)
    cnt = 0; badrow = badcol = badval = nonpos = 0
    for g in range(pf.num_row_groups):
        t_ = pf.read_row_group(g, columns=["payload.row", "payload.col", "payload.value"], use_threads=False)
        p = t_.column("payload").combine_chunks()
        r = p.field("row").to_numpy(zero_copy_only=False); c = p.field("col").to_numpy(zero_copy_only=False); v = p.field("value").to_numpy(zero_copy_only=False)
        cnt += len(r)
        okr = (r >= 1) & (r <= nr); okc = (c >= 1) & (c <= nc); okv = np.isfinite(v)
        badrow += int((~okr).sum()); badcol += int((~okc).sum()); badval += int((~okv).sum())
        m = okr & okc & okv
        if not m.all(): r, c, v = r[m], c[m], v[m]
        pos = v > 0; nonpos += int((~pos).sum())
        gpos += np.bincount(r[pos], minlength=nr + 1); gsum += np.bincount(r, weights=v, minlength=nr + 1); gsq += np.bincount(r, weights=v * v, minlength=nr + 1)
        if len(c):
            lo = int(c.min()); cells.append((lo, np.bincount(c - lo)))
    # merge per-cell counts of this part into one offset+array
    if cells:
        lo = min(a for a, _ in cells); hi = max(a + len(b) for a, b in cells); cc = np.zeros(hi - lo, np.int64)
        for a, b in cells: cc[a - lo:a - lo + len(b)] += b
    else: lo, cc = 0, np.zeros(0, np.int64)
    o0 = pf.read_row_group(0, columns=["ordinal"]).column("ordinal")[0].as_py() if cnt else None
    o1 = pf.read_row_group(pf.num_row_groups - 1, columns=["ordinal"]).column("ordinal")[-1].as_py() if cnt else None
    os.makedirs(os.path.dirname(op), exist_ok=True); tmp = op + f".tmp{os.getpid()}.npz"
    np.savez(tmp, gpos=gpos, gsum=gsum, gsq=gsq, clo=np.array([lo]), cc=cc, meta=np.array([cnt, badrow, badcol, badval, nonpos, nr, nc, nnz, int(o0), int(o1)], dtype=np.int64))
    os.replace(tmp, op)
    return (key, pi, cnt, time.time() - t0, "done")
if __name__ == "__main__":
    P = int(float(os.environ.get("T912_PROCS") or os.environ.get("RESOURCE_CPU_CORES", 4))); t0 = time.time(); tot = 0; k = 0
    with mp.Pool(P) as pool:
        for key, pi, cnt, secs, st in pool.imap_unordered(work, tasks, chunksize=1):
            tot += cnt; k += 1
            if k % 50 == 0 or k == len(tasks): print(f"{k}/{len(tasks)} rows {tot:,} {tot/(time.time()-t0+1e-9)/1e6:.2f} M rows/s elapsed {time.time()-t0:.0f}s", flush=True)
    print("DONE", len(tasks), tot, time.time() - t0, flush=True)
