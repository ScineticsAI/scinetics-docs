"""A7b: BioAssay rows (A7a) -> per-CID aggregate facet kind 'bioassay' (CID must have an item and not be a protected hold).
Per (cid, aid) one outcome: active > inconclusive > inactive > unspecified > other. Counts per CID; up to 24 active AIDs chosen by sha256(seed|item|bioassay|aid), shown ascending.
Statistics (rows, empty CID, CID without item, outcome values) go to side/a7b_stats.json."""
import os, sys, json, time, duckdb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
SEED = 20261111
con = duckdb.connect(); con.execute(f"set threads={int(float(os.environ.get('RESOURCE_CPU_CORES', 16)))}; set memory_limit='{os.environ.get('MEM','100GB')}'; set temp_directory='{OUT}/lookup/_tmp'")
t0 = time.time(); q = lambda s: con.execute(s).fetchall()
con.execute(f"create table r as select * from read_parquet('{OUT}/bioassay/rows/s*.parquet')")
con.execute(f"create table anc as select cid, bool_or(has_item) has_item, bool_or(held) held from read_parquet('{OUT}/lookup/anchor_all.parquet') group by cid")
ST = {}
ST["rows"], ST["cid_null"], ST["aid_null"] = q("select count(*), sum((cid is null)::int), sum((aid is null)::int) from r")[0]
ST["rows_by_kind"] = dict(q("select kind, count(*) from r group by 1"))
ST["outcome_values"] = q("select outcome, count(*) from r group by 1 order by 2 desc limit 12")
ST["rows_cid_zero_or_negative"] = q("select count(*) from r where cid<=0")[0][0]
ST["rows_with_cid_in_anchor"], ST["rows_with_cid_with_item"], ST["rows_cid_held"] = q("select sum((a.cid is not null)::int), sum(coalesce(a.has_item,false)::int), sum(coalesce(a.held,false)::int) from r left join anc a using (cid)")[0]
con.execute("""create table pr as select cid, aid, case lower(outcome) when 'active' then 4 when 'inconclusive' then 3 when 'inactive' then 2 when 'unspecified' then 1 else 0 end p, count(*) n_rows
   from r join anc a using (cid) where a.has_item and not a.held and aid is not null and cid>0 group by cid, aid, 3""")
con.execute("create table pm as select cid, aid, max(p) p, sum(n_rows) n_rows from pr group by cid, aid")
ST["cid_aid_pairs"], ST["cids"] = q("select count(*), count(distinct cid) from pm")[0]
ST["pairs_by_outcome"] = dict(q("select p, count(*) from pm group by 1 order by 1"))
sql = f"""select cid, 'bioassay' kind, 'pubchem-bioassay' facet_key, 1 evidence_level, 'w1-nonprotein' l1_dataset, '' l1_record_id, 'pubchem-bioassay' license_src,
  to_json({{tested: count(*), active: sum((p=4)::int), inconclusive: sum((p=3)::int), inactive: sum((p=2)::int), unspecified: sum((p=1)::int), other: sum((p=0)::int), result_rows: sum(n_rows),
     active_aids: (select list(aid order by aid) from (select aid from pm p2 where p2.cid=pm.cid and p2.p=4 order by sha256('{SEED}|B:pubchem_cid:' || cast(pm.cid as varchar) || '|bioassay|' || cast(aid as varchar)) limit 24))}}) payload, 1 n_total
  from pm group by cid order by cid"""
# the correlated subquery is costly on 100M CIDs: use window ranking instead
sql = f"""with rk as (select cid, aid, row_number() over (partition by cid order by sha256('{SEED}|B:pubchem_cid:' || cast(cid as varchar) || '|bioassay|' || cast(aid as varchar))) rn from pm where p=4),
  act as (select cid, list(aid order by aid) active_aids from rk where rn<=24 group by cid),
  agg as (select cid, count(*) tested, sum((p=4)::int) active, sum((p=3)::int) inconclusive, sum((p=2)::int) inactive, sum((p=1)::int) unspecified, sum((p=0)::int) other, sum(n_rows) result_rows from pm group by cid)
  select agg.cid, 'bioassay' kind, 'pubchem-bioassay' facet_key, 1 evidence_level, 'w1-nonprotein' l1_dataset, '' l1_record_id, 'pubchem-bioassay' license_src,
   to_json({{tested: agg.tested, active: agg.active, inconclusive: agg.inconclusive, inactive: agg.inactive, unspecified: agg.unspecified, other: agg.other, result_rows: agg.result_rows, active_aids: coalesce(act.active_aids, []::bigint[])}}) payload, 1 n_total
  from agg left join act using (cid) order by agg.cid"""
dst = OUT + "/side/bioassay.parquet"
con.execute(f"copy ({sql}) to '{dst}.tmp' (format parquet, compression zstd)"); os.replace(dst + ".tmp", dst)
ST["facets"], ST["rows_represented_in_counts"], ST["tested_quantiles"] = q(f"select count(*), sum((payload->>'$.result_rows')::bigint), 0 from read_parquet('{dst}')")[0]
ST["seconds"] = time.time() - t0
json.dump(ST, open(OUT + "/side/a7b_stats.json", "w"), indent=1, default=str); print(json.dumps(ST, indent=1, default=str))
