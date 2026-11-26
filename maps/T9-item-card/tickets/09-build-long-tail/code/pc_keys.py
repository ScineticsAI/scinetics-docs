"""PubChem pack anchors (read-only T9-05 anchor_index) -> 128-bit key hashes bucketed like stage A. OUT/pc/b<bb>/c<chunk>.parquet (h1,h2,cid).
Rows without an InChIKey are dropped (counted in OUT/stats_pc/c<chunk>.json)."""
import glob, json, os, sys, time
from multiprocessing import Pool
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zinclib as Z
AI = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111/anchor_index"
FILES = sorted(glob.glob(AI + "/u*.parquet")); CH = 10


def do(ci):
    dst = f"{Z.OUT}/stats_pc/c{ci:03d}.json"
    if os.path.exists(dst): return ci, 0
    H1, H2, CID = [], [], []; n = nk = 0
    for f in FILES[ci * CH:(ci + 1) * CH]:
        t = pq.read_table(f, columns=["cid", "inchikey"]); n += t.num_rows
        for c, k in zip(t["cid"].to_pylist(), t["inchikey"].to_pylist()):
            if not k: nk += 1; continue
            a, b = Z.h128(k); H1.append(a); H2.append(b); CID.append(int(c))
    h1 = np.array(H1, np.uint64); h2 = np.array(H2, np.uint64); cid = np.array(CID, np.int64)
    b = (h1 >> np.uint64(58)).astype(np.int64)
    for bb in range(Z.NB):
        m = b == bb; d = f"{Z.OUT}/pc/b{bb:02d}"; os.makedirs(d, exist_ok=True)
        tmp = f"{d}/c{ci:03d}.parquet.tmp{os.getpid()}"
        pq.write_table(pa.table({"h1": h1[m], "h2": h2[m], "cid": cid[m]}), tmp, compression="zstd"); os.replace(tmp, f"{d}/c{ci:03d}.parquet")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    json.dump(dict(chunk=ci, rows=n, no_inchikey=nk, keyed=len(h1)), open(dst + ".tmp", "w")); os.replace(dst + ".tmp", dst)
    return ci, n


if __name__ == "__main__":
    si, sc = int(os.environ.get("RESOURCE_SHARD_INDEX", 0)), int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
    cores = int(float(os.environ.get("RESOURCE_CPU_CORES", 4)))
    nch = (len(FILES) + CH - 1) // CH; cs = [c for c in range(nch) if c % sc == si]
    rd = os.environ.get("RESOURCE_RUN_DIR", "."); done = 0
    with Pool(min(cores, len(cs))) as p:
        for ci, n in p.imap_unordered(do, cs):
            done += 1; json.dump(dict(at=time.time(), completed=done, of=len(cs), unit="chunks"), open(rd + "/metrics.json.tmp", "w")); os.replace(rd + "/metrics.json.tmp", rd + "/metrics.json")
