#!/usr/bin/env python3
"""I1: final (recipe version 5) vs the interim build full2 (same code except the version number): content_sha256 and facet rows must be equal item by item; then licence retag summary (J1).
Writes results/i1_compare.json and results/licence-retag-t915.csv (+ copy in OUT/patch/license_retag_t915/)."""
import os, sys, json, csv, duckdb
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import *
con = duckdb.connect(); con.execute(f"set threads={int(float(os.environ.get('RESOURCE_CPU_CORES', 48)))}; set memory_limit='{os.environ.get('MEM','120GB')}'; set temp_directory='{OUT}/lookup/_tmp'")
q = lambda s: con.execute(s).fetchall()
R = {}
R["items_final_vs_full2"] = q(f"select count(*), sum((a.content_sha256=b.content_sha256)::int), sum((a.recipe_version=5 and b.recipe_version=4)::int) from read_parquet('{OUT}/items/final/u*.parquet') a join read_parquet('{OUT}/items/full2/u*.parquet') b using (item_id)")[0]
R["item_counts"] = q(f"select (select count(*) from read_parquet('{OUT}/items/final/u*.parquet')), (select count(*) from read_parquet('{OUT}/items/full2/u*.parquet'))")[0]
R["facet_rows_final_full2"] = q(f"select (select count(*) from read_parquet('{OUT}/facets/final/u*.parquet')), (select count(*) from read_parquet('{OUT}/facets/full2/u*.parquet'))")[0]
reg = json.load(open(HERE + "/../licence-registry.t915.json"))["sources"]
rows = q(f"select license_id, facet_kind, state, count(*), count(distinct item_id) from read_parquet('{OUT}/facets/final/u*.parquet') group by 1,2,3 order by 1,2,3")
os.makedirs(OUT + "/patch/license_retag_t915", exist_ok=True)
out = [["source_id", "facet_kind", "state", "n_facets", "n_items", "tag_class", "license_string_found", "evidence"]]
for lid, k, st, n, ni in rows:
    r = reg.get(lid, {"tag": "INTERNAL_RESEARCH_USER_APPROVED", "string": "unverified", "evidence": "none"})
    out.append([lid, k, st, n, ni, r["tag"], r["string"], r["evidence"]])
for d in (HERE + "/../results/licence-retag-t915.csv", OUT + "/patch/license_retag_t915/retag.csv"):
    csv.writer(open(d, "w")).writerows(out)
R["item_license_verdicts"] = q(f"select license_verdict, count(*) from read_parquet('{OUT}/items/final/u*.parquet') group by 1")
json.dump(R, open(HERE + "/../results/i1_compare.json", "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
