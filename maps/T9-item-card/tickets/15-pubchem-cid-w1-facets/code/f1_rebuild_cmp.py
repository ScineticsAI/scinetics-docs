#!/usr/bin/env python3
"""F1: compare the same-seed rebuild (tag rebuild3, written to separate files by a fresh run) with the main build (tag final), unit by unit: items and facets tables must be equal (Table.equals)."""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import *
import pyarrow.parquet as pq
R = {"units": 0, "items_equal": 0, "facets_equal": 0, "items_rows": 0, "inode_differs": 0, "diff_units": []}
for f in sorted(glob.glob(f"{OUT}/items/rebuild3/u*.parquet")):
    u = os.path.basename(f); R["units"] += 1
    a, b = pq.read_table(f), pq.read_table(f"{OUT}/items/final/{u}"); R["items_rows"] += a.num_rows
    R["items_equal"] += int(a.equals(b)); R["facets_equal"] += int(pq.read_table(f"{OUT}/facets/rebuild3/{u}").equals(pq.read_table(f"{OUT}/facets/final/{u}")))
    R["inode_differs"] += int(os.stat(f).st_ino != os.stat(f"{OUT}/items/final/{u}").st_ino)
    if not a.equals(b): R["diff_units"].append(u)
json.dump(R, open(HERE + "/../results/f1_rebuild.json", "w"), indent=1); print(json.dumps(R))
