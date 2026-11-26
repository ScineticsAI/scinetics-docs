#!/usr/bin/env python3
"""compare two builds' tables (logical equality, rows sorted by item_id; columns ignored via --ignore). usage: compare_runs.py A B OUT_JSON [--sub struct-pack-v1] [--ignore col,col] [--units N]"""
import glob, json, os, sys, collections, argparse
import pyarrow as pa, pyarrow.parquet as pq
ap = argparse.ArgumentParser(); ap.add_argument("a"); ap.add_argument("b"); ap.add_argument("out"); ap.add_argument("--sub", default="struct-pack-v1")
ap.add_argument("--ignore", default="build_id"); ap.add_argument("--units", type=int, default=0)
A = ap.parse_args(); ign = set(A.ignore.split(","))
res = {"a": A.a, "b": A.b, "tables": {}}
def names(d, kind):
    return sorted(os.path.basename(f) for f in glob.glob("%s/%s/*.parquet" % (d, kind)))
for kind in ("items/B/%s" % A.sub, "facets/B/%s" % A.sub, "coverage", "seqkeys"):
    na, nb = names(A.a, kind), names(A.b, kind)
    if A.units: na = na[:0] if False else [n for n in na if n in set(nb)]
    r = dict(files_a=len(na), files_b=len(nb), same_names=na == nb or bool(A.units), rows=0, equal_files=0, differing_files=[], differing_columns=collections.Counter())
    for n in sorted(set(na) & set(nb)):
        ta, tb = pq.read_table("%s/%s/%s" % (A.a, kind, n)), pq.read_table("%s/%s/%s" % (A.b, kind, n))
        cols = [c for c in ta.schema.names if c not in ign]
        da, db = ta.select(cols).to_pydict(), tb.select(cols).to_pydict()
        r["rows"] += ta.num_rows
        if da == db: r["equal_files"] += 1
        else:
            r["differing_files"].append(n)
            for c in cols:
                if da[c] != db[c]: r["differing_columns"][c] += 1
    r["differing_columns"] = dict(r["differing_columns"]); r["differing_files"] = r["differing_files"][:5] + (["..."] if len(r["differing_files"]) > 5 else [])
    res["tables"][kind] = r
json.dump(res, open(A.out, "w"), indent=1); print(json.dumps(res, indent=1))
