#!/usr/bin/env python3
import os, sys
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"; os.execv(sys.executable, [sys.executable, "-s"] + sys.argv)
import json
sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import pyarrow.parquet as pq
from ops.pool_mvp_v1 import screen_v1 as S
OUT = sys.argv[1]; SC = S.Screener(S.B + "/screen-v1"); res = []
for part in ("exp", "gene", "run"):
    t = pq.read_table(f"{OUT}/items/{part}/items.parquet", columns=["item_id", "body", "split"]).to_pydict()
    for iid, b, sp in zip(t["item_id"], t["body"], t["split"]):
        for ch, r, ev in SC.screen_body(b):
            if r != "PASS_SCOPED": res.append(dict(item_id=iid, split=sp, channel=ch, result=r, evidence=ev))
json.dump(res, open(f"{OUT}/checks/screen_non_pass.json", "w"), indent=1); print(len(res), res[:5])
