"""T9-11 stage L: full-InChIKey lookup of the extracted molecule rows against (a) the PubChem pack keys (T9-05 anchors; hashed copy from T9-09 pc/),
(b) the ZINC20 key table (kb/: every .txt row key), (c) the T1-18 protected-molecule register (RDKit full keys).
Reads OUT/rec/{lbdd,mnet,jglaser}; writes OUT/lk/b<bb>.parquet (record_id, group, src, ordinal, inchikey, pc_cid, in_zinc, prot). Rerun-safe per bucket.
Shard by RESOURCE_SHARD_INDEX/COUNT over the 64 buckets; Pool over cores (2 GB per bucket worker)."""
import glob, json, os, sys, time
from multiprocessing import Pool
import numpy as np
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

def load_rows():
    ts = []
    for g in ("lbdd", "mnet", "jglaser"):
        for f in sorted(glob.glob(f"{C.OUT}/rec/{g}/*.parquet")):
            ts.append(pq.read_table(f, columns=["group", "src", "record_id", "ordinal", "inchikey"]))
    return pa.concat_tables(ts)

def do(bb):
    dst = f"{C.OUT}/lk/b{bb:02d}.parquet"
    if os.path.exists(dst): return bb, 0, "skip"
    t0 = time.time()
    t = ROWS
    ik = t["inchikey"].to_pylist()
    idx = [i for i, k in enumerate(ik) if k and (C.h128(k)[0] >> 58) == bb]
    sub = t.take(pa.array(idx, pa.int64())) if idx else t.slice(0, 0)
    keys = [ik[i] for i in idx]
    hh = np.array([C.h128(k) for k in keys], dtype=np.uint64).reshape(-1, 2)
    h1 = hh[:, 0] if len(keys) else np.zeros(0, np.uint64); h2 = hh[:, 1] if len(keys) else np.zeros(0, np.uint64)
    q = pa.table({"h1": h1, "h2": h2, "pos": np.arange(len(keys), dtype=np.int64)})
    pcs = pa.concat_tables([pq.read_table(f) for f in sorted(glob.glob(f"{C.PC}/b{bb:02d}/c*.parquet"))]).group_by(["h1", "h2"]).aggregate([("cid", "min")])
    j = q.join(pcs, keys=["h1", "h2"], join_type="inner")
    cid = np.zeros(len(keys), np.int64); cid[j["pos"].to_numpy()] = j["cid_min"].to_numpy()
    zin = np.zeros(len(keys), bool)
    zk = pa.concat_tables([pq.read_table(f, columns=["h1", "h2"]) for f in sorted(glob.glob(f"{C.KB}/b{bb:02d}/c*.parquet"))]).group_by(["h1", "h2"]).aggregate([])
    j2 = q.join(zk, keys=["h1", "h2"], join_type="inner"); zin[j2["pos"].to_numpy()] = True
    pk = pq.read_table(C.PROT)["inchikey"].to_pylist()
    ps = set(k for k in pk if (C.h128(k)[0] >> 58) == bb)
    prot = np.array([k in ps for k in keys], bool)
    out = pa.table({"record_id": sub["record_id"], "group": sub["group"], "src": sub["src"], "ordinal": sub["ordinal"], "inchikey": sub["inchikey"],
                    "pc_cid": cid, "in_zinc": zin, "prot": prot})
    C.write_atomic(out, dst)
    return bb, len(keys), "ok %.1fs" % (time.time() - t0)

ROWS = None
if __name__ == "__main__":
    si, sc = int(os.environ.get("RESOURCE_SHARD_INDEX", 0)), int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
    cores = int(float(os.environ.get("RESOURCE_CPU_CORES", 4)))
    ROWS = load_rows()
    mine = [b for b in range(C.NB) if b % sc == si]
    rd_ = os.environ.get("RESOURCE_RUN_DIR", "."); t0 = time.time(); done = 0
    with Pool(min(cores, len(mine)), ) as p:     # fork: ROWS shared copy-on-write
        for bb, n, st in p.imap_unordered(do, mine):
            done += 1
            json.dump(dict(at=time.time(), completed=done, of=len(mine), elapsed=time.time() - t0, unit="buckets"), open(rd_ + "/metrics.json.tmp", "w")); os.replace(rd_ + "/metrics.json.tmp", rd_ + "/metrics.json")
            print(bb, n, st, flush=True)
