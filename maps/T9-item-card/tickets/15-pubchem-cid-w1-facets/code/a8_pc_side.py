"""A8: pubchem-cid Title / Synonym-filtered / Date tables -> side tables keyed by CID (explicit CID; CID must have an item and not be a protected hold).
side/pc_title, side/pc_date: one row per CID. side/pc_synonym: distinct (cid, text) rows, text <> title, 1..200 chars, preselected to the 40 smallest (evidence, sha256(seed|item|kind|key)) per CID with n_total = candidates before preselection.
Counts of every dropped reason go to side/a8_stats.json."""
import os, sys, json, time, duckdb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
SEED = 20261111
con = duckdb.connect(); con.execute(f"set threads={int(float(os.environ.get('RESOURCE_CPU_CORES', 16)))}; set memory_limit='{os.environ.get('MEM','100GB')}'; set temp_directory='{OUT}/lookup/_tmp'")
os.makedirs(OUT + "/side", exist_ok=True)
t0 = time.time(); q = lambda s: con.execute(s).fetchall()
def w(sql, dst):
    con.execute(f"copy ({sql}) to '{dst}.tmp' (format parquet, compression zstd)"); os.replace(dst + ".tmp", dst)
ST = {}
con.execute(f"create table anc as select cid, bool_or(has_item) has_item, bool_or(held) held from read_parquet('{OUT}/lookup/anchor_all.parquet') group by cid")
def tab(kind): return f"select try_cast(payload.fields.cid as bigint) cid, payload.fields.value v, record_id rid from read_parquet('{pc_glob(kind)}')"
for kind, fk in (("title", "title"), ("date", "date")):
    con.execute(f"create or replace table t as {tab(kind)}")
    ST[kind + "_rows"], ST[kind + "_empty"], ST[kind + "_no_anchor"], ST[kind + "_no_item"], ST[kind + "_held"] = q("""select count(*), sum((t.v is null or t.v='')::int), sum((a.cid is null)::int), sum((a.cid is not null and not a.has_item)::int), sum(coalesce(a.held,false)::int)
        from t left join anc a using (cid)""")[0]
    w(f"""select t.cid, 'pc_{kind}' kind, '{fk}' facet_key, {2 if kind=='title' else 3} evidence_level, 'pubchem-cid' l1_dataset, t.rid l1_record_id, 'pubchem-cid' license_src,
        to_json({{'{kind}': t.v}}) payload, 1 n_total from t join anc a using (cid) where a.has_item and not a.held and t.v is not null and t.v<>'' order by t.cid""", f"{OUT}/side/pc_{kind}.parquet")
    ST[kind + "_facets"] = q(f"select count(*) from read_parquet('{OUT}/side/pc_{kind}.parquet')")[0][0]
    print(kind, ST, flush=True)
con.execute(f"create or replace table ti as {tab('title')}")
con.execute(f"create or replace table sy as {tab('synonym')}")
ST["synonym_rows"] = q("select count(*) from sy")[0][0]
ST["synonym_empty_or_too_long"] = q("select sum((v is null or v='' or length(v)>200)::int) from sy")[0][0]
ST["synonym_no_item_or_held"] = q("select sum((a.cid is null or not a.has_item or a.held)::int) from sy left join anc a using (cid)")[0][0]
con.execute("""create table sy2 as select sy.cid, sy.v, min(sy.rid) rid, count(*) n_dup_rows from sy join anc a using (cid) left join ti on ti.cid=sy.cid
   where a.has_item and not a.held and sy.v is not null and sy.v<>'' and length(sy.v)<=200 and sy.v is distinct from ti.v group by sy.cid, sy.v""")
ST["synonym_distinct_after_filters"], ST["synonym_cids"] = q("select count(*), count(distinct cid) from sy2")[0]
ST["synonym_equal_title_rows"] = q("select count(*) from sy join ti on ti.cid=sy.cid and ti.v=sy.v")[0][0]
ST["synonym_repeated_rows_merged"] = q("select sum(n_dup_rows-1) from sy2")[0][0]
w(f"""select cid, 'pc_synonym' kind, v facet_key, 3 evidence_level, 'pubchem-cid' l1_dataset, rid l1_record_id, 'pubchem-cid' license_src, to_json({{'synonym': v}}) payload, n_total from (
   select *, count(*) over (partition by cid) n_total, row_number() over (partition by cid order by sha256('{SEED}|B:pubchem_cid:' || cast(cid as varchar) || '|pc_synonym|' || v)) rn from sy2) where rn<=40 order by cid, rn""", f"{OUT}/side/pc_synonym.parquet")
ST["synonym_preselected_rows"], ST["synonym_preselected_cids"] = q(f"select count(*), count(distinct cid) from read_parquet('{OUT}/side/pc_synonym.parquet')")[0]
ST["synonym_n_total_quantiles"] = q(f"select quantile_cont(n,[0.5,0.9,0.99]), max(n) from (select cid, max(n_total) n from read_parquet('{OUT}/side/pc_synonym.parquet') group by cid)")[0]
ST["seconds"] = time.time() - t0
json.dump(ST, open(OUT + "/side/a8_stats.json", "w"), indent=1, default=str); print(json.dumps(ST, indent=1, default=str))
