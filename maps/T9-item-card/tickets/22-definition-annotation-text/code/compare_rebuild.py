#!/usr/bin/env python3
"""T9-22: compare a rebuild with the main build, table by table (pyarrow Table.equals after sorting on the key), and a seed-control build item by item.
usage: compare_rebuild.py MAIN REBUILD_MAIN PC REBUILD_PC SEEDCTL_MAIN OUTJSON"""
import glob, json, os, sys, hashlib
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
M, RM, P, RP, SC, OUTJ = sys.argv[1:7]
res = {"tables": {}, "seed_control": {}}
def rd(p): return pq.read_table(p)
def eq(a, b, key):
    ta, tb = rd(a), rd(b)
    ta = ta.take(pc.sort_indices(ta, sort_keys=[(k, "ascending") for k in key])); tb = tb.take(pc.sort_indices(tb, sort_keys=[(k, "ascending") for k in key]))
    return dict(rows_a=ta.num_rows, rows_b=tb.num_rows, equal=ta.equals(tb), mtime_a=int(os.path.getmtime(a)), mtime_b=int(os.path.getmtime(b)))
for ns in ("interpro", "pfam", "go", "pcsrc"):
    res["tables"]["items/" + ns] = eq("%s/items/B/defn-pack-v1/%s.parquet" % (M, ns), "%s/items/B/defn-pack-v1/%s.parquet" % (RM, ns), ["item_id"])
    res["tables"]["facets/" + ns] = eq("%s/facets/B/defn-pack-v1/%s.parquet" % (M, ns), "%s/facets/B/defn-pack-v1/%s.parquet" % (RM, ns), ["item_id", "facet_idx"])
    res["tables"]["bodies/" + ns] = eq("%s/bodies/%s.parquet" % (M, ns), "%s/bodies/%s.parquet" % (RM, ns), ["item_id"])
    res["tables"]["ledger/" + ns] = eq("%s/ledger/%s.parquet" % (M, ns), "%s/ledger/%s.parquet" % (RM, ns), ["record_id"])
    res["tables"]["events/" + ns] = eq("%s/events/%s.parquet" % (M, ns), "%s/events/%s.parquet" % (RM, ns), ["item_id", "channel", "evidence"])
res["tables"]["pc/seg"] = eq(P + "/seg/pc_annotation/part-0.parquet", RP + "/seg/pc_annotation/part-0.parquet", ["item_id"])
res["tables"]["pc/ledger"] = eq(P + "/ledger/pcdesc.parquet", RP + "/ledger/pcdesc.parquet", ["record_id"])
res["tables"]["pc/records"] = eq(P + "/side/pc_records.parquet", RP + "/side/pc_records.parquet", ["record_id"])
res["tables"]["pc/events"] = eq(P + "/events/pcdesc.parquet", RP + "/events/pcdesc.parquet", ["item_id", "channel", "evidence"])
res["all_equal"] = all(v["equal"] for v in res["tables"].values())
res["rebuild_files_newer_than_main"] = all(v["mtime_b"] >= v["mtime_a"] for v in res["tables"].values())
# seed control
for ns in ("interpro", "pfam", "go"):
    a = rd("%s/items/B/defn-pack-v1/%s.parquet" % (M, ns)).to_pylist(); b = {r["item_id"]: r for r in rd("%s/items/B/defn-pack-v1/%s.parquet" % (SC, ns)).to_pylist()}
    diff = [r["item_id"] for r in a if r["item_id"] in b and r["content_sha256"] != b[r["item_id"]]["content_sha256"]]
    capped = [r["item_id"] for r in a if r["facets_truncated"]]
    col = sorted({k for r in a for k, v in r.items() if r["item_id"] in b and b[r["item_id"]][k] != v and k not in ("content_sha256",)})
    res["seed_control"][ns] = dict(items=len(a), items_in_seedctl=len(b), content_differs=len(diff), items_with_a_cap_that_bit=len(capped), differing_items_all_capped=set(diff) <= set(capped), other_columns_that_differ=col)
json.dump(res, open(OUTJ, "w"), indent=1); print(json.dumps(res, indent=1)[:3000])
