#!/usr/bin/env python3
"""T9-08 replay: re-render sampled items from L1 through ops/l1_v3/reader.py (a different read path from the bulk builder), twice each;
bytes and hashes must equal the item table. usage: replay.py BUILD_DIR SUBDIR N SEED OUT_JSON [--patch]  (SUBDIR e.g. struct-pack-v1 / struct-pack-v2-protected)"""
import os, sys
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"; os.execv(sys.executable, [sys.executable, "-s"] + sys.argv)
import glob, hashlib, json, random, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import pyarrow as pa, pyarrow.parquet as pq
import structlib as S, build_struct as B
from ops.l1_v3 import reader
build, sub, n, seed, outp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
files = sorted(glob.glob("%s/items/B/%s/*.parquet" % (build, sub)))
rng = random.Random(seed)
sel = []
tabs = {}
for f in rng.sample(files, min(len(files), max(1, n // 5))):
    t = pq.read_table(f, columns=["item_id", "l1_record_id", "content_sha256", "n_bytes", "recipe_version", "build_seed", "facets_truncated", "drop_line_sha256_json"]).to_pylist()
    sel += rng.sample(t, min(len(t), 5))
sel = sel[:n]
res = dict(n=len(sel), ok=0, bad=[], truncated_in_sample=sum(1 for r in sel if r["facets_truncated"]), seconds=None)
t0 = time.time()
for r in sel:
    hs = []
    for rep in range(2):
        m = reader.read_record(r["l1_record_id"])
        a = reader.children(r["l1_record_id"], "atoms")
        ad = B.atoms_dict([S.filter_atoms(a)] if a is not None and a.num_rows else [])
        b = B.build_item(m, m["src_rest_text"], ad, r["build_seed"], r["recipe_version"], drop=frozenset(json.loads(r["drop_line_sha256_json"] or "[]")))
        hs.append((hashlib.sha256(b["body"].encode()).hexdigest(), len(b["body"].encode())))
    if hs[0] == hs[1] == (r["content_sha256"], r["n_bytes"]):
        res["ok"] += 1
    else:
        res["bad"].append(r["item_id"])
res["seconds"] = round(time.time() - t0, 1)
json.dump(res, open(outp, "w"), indent=1); print(json.dumps(res))
