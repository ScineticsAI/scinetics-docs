"""Stage B per key bucket: duplicates inside ZINC (same full InChIKey), PubChem overlap, protected-molecule match.
status: 0 own item (first row of its key, not in PubChem, not protected) | 1 alias of ZINC canonical row | 2 first row, key in PubChem pack (alias of PubChem item) | 3 first row, protected molecule (hold) | 4 no InChIKey.
aux: st0 = number of ZINC rows with this key; st2 = min PubChem CID; others 0.
Writes OUT/status/g<gg>/b<bb>.parquet (tid,ord,st,aux) and OUT/stats_b/b<bb>.json. Rerun-safe."""
import json, os, sys, time
from multiprocessing import Pool
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zinclib as Z
PROT = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111/patch/isolation_hold/protected_keys.parquet"
NTR = 4275


def prot_hashes():
    ks = pq.read_table(PROT)["inchikey"].to_pylist()
    hh = np.array([Z.h128(k) for k in ks], dtype=np.uint64).reshape(-1, 2)
    return ks, hh


def do(bb):
    dst = f"{Z.OUT}/stats_b/b{bb:02d}.json"
    if os.path.exists(dst): return bb, "skip"
    t0 = time.time()
    import glob
    fs = sorted(glob.glob(f"{Z.OUT}/kb/b{bb:02d}/c*.parquet"))
    t = pa.concat_tables([pq.read_table(f) for f in fs])
    h1 = t["h1"].to_numpy(); h2 = t["h2"].to_numpy(); tid = t["tid"].to_numpy(); od = t["ord"].to_numpy(); n = len(h1)
    nokey = (h1 == 0) & (h2 == 0)
    idx = np.lexsort((od, tid, h2, h1))
    s1, s2 = h1[idx], h2[idx]
    first = np.ones(n, bool); first[1:] = (s1[1:] != s1[:-1]) | (s2[1:] != s2[:-1])
    grp = np.cumsum(first) - 1
    cnt = np.bincount(grp)
    st_sorted = np.where(first, 0, 1).astype(np.uint8)
    aux_sorted = np.where(first, cnt[grp], 0).astype(np.int64)
    # PubChem overlap on first rows
    pf = sorted(glob.glob(f"{Z.OUT}/pc/b{bb:02d}/c*.parquet"))
    pt = pa.concat_tables([pq.read_table(f) for f in pf]).group_by(["h1", "h2"]).aggregate([("cid", "min")])
    ft = pa.table({"h1": s1, "h2": s2, "pos": np.arange(n, dtype=np.int64)}).filter(pa.array(first))
    j = ft.join(pt, keys=["h1", "h2"], join_type="inner")
    pos = j["pos"].to_numpy(); cid = j["cid_min"].to_numpy()
    st_sorted[pos] = 2; aux_sorted[pos] = cid
    # protected on first rows not in PubChem
    ks, ph = prot_hashes()
    pt2 = pa.table({"h1": ph[:, 0], "h2": ph[:, 1], "p": np.ones(len(ph), np.int8)}).group_by(["h1", "h2"]).aggregate([("p", "max")])
    j2 = ft.join(pt2, keys=["h1", "h2"], join_type="inner"); pos2 = j2["pos"].to_numpy()
    prot_in_pc = int((st_sorted[pos2] == 2).sum())
    m3 = st_sorted[pos2] == 0; st_sorted[pos2[m3]] = 3
    prot_total_first = len(pos2)
    st = np.empty(n, np.uint8); aux = np.empty(n, np.int64)
    st[idx] = st_sorted; aux[idx] = aux_sorted
    st[nokey] = 4; aux[nokey] = 0
    # status files by tranche group
    g = (tid.astype(np.int64) * Z.NG // NTR)
    for gg in range(Z.NG):
        m = g == gg
        d = f"{Z.OUT}/status/g{gg:02d}"; os.makedirs(d, exist_ok=True)
        tmp = f"{d}/b{bb:02d}.parquet.tmp{os.getpid()}"
        o = np.lexsort((od[m], tid[m]))
        pq.write_table(pa.table({"tid": tid[m][o], "ord": od[m][o], "st": st[m][o], "aux": aux[m][o]}), tmp, compression="zstd"); os.replace(tmp, f"{d}/b{bb:02d}.parquet")
    cnts = np.bincount(st, minlength=5).tolist()
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    json.dump(dict(bucket=bb, rows=n, status_counts=cnts, distinct_keys=int(first.sum()), nokey_rows=int(nokey.sum()), pubchem_keys_in_bucket=int(pt.num_rows), protected_keys_first_rows=prot_total_first, protected_also_in_pubchem=prot_in_pc, seconds=time.time() - t0), open(dst + ".tmp", "w")); os.replace(dst + ".tmp", dst)
    return bb, "ok"


if __name__ == "__main__":
    si, sc = int(os.environ.get("RESOURCE_SHARD_INDEX", 0)), int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
    cores = int(float(os.environ.get("RESOURCE_CPU_CORES", 4)))
    bs = [b for b in range(Z.NB) if b % sc == si]
    rd = os.environ.get("RESOURCE_RUN_DIR", "."); done = 0
    with Pool(min(cores, len(bs))) as p:
        for bb, s in p.imap_unordered(do, bs):
            done += 1; json.dump(dict(at=time.time(), completed=done, of=len(bs), unit="buckets"), open(rd + "/metrics.json.tmp", "w")); os.replace(rd + "/metrics.json.tmp", rd + "/metrics.json"); print(bb, s, flush=True)
