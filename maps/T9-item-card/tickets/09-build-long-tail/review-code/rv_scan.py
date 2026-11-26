"""Review scan of the ZINC .txt copy (L1) and the item tables. Per tranche: prefix slice rows, protected-key rows (full InChIKey), item column sums.
Own code; reads only payload.fields.inchikey and ordinal from L1, anchor_value/n_bytes/n_chars/split/n_alias_rows from items."""
import glob, json, os, sys, time
from multiprocessing import Pool
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
RV = "/nas/nas6/users/wzc/datasets/training-items-v1/_review-t9-09"; IT = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-09-zinc20-20261111"
PREFIX = "QWX"
P = pa.array(json.load(open(RV + "/P_keys.json")))
def tr():
    rows = pq.read_table("/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/zinc20-2d.parquet", columns=["source_uri", "output", "records"]).to_pylist()
    m = {}
    for r in rows:
        b, e = r["source_uri"].rsplit(".", 1); m.setdefault(b, {})[e] = r
    return [(i, m[b]["txt"]["output"], int(m[b]["txt"]["records"])) for i, b in enumerate(sorted(m))]
def job(a):
    tid, out, n = a; dst = f"{RV}/scan/t{tid:04d}.json"
    if os.path.exists(dst): return tid, 0
    t0 = time.time(); pre = []; prot = []; empty = 0; rows = 0
    for fp in sorted(glob.glob(out + "/records/part-*.parquet")):
        pf = pq.ParquetFile(fp)
        for g in range(pf.metadata.num_row_groups):
            t = pf.read_row_group(g, columns=["ordinal", "payload.fields.inchikey"])
            k = t.column("payload").combine_chunks().field("fields").field("inchikey"); o = t["ordinal"]
            rows += len(k)
            empty += int(pc.sum(pc.or_(pc.is_null(k), pc.equal(k, ""))).as_py() or 0)
            for mask, dst_l in ((pc.starts_with(k, PREFIX), pre), (pc.is_in(k, value_set=P), prot)):
                if pc.any(mask).as_py():
                    idx = pc.indices_nonzero(mask).to_pylist(); kk = k.take(pa.array(idx)).to_pylist(); oo = o.take(pa.array(idx)).to_pylist()
                    dst_l += list(zip(oo, kk))
    nit = nb = nc = 0; sp = {}; item_prot = 0; item_pre = []; alias_sum = 0
    for fp in sorted(glob.glob(f"{IT}/items/t{tid:04d}/p*.parquet")):
        t = pq.read_table(fp, columns=["anchor_value", "n_bytes", "n_chars", "split", "n_alias_rows"])
        a_ = t["anchor_value"]; nit += t.num_rows; nb += int(pc.sum(t["n_bytes"]).as_py()); nc += int(pc.sum(t["n_chars"]).as_py())
        for s, c in zip(*[x.to_pylist() for x in pc.value_counts(t["split"]).flatten()]): sp[s] = sp.get(s, 0) + c
        item_prot += int(pc.sum(pc.is_in(a_, value_set=P).cast(pa.int64())).as_py() or 0)
        m = pc.starts_with(a_, PREFIX)
        if pc.any(m).as_py(): item_pre += list(zip(a_.filter(m).to_pylist(), t["n_alias_rows"].filter(m).to_pylist(), t["split"].filter(m).to_pylist()))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    json.dump(dict(tid=tid, rows=rows, catalog_rows=n, empty_keys=empty, prefix_rows=pre, prot_rows=prot, items=nit, n_bytes=nb, n_chars=nc, splits=sp, items_with_protected_key=item_prot, item_prefix=item_pre, secs=time.time() - t0), open(dst + ".tmp", "w")); os.replace(dst + ".tmp", dst)
    return tid, rows
if __name__ == "__main__":
    si, sc = int(os.environ.get("RESOURCE_SHARD_INDEX", 0)), int(os.environ.get("RESOURCE_SHARD_COUNT", 1)); cores = int(float(os.environ.get("RESOURCE_CPU_CORES", 4)))
    T = [t for t in tr() if t[0] % sc == si]; T.sort(key=lambda t: -t[2])
    rd = os.environ.get("RESOURCE_RUN_DIR", "."); done = 0; t0 = time.time()
    with Pool(min(cores, len(T))) as p:
        for tid, r in p.imap_unordered(job, T, chunksize=1):
            done += 1
            json.dump(dict(at=time.time(), completed=done, of=len(T), elapsed=time.time() - t0, unit="tranches"), open(rd + "/metrics.json.tmp", "w")); os.replace(rd + "/metrics.json.tmp", rd + "/metrics.json")
