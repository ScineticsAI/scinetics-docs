#!/usr/bin/env python3
"""T9-12 key-fix re-check: re-render the two changed experiment items twice in a fresh process and compare with the item table; also confirm they cite their own units only."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aelib as A
import pyarrow.parquet as pq
OUT = sys.argv[1]; inp = A.Inputs(OUT); t = {r["item_id"]: r for r in pq.read_table(f"{OUT}/items/exp/items.parquet").to_pylist()}; f = pq.read_table(f"{OUT}/items/exp/facets.parquet").to_pylist()
res = {}
for acc in ("E-PROT-31", "E-PROT-53"):
    b1 = A.render_exp(acc, inp.E[acc], inp)[0]; b2 = A.render_exp(acc, inp.E[acc], inp)[0]; iid = "B:ae_exp:" + acc
    units = set(); 
    for r in f:
        if r["item_id"] == iid: units |= {x["unit"] for x in json.loads(r["refs_json"])}
    srcs = sorted({inp.ubykey[u]["source_uri"].split("/")[-1] for u in units})
    res[acc] = dict(twice_equal=b1 == b2, equals_table=A.sha(b1) == t[iid]["content_sha256"], cited_file_names=srcs, foreign_named=[x for x in srcs if not x.startswith(acc)])
json.dump(res, open(f"{OUT}/checks/t912_keyfix_recheck.json", "w"), indent=1); print(json.dumps(res, indent=1))
