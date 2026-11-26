"""Stage A: per tranche (.txt unit): keys + pair check vs the .smi copy. Chunk = 100 consecutive tranches; one process per chunk.
Writes OUT/kb/b<bb>/c<chunk>.parquet (h1,h2,tid,ord) and OUT/stats_a/c<chunk>.json (pair-check counts per tranche). Rerun-safe: chunk skipped when its stats json exists."""
import json, os, sys, time
from multiprocessing import Pool
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zinclib as Z
CH = 100


def do_chunk(ci):
    dst = f"{Z.OUT}/stats_a/c{ci:03d}.json"
    if os.path.exists(dst): return ci, "skip", 0
    T = Z.tranches()[ci * CH:(ci + 1) * CH]
    t0 = time.time(); H1, H2, TID, ORD = [], [], [], []; st = []
    for t in T:
        tx = Z.read_txt(t["txt_out"]); so, si, ss = Z.read_smi(t["smi_out"])
        n = len(tx["ordinal"])
        keys = tx["inchikey"]
        nokey = sum(1 for k in keys if not k)
        hh = [Z.h128(k) if k else (0, 0) for k in keys]
        H1 += [a for a, _ in hh]; H2 += [b for _, b in hh]; TID += [t["tid"]] * n; ORD += tx["ordinal"]
        # pair check: positional (ordinal order) and as multiset of (id, smiles)
        pos = len(so) == n and all(a == int(b) and c == d for a, b, c, d in zip(si, tx["zinc_id"], ss, tx["smiles"])) if False else None
        same_pos = sum(1 for a, b, c, d in zip(si, tx["zinc_id"], ss, tx["smiles"]) if str(a) == str(b) and c == d) if len(si) == n else -1
        ms = same_pos == n or (sorted(zip(map(str, si), ss)) == sorted(zip(map(str, tx["zinc_id"]), tx["smiles"])))
        nonnum = sum(1 for z in tx["zinc_id"] if z is None or not str(z).isdigit())
        st.append(dict(tid=t["tid"], tranche=t["tranche"], txt_rows=n, smi_rows=len(si), catalog_txt=t["txt_n"], catalog_smi=t["smi_n"], same_pos=same_pos, multiset_equal=bool(ms), no_inchikey=nokey, zinc_id_nonnumeric=nonnum,
                       ord_sorted=all(a < b for a, b in zip(tx["ordinal"], tx["ordinal"][1:])), txt_has_extra_fields=True))
    h1 = np.array(H1, np.uint64); h2 = np.array(H2, np.uint64); tid = np.array(TID, np.uint16); od = np.array(ORD, np.uint32)
    b = (h1 >> np.uint64(58)).astype(np.int64)
    for bb in range(Z.NB):
        m = b == bb
        d = f"{Z.OUT}/kb/b{bb:02d}"; os.makedirs(d, exist_ok=True)
        tmp = f"{d}/c{ci:03d}.parquet.tmp{os.getpid()}"
        pq.write_table(pa.table({"h1": h1[m], "h2": h2[m], "tid": tid[m], "ord": od[m]}), tmp, compression="zstd")
        os.replace(tmp, f"{d}/c{ci:03d}.parquet")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    json.dump(dict(chunk=ci, rows=int(len(h1)), seconds=time.time() - t0, tranches=st), open(dst + ".tmp", "w")); os.replace(dst + ".tmp", dst)
    return ci, "ok", len(h1)


if __name__ == "__main__":
    si, sc = int(os.environ.get("RESOURCE_SHARD_INDEX", 0)), int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
    cores = int(float(os.environ.get("RESOURCE_CPU_CORES", 4)))
    nch = (len(Z.tranches()) + CH - 1) // CH
    cs = [c for c in range(nch) if c % sc == si]
    if len(sys.argv) > 1: cs = [int(x) for x in sys.argv[1].split(",")]
    rd = os.environ.get("RESOURCE_RUN_DIR", "."); t0 = time.time(); done = 0; rows = 0
    with Pool(min(cores, len(cs))) as p:
        for ci, s, n in p.imap_unordered(do_chunk, cs):
            done += 1; rows += n
            json.dump(dict(at=time.time(), completed=done, of=len(cs), rows=rows, elapsed=time.time() - t0, unit="chunks"), open(rd + "/metrics.json.tmp", "w")); os.replace(rd + "/metrics.json.tmp", rd + "/metrics.json")
            print(ci, s, n, flush=True)
