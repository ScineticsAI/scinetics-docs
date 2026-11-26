"""Per v2 catalog group: sum of file sizes under output/records (stat only, no reads). Shard over groups' rows."""
import os, sys, json, glob
from concurrent.futures import ThreadPoolExecutor
import pyarrow.parquet as pq
C = "/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/"
OUT = sys.argv[1]
sh = int(os.environ.get("RESOURCE_SHARD_INDEX", 0)); n = int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
SKIP = {"bern2","zinc20-2d","zinc20-3d"} if False else set()
names = sorted(f[:-8] for f in os.listdir(C) if f.endswith(".parquet") and "alias" not in f)
def size_dir(o):
    tot = 0; ex = os.path.isdir(o)
    if not ex: return 0, 0
    for dp, dn, fn in os.walk(o):
        for f in fn:
            try: tot += os.lstat(os.path.join(dp, f)).st_size
            except OSError: pass
    return tot, 1
res = {}
for gi, g in enumerate(names):
    if gi % n != sh: continue
    rows = pq.read_table(C + g + ".parquet", columns=["output", "records"]).to_pylist()
    outs = sorted(set(r["output"] for r in rows if r["output"]))
    with ThreadPoolExecutor(48) as ex:
        r = list(ex.map(size_dir, outs))
    res[g] = {"outputs": len(outs), "exist": sum(e for _, e in r), "bytes": sum(b for b, _ in r), "rows": len(rows), "records": sum(int(x["records"]) for x in rows)}
    print(g, res[g], flush=True)
os.makedirs(OUT, exist_ok=True)
json.dump(res, open(f"{OUT}/bytes_{sh}.json", "w"), indent=1)
