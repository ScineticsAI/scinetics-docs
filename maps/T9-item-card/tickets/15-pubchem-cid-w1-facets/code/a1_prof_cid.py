"""A1: profile the six canonical pubchem-cid tables against the compound pack anchor table. usage: a1_prof_cid.py kind [kind...]"""
import os, sys, json, time, duckdb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
con = duckdb.connect(); con.execute(f"set threads={int(float(os.environ.get('RESOURCE_CPU_CORES', 16)))}; set memory_limit='{os.environ.get('MEM','60GB')}'; set temp_directory='{OUT}/lookup/_tmp'")
os.makedirs(OUT + "/profile", exist_ok=True)
con.execute(f"create view an as select cid, has_item, held from read_parquet('{OUT}/lookup/anchor_all.parquet')")
con.execute("create table ancid as select cid, bool_or(has_item) has_item, bool_or(held) held from an group by cid")
for kind in sys.argv[1:]:
    t0 = time.time()
    g = pc_glob(kind)
    con.execute(f"""create or replace table t as select try_cast(payload.fields.cid as bigint) cid, payload.fields.value v, len(payload.extra_fields) nx, ordinal
        from read_parquet('{g}')""")
    q = lambda s: con.execute(s).fetchall()
    r = {"kind": kind, "glob": g}
    r["rows"], r["cid_null"], r["v_empty"], r["distinct_cid"], r["max_cid"], r["min_cid"] = q("select count(*), sum((cid is null)::int), sum((v is null or v='')::int), count(distinct cid), max(cid), min(cid) from t")[0]
    r["rows_cid_in_anchor"], r["rows_cid_with_item"], r["rows_cid_held"] = q("select count(*), sum(a.has_item::int), sum(a.held::int) from t join ancid a using (cid)")[0]
    r["distinct_cid_with_item"] = q("select count(distinct t.cid) from t join ancid a using (cid) where a.has_item")[0][0]
    r["rows_pairs_dup"] = q("select count(*) - count(distinct (cid, v)) from t")[0][0]
    r["bytes_v"] = q("select sum(strlen(v)) from t")[0][0]
    r["extra_fields_rows"] = q("select sum((nx>0)::int) from t")[0][0]
    r["per_cid_rows_quantiles"] = q("select quantile_cont(n,[0.5,0.9,0.99,0.999]), max(n) from (select cid, count(*) n from t group by cid)")[0]
    r["seconds"] = time.time() - t0
    json.dump(r, open(f"{OUT}/profile/a1_{kind}.json", "w"), indent=1, default=str)
    print(json.dumps(r, default=str), flush=True)
