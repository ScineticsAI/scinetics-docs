#!/usr/bin/env python3
"""T9-10: compare two build subdirectories on the given buckets. mode 'same': every table must be identical (a rebuild with the same seed); mode 'seed': report how many content hashes differ and why.
usage: check_rebuild.py MAIN_SUB OTHER_SUB BUCKETS MODE OUT_JSON"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pyarrow as pa, pyarrow.parquet as pq
import common as C
main, other, bs, mode, outp = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")], sys.argv[4], sys.argv[5]
res = {"mode": mode, "buckets": bs, "tables": {}}
for b in bs:
    for tb in ("items", "facets", "hits", "outcome"):
        fa = "%s/%s/%s/b%03d.parquet" % (C.OUT, main, tb, b); fb = "%s/%s/%s/b%03d.parquet" % (C.OUT, other, tb, b)
        A = pq.read_table(fa); B = pq.read_table(fb)
        d = res["tables"].setdefault(tb, dict(rows_main=0, rows_other=0, identical=0, differing_buckets=[], mtime_other_newer=0))
        d["rows_main"] += A.num_rows; d["rows_other"] += B.num_rows
        d["identical"] += int(A.equals(B)); d["mtime_other_newer"] += int(os.path.getmtime(fb) > os.path.getmtime(fa))
        if not A.equals(B): d["differing_buckets"].append(b)
        if tb == "items" and mode == "seed":
            a = dict(zip(A["item_id"].to_pylist(), zip(A["content_sha256"].to_pylist(), A["ext_dropped_by_reason"].to_pylist(), A["ext_kept_by_kind"].to_pylist())))
            bb = dict(zip(B["item_id"].to_pylist(), zip(B["content_sha256"].to_pylist(), B["ext_dropped_by_reason"].to_pylist(), B["ext_kept_by_kind"].to_pylist())))
            s = res.setdefault("seed_items", dict(items_main=0, items_other=0, common=0, hash_differs=0, differs_and_truncated_in_either=0, differs_not_truncated=0, only_main=0, only_other=0))
            s["items_main"] += len(a); s["items_other"] += len(bb); s["only_main"] += len(set(a) - set(bb)); s["only_other"] += len(set(bb) - set(a))
            for k in set(a) & set(bb):
                s["common"] += 1
                if a[k][0] != bb[k][0]:
                    s["hash_differs"] += 1
                    tr = "truncated" in a[k][1] or "truncated" in bb[k][1]
                    s["differs_and_truncated_in_either"] += int(tr); s["differs_not_truncated"] += int(not tr)
json.dump(res, open(outp, "w"), indent=1); print(json.dumps(res)[:1500])
