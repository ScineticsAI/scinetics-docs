"""T9-12 stage 1 (Change-seq): exact per-unit FASTQ read summary. One L1 record = one read (4 FASTQ lines). Per unit: reads, base counts of the sequence column (A C G T N other),
read-length histogram (from arrow offsets), quality character histogram (Phred+33 mean, share >= Q30), first/last read id. Whole column buffers are bin-counted (no per-read python).
usage: s1_fastq.py OUT [--limit N] [--shard i/n]"""
import os, sys, json, glob, time, multiprocessing as mp
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
pa.set_cpu_count(1)
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
U = [u for u in pq.read_table(HERE + "/../out/units.parquet", filters=[("kind", "=", "fastq")]).to_pylist()]
U.sort(key=lambda u: u["key"])
def strbuf(arr):
    """-> (uint8 data, int64 offsets) of a (large_)string array, sliced to the logical values"""
    if isinstance(arr, pa.ChunkedArray): arr = arr.combine_chunks()
    bufs = arr.buffers(); off_dt = np.int64 if pa.types.is_large_string(arr.type) else np.int32
    off = np.frombuffer(bufs[1], dtype=off_dt)[arr.offset:arr.offset + len(arr) + 1].astype(np.int64)
    data = np.frombuffer(bufs[2], dtype=np.uint8)[off[0]:off[-1]]
    return data, off - off[0]
def work(u):
    k16 = u["key"][:16]; op = f"{OUT}/fastq/{k16}.json"
    if os.path.exists(op): return (u["key"], 0, 0.0, "skip")
    t0 = time.time(); nreads = 0; bc = np.zeros(256, np.int64); qc = np.zeros(256, np.int64); lh = {}; first = last = None; mism = 0; bad_len = 0
    fs = sorted(glob.glob(u["read_output"] + "/records/part-*.parquet"))
    for f in fs:
        pf = pq.ParquetFile(f)
        for g in range(pf.num_row_groups):
            t = pf.read_row_group(g, columns=["payload.read_id", "payload.sequence", "payload.quality"], use_threads=False)
            p = t.column("payload").combine_chunks()
            sd, so = strbuf(p.field("sequence")); qd, qo = strbuf(p.field("quality"))
            n = len(so) - 1; nreads += n
            bc += np.bincount(sd, minlength=256); qc += np.bincount(qd, minlength=256)
            sl = np.diff(so); ql = np.diff(qo); bad_len += int((sl != ql).sum())
            ul, uc = np.unique(sl, return_counts=True)
            for a, b in zip(ul.tolist(), uc.tolist()): lh[a] = lh.get(a, 0) + b
            if n:
                rid = p.field("read_id")
                if first is None: first = rid[0].as_py()
                last = rid[n - 1].as_py()
    bases = {c: int(bc[ord(c)]) for c in "ACGTN"}; other = int(bc.sum()) - sum(bases.values())
    qv = np.arange(256) - 33; tq = int(qc.sum())
    res = dict(key=u["key"], run=u["exp"], mate=u["variant"], records=u["records"], reads=nreads, parts=len(fs), total_bases=int(bc.sum()), bases=bases, other_bases=other,
               length_hist={str(k): v for k, v in sorted(lh.items())}, qual_total=tq, q_mean=float((qc * qv).sum() / tq) if tq else None, q30_share=float(qc[qv >= 30].sum() / tq) if tq else None,
               q_min_char=int(np.nonzero(qc)[0].min()) if tq else None, q_max_char=int(np.nonzero(qc)[0].max()) if tq else None, seq_qual_len_mismatch_reads=bad_len,
               first_read_id=first, last_read_id=last, secs=round(time.time() - t0, 1))
    os.makedirs(os.path.dirname(op), exist_ok=True); tmp = op + f".tmp{os.getpid()}"; json.dump(res, open(tmp, "w"), sort_keys=True); os.replace(tmp, op)
    return (u["key"], nreads, time.time() - t0, "done")
if __name__ == "__main__":
    lim = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    sh = int(os.environ.get("RESOURCE_SHARD_INDEX", 0)); n = int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
    if "--shard" in sys.argv: sh, n = map(int, sys.argv[sys.argv.index("--shard") + 1].split("/"))
    tasks = [u for i, u in enumerate(sorted(U, key=lambda u: -u["records"])) if i % n == sh]
    if lim: tasks = tasks[:lim]
    P = int(float(os.environ.get("T912_PROCS") or os.environ.get("RESOURCE_CPU_CORES", 4))); t0 = time.time(); tot = 0; k = 0
    with mp.Pool(P) as pool:
        for key, nr, secs, st in pool.imap_unordered(work, tasks, chunksize=1):
            tot += nr; k += 1
            if k % 20 == 0 or k == len(tasks): print(f"{k}/{len(tasks)} reads {tot:,} {tot/(time.time()-t0+1e-9)/1e6:.2f} M reads/s elapsed {time.time()-t0:.0f}s", flush=True)
    print("DONE", len(tasks), tot, time.time() - t0, flush=True)
