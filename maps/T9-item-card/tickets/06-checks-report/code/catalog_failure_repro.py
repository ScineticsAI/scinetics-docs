#!/usr/bin/env python3
"""read-only repro of the A-text / pmc-oa replay failures on the default reader catalog. usage: catalog_failure_repro.py OUT_JSON PER_DS SEED   (run it with L1_V3_CATALOG unset, then set)
Samples PER_DS items per A dataset (and from pmc-oa) with random.Random(SEED) over the item tables, replays each ONCE with reader.read_record(record_id, dataset=ds, columns=fields) exactly as item_checks.py _a_one does,
and records ok/error text and the reader's catalog."""
import glob, hashlib, json, os, random, sys
OPS = sys.argv[4] if len(sys.argv) > 4 else "/nas/nas8/users/wzc/code/scinetics-data/ops"
sys.path[:0] = [OPS, "/nas/nas8/users/wzc/code/scinetics-data", "/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/03-build-a-text"]
import pyarrow.parquet as pq
import a_render as R, build_a as B
from l1_v3 import reader
out, per, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
A = "/nas/nas6/users/wzc/datasets/training-items-v1/a-20261111-r1/items/"
P = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-09-pmc-oa-20261111/items/"
rng = random.Random(seed); res = []
sets = [(ds, sorted(glob.glob(A + ds + "/*.parquet"))) for ds in B.CFG] + [("pmc-oa-xml-txt-partial", sorted(glob.glob(P + "*.parquet")))]
for ds, files in sets:
    for f in rng.sample(files, min(len(files), per)):
        t = pq.read_table(f, columns=["item_id", "l1_dataset", "l1_record_id", "span_start", "span_end", "content_sha256"])
        if t.num_rows == 0:
            continue
        i = rng.randrange(t.num_rows); r = {c: t[c][i].as_py() for c in t.column_names}
        fields = B.CFG.get(ds, (["text"],))[0]
        try:
            row = reader.read_record(r["l1_record_id"], dataset=ds, columns=fields)
            pay = row.get("payload") if isinstance(row.get("payload"), dict) else None
            vals = [(pay.get(c) if pay is not None else row.get(c)) for c in fields]
            txt = R.compose(vals)[r["span_start"]:r["span_end"]]
            ok = hashlib.sha256(txt.encode()).hexdigest() == r["content_sha256"]; err = "" if ok else "hash mismatch"
        except Exception as e:
            ok = False; err = "%s(%s)" % (type(e).__name__, str(e)[:300])
        res.append(dict(dataset=ds, item_id=r["item_id"], record_id=r["l1_record_id"], unit_file=os.path.basename(f), ok=ok, error=err))
json.dump(dict(reader_catalog=reader.CATALOG, L1_V3_CATALOG_env=os.environ.get("L1_V3_CATALOG"), seed=seed, per_dataset=per, results=res), open(out, "w"), indent=1)
print(reader.CATALOG, sum(1 for x in res if x["ok"]), "ok of", len(res))
