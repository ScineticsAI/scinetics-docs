"""A0: anchor table over the T9-05 compound pack. One row per L1 2D-SDF record.
cols: cid(bigint), inchikey, unit_id, unit_row, has_item(bool; coverage-final disposition 'item' covering the row), held(bool; protected full-key hold, train+dev/test)
Also ik_cid: per full InChIKey the number of distinct item CIDs and the smallest one. Written tmp->rename; skipped when present."""
import os, sys, time, duckdb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
THREADS = int(float(os.environ.get("RESOURCE_CPU_CORES", 16)))
os.makedirs(OUT + "/lookup", exist_ok=True)
dst = OUT + "/lookup/anchor_all.parquet"; dst2 = OUT + "/lookup/ik_cid.parquet"
con = duckdb.connect(); con.execute(f"set threads={THREADS}; set memory_limit='{os.environ.get('MEM','60GB')}'; set temp_directory='{OUT}/lookup/_tmp'")
t0 = time.time()
if not os.path.exists(dst):
    con.execute(f"""create view ai as select cast(cid as bigint) cid, inchikey, unit_id, unit_row from read_parquet('{P05}/anchor_index/u*.parquet')""")
    con.execute(f"""create view cov as select unit_id, row_lo, row_hi from read_parquet('{P05}/coverage/coverage-final.parquet') where disposition='item'""")
    con.execute(f"""create view hold as select unit_id, unit_row, 1 as h from read_parquet('{P05}/patch/isolation_hold/held_cids.parquet')
                    union all select unit_id, unit_row, 1 from read_parquet('{P05}/patch/isolation_hold/held_dev_test.parquet')""")
    con.execute(f"""copy (select a.cid, a.inchikey, a.unit_id, a.unit_row,
         exists(select 1 from cov c where c.unit_id=a.unit_id and a.unit_row>=c.row_lo and a.unit_row<c.row_hi) as has_item,
         exists(select 1 from hold h where h.unit_id=a.unit_id and h.unit_row=a.unit_row) as held
         from ai a order by a.cid, a.unit_id, a.unit_row) to '{dst}.tmp' (format parquet, compression zstd)""")
    os.replace(dst + ".tmp", dst)
print("anchor_all", time.time() - t0, flush=True)
if not os.path.exists(dst2):
    con.execute(f"""copy (select inchikey, count(distinct cid) n_cid, min(cid) cid_min from read_parquet('{dst}') where has_item and inchikey is not null group by inchikey order by inchikey)
        to '{dst2}.tmp' (format parquet, compression zstd)""")
    os.replace(dst2 + ".tmp", dst2)
r = con.execute(f"select count(*), sum(has_item::int), sum(held::int), count(distinct cid) from read_parquet('{dst}')").fetchall()
r2 = con.execute(f"select count(*), sum((n_cid=1)::int) from read_parquet('{dst2}')").fetchall()
import json
json.dump({"anchor_rows": r[0][0], "has_item": int(r[0][1]), "held": int(r[0][2]), "distinct_cids": r[0][3], "inchikeys": r2[0][0], "inchikeys_unique_cid": int(r2[0][1]), "seconds": time.time() - t0},
          open(OUT + "/lookup/a0_stats.json", "w"), indent=1)
print(open(OUT + "/lookup/a0_stats.json").read())
