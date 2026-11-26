"""Stage C: build items / coverage / crossref / hold rows per tranche. Task = (tranche group g, slice k of KS). Rerun-safe per tranche (stats json last).
Env T909_OUT = output dir; --force-fresh is NOT a skip bypass: a fresh rebuild uses a different T909_OUT (nothing to skip).
usage: zinc_c.py [tid,tid,...]   (explicit tranche ids, else all of this shard's tasks)"""
import hashlib, json, os, sys, time, glob
from multiprocessing import Pool
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zinclib as Z
KS = 4; NTR = 4275; BATCH = 1_000_000
RC = hashlib.sha256(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "zinclib.py"), "rb").read()).hexdigest()
BUILD_ID = "t9-09-zinc20-20261111"
LIC = "PERMITTED_INTERNAL_NONCOMMERCIAL:zinc20"
REASON = {1: "alias_of_canonical:zinc_same_inchikey", 2: "alias_of_canonical:pubchem_item_same_inchikey", 3: "core_withheld:isolation_hold", 4: "missing_core:no_inchikey"}
_G = {}


def load_status(g):
    if g in _G: return _G[g]
    fs = sorted(glob.glob(f"{Z.OUT}/status/g{g:02d}/b*.parquet"))
    t = pa.concat_tables([pq.read_table(f) for f in fs])
    tid = t["tid"].to_numpy(); od = t["ord"].to_numpy(); st = t["st"].to_numpy(); aux = t["aux"].to_numpy()
    o = np.lexsort((od, tid)); tid, od, st, aux = tid[o], od[o], st[o], aux[o]
    _G.clear(); _G[g] = (tid, od, st, aux)
    return _G[g]


def runs(ords, reasons):
    """run-length encode consecutive (by position, ordinals are 0..n-1 contiguous) equal reasons -> rows (row_lo,row_hi,reason,n)"""
    out = []; i = 0; n = len(reasons)
    while i < n:
        j = i
        while j + 1 < n and reasons[j + 1] == reasons[i]: j += 1
        out.append((int(ords[i]), int(ords[j]), reasons[i], j - i + 1)); i = j + 1
    return out


def build_tranche(args):
    """Streams the .txt unit part by part, row group by row group; item rows flushed every BATCH items to items/t<tid>/p<k>.parquet."""
    t, g = args
    tid = t["tid"]; dst = f"{Z.OUT}/stats_c/t{tid:04d}.json"
    if os.path.exists(dst): return tid, 0, "skip"
    t0 = time.time()
    import shutil
    idir = f"{Z.OUT}/items/t{tid:04d}"
    if os.path.isdir(idir): shutil.rmtree(idir)          # stale partial output of this tranche (no stats json = unfinished)
    stt, sod, sst, saux = load_status(g)
    lo = np.searchsorted(stt, tid, "left"); hi = np.searchsorted(stt, tid, "right")
    od = sod[lo:hi]; st = sst[lo:hi]; aux = saux[lo:hi]; n = len(od)
    ukey = t["txt_key"][:16]
    def W(path, table):
        os.makedirs(os.path.dirname(path), exist_ok=True); tmp = path + f".tmp{os.getpid()}"
        pq.write_table(table, tmp, compression="zstd", compression_level=6); os.replace(tmp, path)
    A = None; h = hashlib.sha256(); nbody = 0; nitems = 0; pk = 0; xr = []; hold = []; pos = 0
    def reset(): return {k: [] for k in ["anchor_value", "zinc_id", "l1_unit_row", "content_sha256", "n_chars", "n_bytes", "n_alias_rows", "split"]}
    def flush(A, pk):
        m = len(A["anchor_value"])
        if not m: return
        def const(v, typ=pa.string()): return pa.array([v] * m, typ)
        cols = {"anchor_value": pa.array(A["anchor_value"]), "zinc_id": pa.array(A["zinc_id"], pa.int64()), "l1_unit_id": const(ukey), "l1_unit_row": pa.array(A["l1_unit_row"], pa.int32()),
                "content_sha256": pa.array(A["content_sha256"], pa.binary(32)), "n_chars": pa.array(A["n_chars"], pa.int32()), "n_bytes": pa.array(A["n_bytes"], pa.int32()),
                "n_alias_rows": pa.array(A["n_alias_rows"], pa.int32()), "split": pa.array(A["split"]),
                "item_type": const("B"), "anchor_ns": const("inchikey"), "provenance": const("rendered"), "recipe_id": const(Z.RECIPE_ID), "recipe_version": const(Z.RECIPE_VERSION, pa.int8()),
                "recipe_code_sha256": const(RC), "n_facets": const(2, pa.int8()), "evidence_best": const(3, pa.int8()), "evidence_worst": const(3, pa.int8()), "license_id": const(LIC), "license_verdict": const("ALLOW"),
                "license_mode": const("item-registry:desk-approved, licence text not verified"), "build_id": const(BUILD_ID), "build_seed": const(Z.SEED, pa.int32())}
        W(f"{idir}/p{pk:03d}.parquet", pa.table(cols))
    prev_ord = -1
    for fp in Z.parts(t["txt_out"]):
        pf = pq.ParquetFile(fp)
        for rg in range(pf.metadata.num_row_groups):
            tb = pf.read_row_group(rg, columns=["ordinal", "payload"])
            f = tb["payload"].combine_chunks().field("fields")
            ords = tb["ordinal"].to_pylist(); L = {k: f.field(k).to_pylist() for k in ["zinc_id", "smiles", "inchikey", "mwt", "logp", "reactive", "purchasable", "tranche_name", "features"]}
            for i in range(len(ords)):
                p = pos + i
                assert od[p] == ords[i], (tid, p, od[p], ords[i])
                s = int(st[p])
                if s == 0:
                    if A is None: A = reset()
                    key = L["inchikey"][i]; zid = L["zinc_id"][i]
                    body = Z.render(zid, key, L["smiles"][i], L["mwt"][i], L["logp"][i], L["reactive"][i], L["purchasable"][i], L["tranche_name"][i], L["features"][i])
                    b = body.encode("utf-8"); d = hashlib.sha256(b).digest()
                    A["anchor_value"].append(key); A["zinc_id"].append(int(zid)); A["l1_unit_row"].append(ords[i]); A["content_sha256"].append(d)
                    A["n_chars"].append(len(body)); A["n_bytes"].append(len(b)); A["n_alias_rows"].append(int(aux[p])); A["split"].append(Z.split_of(key))
                    h.update(key.encode()); h.update(d); nbody += len(b); nitems += 1
                    if len(A["anchor_value"]) >= BATCH: flush(A, pk); pk += 1; A = reset()
                elif s == 2: xr.append((ords[i], int(L["zinc_id"][i]), int(aux[p])))
                elif s == 3: hold.append((ords[i], int(L["zinc_id"][i]), L["inchikey"][i], Z.split_of(L["inchikey"][i])))
            pos += len(ords)
    assert pos == n, (tid, pos, n)
    if A is not None: flush(A, pk)
    # coverage runs from the status array (vectorised)
    codes = np.where(st == 0, 0, st).astype(np.int8); brk = np.flatnonzero(np.diff(codes)) + 1
    starts = np.concatenate([[0], brk]); ends = np.concatenate([brk, [n]]) if n else np.array([], int)
    NAME = {0: "item", **REASON}
    rr = [(int(od[a]), int(od[b - 1]), NAME[int(codes[a])], int(b - a)) for a, b in zip(starts, ends)]
    W(f"{Z.OUT}/coverage/t{tid:04d}.parquet", pa.table({"unit": pa.array([ukey] * len(rr)), "row_lo": [r[0] for r in rr], "row_hi": [r[1] for r in rr], "reason": [r[2] for r in rr], "n": [r[3] for r in rr]}))
    if xr: W(f"{Z.OUT}/crossref/t{tid:04d}.parquet", pa.table({"ord": pa.array([a for a, _, _ in xr], pa.int32()), "zinc_id": pa.array([b for _, b, _ in xr], pa.int64()), "pubchem_cid": pa.array([c for _, _, c in xr], pa.int64())}))
    if hold: W(f"{Z.OUT}/patch/isolation_hold/t{tid:04d}.parquet", pa.table({"ord": [a for a, _, _, _ in hold], "zinc_id": [b for _, b, _, _ in hold], "inchikey": [c for _, _, c, _ in hold], "split": [d for _, _, _, d in hold]}))
    cnt = {}
    for r in rr: cnt[r[2]] = cnt.get(r[2], 0) + r[3]
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    json.dump(dict(tid=tid, tranche=t["tranche"], rows=n, items=nitems, parts=pk + (1 if A is not None else 0), body_bytes=nbody, reasons=cnt, table_hash=h.hexdigest(), seconds=time.time() - t0), open(dst + ".tmp", "w")); os.replace(dst + ".tmp", dst)
    return tid, nitems, "ok"


def task(a):
    g, k, tids = a
    T = Z.tranches(); out = []
    for t in T:
        if t["tid"] * Z.NG // NTR != g: continue
        if tids is not None:
            if t["tid"] not in tids: continue
        elif t["tid"] % KS != k: continue
        out.append(build_tranche((t, g)))
    return g, k, sum(o[1] for o in out)


if __name__ == "__main__":
    si, sc = int(os.environ.get("RESOURCE_SHARD_INDEX", 0)), int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
    cores = int(float(os.environ.get("RESOURCE_CPU_CORES", 4)))
    tids = set(int(x) for x in sys.argv[1].split(",")) if len(sys.argv) > 1 else None
    if tids is not None:
        ts = sorted({t * Z.NG // NTR for t in tids}); tasks = [(g, 0, tids) for g in ts]
    else:
        tasks = [(g, k, None) for g in range(Z.NG) for k in range(KS) if (g * KS + k) % sc == si]
    rd = os.environ.get("RESOURCE_RUN_DIR", "."); done = 0; items = 0; t0 = time.time()
    with Pool(min(cores, len(tasks))) as p:
        for g, k, m in p.imap_unordered(task, tasks):
            done += 1; items += m
            json.dump(dict(at=time.time(), completed=done, of=len(tasks), items=items, elapsed=time.time() - t0, unit="tasks"), open(rd + "/metrics.json.tmp", "w")); os.replace(rd + "/metrics.json.tmp", rd + "/metrics.json"); print(g, k, m, flush=True)
