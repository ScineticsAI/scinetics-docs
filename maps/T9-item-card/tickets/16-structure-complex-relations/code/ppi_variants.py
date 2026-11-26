"""variant of each ppiref v3 unit: from the v2 input manifest (job.input) of manifest.migrated_from. Output parquet (v3_unit, variant, input)."""
import glob, json, os, re, sys
import pyarrow as pa, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import t16lib as L
us = sorted(r["v3_unit"] for r in pq.read_table(L.CATALOG, columns=["dataset", "v3_unit"]).to_pylist() if r["dataset"] == "ppiref")
def one(u):
    M = json.load(open(u + "/manifest.json")); mf = M.get("migrated_from")
    if not mf: return u, None, "NO_migrated_from:" + json.dumps({k: M[k] for k in M if k in ("source", "sources", "input", "origin")})[:200]
    d = mf
    while not os.path.basename(d).startswith("input-"): d = os.path.dirname(d)
    try: inp = json.load(open(d + "/manifest.json"))["job"]["input"]
    except Exception as e: inp = "NOMANIFEST:" + mf
    m = re.search(r"/ppiref/(.+?)(\.zip!?)?(/|$)", inp)
    return u, (m.group(1) if m else None), inp
with ThreadPoolExecutor(16) as ex: rows = list(ex.map(one, us))
pq.write_table(pa.table({"v3_unit": [r[0] for r in rows], "variant": [r[1] for r in rows], "input": [r[2] for r in rows]}), sys.argv[1])
import collections; print(collections.Counter(r[1] for r in rows)); print(collections.Counter(re.sub(r"input-[0-9a-f]+", "input-X", r[2])[-90:] for r in rows).most_common(8))
