#!/usr/bin/env python3
"""coverage-final ledger (row level + run-length) and manifest.json. usage: finalize.py BUILD_DIR SEED [--manifest]"""
import glob, hashlib, json, os, sys, collections, time
import pyarrow as pa, pyarrow.parquet as pq
HERE = os.path.dirname(os.path.abspath(__file__))
b, seed = sys.argv[1], int(sys.argv[2])
HOLD = set(json.load(open(b + "/patch/hold/isolation_hold_ids.json"))) if os.path.exists(b + "/patch/hold/isolation_hold_ids.json") else set()
CF = "coverage-final-r2" if HOLD else "coverage-final"
cat = {r["unit_id"]: r for r in pq.read_table("/nas/nas3/users/wzc/datasets/_catalog-v3-draft/units.parquet", columns=["unit_id", "dataset", "records", "bytes"]).to_pylist() if r["dataset"] == "wwpdb-mmcif"}
patch = {}
for f in sorted(glob.glob(b + "/patch/items/B/struct-pack-v2-protected/*.parquet")):
    t = pq.read_table(f, columns=["item_id", "l1_unit_id", "l1_unit_row"]).to_pydict()
    for i, u, r in zip(t["item_id"], t["l1_unit_id"], t["l1_unit_row"]): patch[i] = (u, r)
rows = collections.defaultdict(dict)       # unit -> row -> (disposition, detail, segment)
for f in sorted(glob.glob(b + "/items/B/struct-pack-v1/*.parquet")):
    t = pq.read_table(f, columns=["item_id", "l1_unit_id", "l1_unit_row"]).to_pydict()
    for i, u, r in zip(t["item_id"], t["l1_unit_id"], t["l1_unit_row"]):
        assert r not in rows[u]
        rows[u][r] = ("excluded", "isolation_hold", "") if i in HOLD else ("item", i, "v2-protected" if i in patch else "v1")
for f in sorted(glob.glob(b + "/coverage/*.parquet")):
    for r in pq.read_table(f).to_pylist():
        if r["disposition"] == "item": continue
        for k in range(r["row_lo"], r["row_hi"] + 1):
            u = r["unit_id"]; assert k not in rows[u]
            rows[u][k] = (r["disposition"], r["detail"], "")
tot = collections.Counter(); bad = []
lr, rle = [], []
for u in sorted(cat):
    n = cat[u]["records"]
    if sorted(rows[u]) != list(range(n)): bad.append(u)
    prev = None
    for k in range(n):
        d, x, s = rows[u].get(k, ("MISSING", "", ""))
        tot[(d, x if d in ("excluded",) else "", s)] += 1
        lr.append((u, k, d, x, s))
        key = (d, x if d != "item" else "", s)
        if prev and prev["key"] == key and prev["row_hi"] == k - 1 and d != "fragment":
            prev["row_hi"] = k; prev["n"] += 1
        else:
            prev = dict(key=key, unit_id=u, row_lo=k, row_hi=k, n=1); rle.append(prev)
pa_rows = pa.table({"unit_id": [x[0] for x in lr], "unit_row": pa.array([x[1] for x in lr], pa.int32()), "disposition": [x[2] for x in lr], "detail": [x[3] for x in lr], "segment": [x[4] for x in lr]})
os.makedirs(b + "/"+CF+"", exist_ok=True)
pq.write_table(pa_rows, b + "/"+CF+"/ledger_rows.parquet.tmp", compression="zstd"); os.replace(b + "/"+CF+"/ledger_rows.parquet.tmp", b + "/"+CF+"/ledger_rows.parquet")
pq.write_table(pa.table({"l1_dataset": ["wwpdb-mmcif"] * len(rle), "unit_id": [r["unit_id"] for r in rle], "row_lo": pa.array([r["row_lo"] for r in rle], pa.int32()), "row_hi": pa.array([r["row_hi"] for r in rle], pa.int32()),
                         "disposition": [r["key"][0] for r in rle], "detail": [r["key"][1] for r in rle], "segment": [r["key"][2] for r in rle], "item_count": pa.array([r["n"] if r["key"][0] == "item" else 0 for r in rle], pa.int32())}),
               b + "/"+CF+"/ledger.parquet.tmp", compression="zstd"); os.replace(b + "/"+CF+"/ledger.parquet.tmp", b + "/"+CF+"/ledger.parquet")
res = dict(catalog_records=sum(c["records"] for c in cat.values()), ledger_rows=sum(tot.values()), difference=sum(c["records"] for c in cat.values()) - sum(tot.values()),
           units=len(cat), units_with_gaps_or_overlaps=bad, by_disposition={"%s|%s|%s" % k: v for k, v in sorted(tot.items())}, patch_items=len(patch), runs=len(rle))
json.dump(res, open(b + "/"+CF+"/summary.json", "w"), indent=1); print(json.dumps(res, indent=1))
if "--manifest" in sys.argv:
    sh = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
    files = {}
    for f in sorted(glob.glob(b + "/**/*.parquet", recursive=True)):
        rel = os.path.relpath(f, b)
        if rel.startswith("tokens/") or rel.startswith("screen/") or rel.startswith("patch/screen"): pass
        files[rel] = dict(rows=pq.ParquetFile(f).metadata.num_rows, sha256=sh(f), bytes=os.path.getsize(f))
    man = dict(build_id="struct-pack-s20261111", ticket="T9-08", seed=seed, l1_catalog="/nas/nas3/users/wzc/datasets/_catalog-v3-draft/units.parquet", l1_dataset="wwpdb-mmcif",
               l1_records=res["catalog_records"], recipe=dict(id="struct-pack", versions=[1, 2], doc="maps/T9-item-card/tickets/08-build-wwpdb-structure-pack/recipe-struct-pack.md"),
               code={n: sh(os.path.join(HERE, n)) for n in ("structlib.py", "build_struct.py", "screen_seq.py", "hits.py", "finalize.py", "replay.py", "compare_runs.py", "analyze.py")},
               protected_inputs=dict(screen_v1="/nas/nas3/users/wzc/datasets/three-pools-v1/screen-v1/protected", seq_hashes="/nas/nas6/users/wzc/datasets/training-items-v1/_review-t9-03/protected_hashes.json",
                                     seqB="/nas/nas3/users/wzc/datasets/training-items-v1/prot-pack-s20261111/protected/seqB_full.json"),
               license_registry="maps/T9-item-card/tickets/08-build-wwpdb-structure-pack/item-license-registry.json", files=files, files_total=len(files))
    tmp = b + "/manifest.json.tmp"; json.dump(man, open(tmp, "w"), indent=1); os.replace(tmp, b + "/manifest.json")
