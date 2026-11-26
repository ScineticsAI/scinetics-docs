#!/usr/bin/env python3
"""Replay check: sample items (n, seed), rebuild each chunk text from L1 twice, compare sha256 with content_sha256 and the two replays byte for byte.
usage: replay_a.py OUT_DIR N SEED [dataset]   -> writes OUT_DIR/checks/replay-<seed>.json"""
import glob, hashlib, json, os, random, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import a_render as R, build_a as B
import pyarrow as pa, pyarrow.parquet as pq
pa.set_cpu_count(1)
out, n, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
dsf = sys.argv[4] if len(sys.argv) > 4 else None
files = sorted(glob.glob(f"{out}/items/*/*.parquet"))
if dsf: files = [f for f in files if f"/items/{dsf}/" in f]
rng = random.Random(seed)
meta = [(f, pq.ParquetFile(f).metadata.num_rows) for f in files]
tot = sum(m for _, m in meta)
picks = sorted(rng.sample(range(tot), min(n, tot)))
cat = {}
def unit_out(ds, key):
    if ds not in cat:
        cat[ds] = {r["key"]: r["output"] for r in pq.read_table(B.CAT + ds + ".parquet", columns=["key", "output"]).to_pylist()}
    return cat[ds][key]
def replay(ds, rid, part, row, a, b):
    key = rid.split(":")[0]
    fields, anchor, _ = B.CFG[ds]
    f = sorted(glob.glob(unit_out(ds, key) + "/records/*.parquet"))[part]
    pf = pq.ParquetFile(f); pay = "payload" in pf.schema_arrow.names
    # locate the row group of `row`
    acc = 0
    for g in range(pf.metadata.num_row_groups):
        m = pf.metadata.row_group(g).num_rows
        if row < acc + m: break
        acc += m
    t = pf.read_row_group(g, columns=["record_id"] + [("payload." + c if pay else c) for c in fields], use_threads=False)
    assert t.column("record_id")[row - acc].as_py() == rid
    if pay: p = t.column("payload").combine_chunks(); vals = [p.field(c)[row - acc].as_py() for c in fields]
    else: vals = [t.column(c)[row - acc].as_py() for c in fields]
    return R.compose(vals)[a:b].encode("utf-8")
bad = []; k = 0; off = 0; t0 = time.time()
for f, m in meta:
    sel = [p - off for p in picks if off <= p < off + m]; off += m
    if not sel: continue
    t = pq.read_table(f).to_pylist() if False else pq.read_table(f)
    for i in sel:
        r = {c: t.column(c)[i].as_py() for c in ("item_id", "l1_dataset", "l1_record_id", "l1_part", "l1_row", "span_start", "span_end", "content_sha256", "n_bytes")}
        x1 = replay(r["l1_dataset"], r["l1_record_id"], r["l1_part"], r["l1_row"], r["span_start"], r["span_end"])
        x2 = replay(r["l1_dataset"], r["l1_record_id"], r["l1_part"], r["l1_row"], r["span_start"], r["span_end"])
        ok = x1 == x2 and hashlib.sha256(x1).hexdigest() == r["content_sha256"] and len(x1) == r["n_bytes"]
        k += 1
        if not ok: bad.append(r["item_id"])
res = dict(n=k, seed=seed, mismatches=len(bad), bad=bad[:20], population=tot, secs=round(time.time() - t0, 1), dataset=dsf)
os.makedirs(out + "/checks", exist_ok=True)
json.dump(res, open(f"{out}/checks/replay-{seed}{'-'+dsf if dsf else ''}.json", "w"), indent=1)
print(res)
