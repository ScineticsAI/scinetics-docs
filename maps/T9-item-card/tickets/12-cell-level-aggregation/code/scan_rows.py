"""T9-12 stage 0: per catalog row of nas4-supplemental restricted to expression-atlas-human and change-seq: records, stored bytes (stat only), existence. Shards over rows."""
import os, sys, json
from concurrent.futures import ThreadPoolExecutor
import pyarrow.parquet as pq, pyarrow as pa
C = "/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/nas4-supplemental.parquet"
OUT = sys.argv[1]
sh = int(os.environ.get("RESOURCE_SHARD_INDEX", 0)); n = int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
rows = pq.read_table(C).to_pylist()
sel = [(i, r) for i, r in enumerate(rows) if ("expression-atlas-human" in r["source_uri"] or "change-seq" in r["source_uri"]) and i % n == sh]
def sz(o):
    tot = 0; nf = 0
    if not o or not os.path.isdir(o): return (0, 0, 0)
    for dp, dn, fn in os.walk(o):
        for f in fn:
            try: tot += os.lstat(os.path.join(dp, f)).st_size; nf += 1
            except OSError: pass
    return (tot, nf, 1)
with ThreadPoolExecutor(48) as ex:
    res = list(ex.map(lambda ir: sz(ir[1]["output"]), sel))
out = []
for (i, r), (b, nf, e) in zip(sel, res):
    out.append(dict(cat_row=i, key=r["key"], source_uri=r["source_uri"], output=r["output"], records=r["records"], schema_version=r["schema_version"], dedup_class=r["dedup_class"], dedup_canonical_key=r["dedup_canonical_key"], exists=e, bytes=b, nfiles=nf))
os.makedirs(OUT, exist_ok=True)
pq.write_table(pa.Table.from_pylist(out), f"{OUT}/rows_{sh}.parquet")
print(len(out), sum(o["bytes"] for o in out), flush=True)
