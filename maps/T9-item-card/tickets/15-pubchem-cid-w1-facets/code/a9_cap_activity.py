"""A9: ChEMBL activity side rows -> remove exact (cid, uniprot, type, value) duplicates of the T9-05 BindingDB activity facets (state duplicate_of_base, counted),
preselect the 40 smallest (evidence, sha256(seed|item|kind|key)) per CID, keep n_total = candidates before preselection. Output side/chembl_activity_sel.parquet + stats."""
import os, sys, json, time, duckdb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
SEED = 20261111
con = duckdb.connect(); con.execute(f"set threads={int(float(os.environ.get('RESOURCE_CPU_CORES', 16)))}; set memory_limit='{os.environ.get('MEM','80GB')}'; set temp_directory='{OUT}/lookup/_tmp'")
q = lambda s: con.execute(s).fetchall(); t0 = time.time()
con.execute(f"create table c as select * from read_parquet('{OUT}/side/chembl_activity.parquet')")
con.execute(f"""create table b as select distinct cid::bigint cid, json_extract_string(payload,'$.uniprot') u, json_extract_string(payload,'$.type') t, try_cast(json_extract_string(payload,'$.value') as double) v from read_parquet('{P05}/side/activity.parquet')""")
ST = {"chembl_activity_rows": q("select count(*) from c")[0][0], "bindingdb_distinct_keys": q("select count(*) from b")[0][0]}
con.execute("""create table c2 as select c.*, (b.cid is not null) dup from c left join (select distinct cid, u, t, v from b) b
   on b.cid=c.cid and b.u=json_extract_string(c.payload,'$.uniprot') and b.t=json_extract_string(c.payload,'$.type') and b.v=try_cast(json_extract_string(c.payload,'$.value') as double)""")
ST["duplicate_of_bindingdb_rows"] = q("select sum(dup::int) from c2")[0][0]
dst = OUT + "/side/chembl_activity_sel.parquet"
con.execute(f"""copy (select cid, kind, facet_key, evidence_level, l1_dataset, l1_record_id, license_src, payload, n_total from (
   select *, count(*) over (partition by cid) n_total, row_number() over (partition by cid order by sha256('{SEED}|B:pubchem_cid:' || cast(cid as varchar) || '|chembl_activity|' || facet_key)) rn from c2 where not dup) where rn<=40 order by cid, rn)
   to '{dst}.tmp' (format parquet, compression zstd)"""); os.replace(dst + ".tmp", dst)
ST["selected_rows"], ST["cids"] = q(f"select count(*), count(distinct cid) from read_parquet('{dst}')")[0]
ST["cids_over_32"] = q(f"select count(distinct cid) from read_parquet('{dst}') where n_total>32")[0][0]
ST["seconds"] = time.time() - t0
json.dump(ST, open(OUT + "/side/a9_stats.json", "w"), indent=1, default=str); print(json.dumps(ST, indent=1, default=str))
