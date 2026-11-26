"""C1: summary of the v4 patch segment (items/final, facets/final): counts, bytes, per-kind states, uniqueness and join checks against T9-05 items. Writes results/c1_summary.json."""
import os, sys, json, glob, time, duckdb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
con = duckdb.connect(); con.execute(f"set threads={int(float(os.environ.get('RESOURCE_CPU_CORES', 32)))}; set memory_limit='{os.environ.get('MEM','100GB')}'; set temp_directory='{OUT}/lookup/_tmp'")
q = lambda s: con.execute(s).fetchall(); t0 = time.time(); R = {}
I = f"{OUT}/items/final/u*.parquet"; F = f"{OUT}/facets/final/u*.parquet"
R["items"], R["distinct_item_id"], R["n_bytes"], R["base_bytes"], R["ext_bytes"], R["ext_chars"], R["trunc_items"], R["ext_withheld_protected_sum"] = q(f"select count(*), count(distinct item_id), sum(n_bytes), sum(base_n_bytes), sum(ext_n_bytes), sum(ext_n_chars), sum(facets_truncated::int), sum(ext_withheld_protected) from read_parquet('{I}')")[0]
R["by_split"] = q(f"select split, count(*), sum(ext_n_bytes) from read_parquet('{I}') group by 1 order by 1")
R["recipe"] = q(f"select recipe_id, recipe_version, count(*) from read_parquet('{I}') group by 1,2")
R["not_in_t905_items"] = q(f"select count(*) from read_parquet('{I}') i where i.item_id not in (select item_id from read_parquet('{P05}/items/build3/u*.parquet'))")[0][0]
R["base_hash_equal_released"] = q(f"select count(*), sum((i.base_content_sha256=b.content_sha256)::int) from read_parquet('{I}') i join read_parquet('{P05}/items/build3/u*.parquet') b using (item_id)")[0]
R["facets_by_kind_state"] = q(f"select facet_kind, state, count(*), count(distinct item_id) from read_parquet('{F}') group by 1,2 order by 1,2")
R["items_by_kind_rendered"] = q(f"select facet_kind, count(distinct item_id) from read_parquet('{F}') where state='rendered' group by 1 order by 1")
R["items_with_n_ext_kinds"] = q(f"select k, count(*) from (select item_id, count(distinct facet_kind) k from read_parquet('{F}') where state='rendered' group by 1) group by 1 order by 1")
R["facet_rows"], R["facet_dup_keys"] = q(f"select count(*), count(*) - count(distinct (item_id, facet_idx, facet_kind, facet_key)) from read_parquet('{F}')")[0]
R["stats_sum"] = {}
agg = {}
for f in glob.glob(f"{OUT}/stats/final/u*.json"):
    for k, v in json.load(open(f)).items():
        if isinstance(v, (int, float)) and k not in ("seconds", "l1_bytes"): agg[k] = agg.get(k, 0) + v
R["stats_sum"] = agg; R["units_done"] = len(glob.glob(f"{OUT}/stats/final/u*.json"))
R["seconds"] = time.time() - t0
os.makedirs(os.path.dirname(os.path.abspath(__file__)) + "/../results", exist_ok=True)
json.dump(R, open(os.path.dirname(os.path.abspath(__file__)) + "/../results/c1_summary.json", "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
