"""T9-23 step 1c: classify sampled id values and join to the live-link catalog and candidate2 (read-only, duckdb threads=1).
out: results/key_join.csv  (one row per pack/pattern/col)."""
import duckdb, sys
LIVE = '/nas/nas3/users/wzc/datasets/_catalog/l1-v3'
C2 = '/nas/nas3/users/wzc/datasets/_catalog-v3-candidate2-20261112'
con = duckdb.connect(); con.execute('set threads=1')
con.execute("""create table s as select pack,pattern,col,val,
 case when regexp_matches(val,'^[0-9a-f]{56,64}$') then 'key60'
      when regexp_matches(val,'^[0-9a-f]{56,64}:[^:]+:[0-9]+$') then 'key60:tag:ord'
      when regexp_matches(val,'^[0-9a-f]{16}$') then 'hex16'
      when regexp_matches(val,'^input-') then 'input-name'
      when val like '/%' then 'abs-path'
      else 'other' end cls from read_parquet('PQ')""".replace('PQ', sys.argv[1]))
con.execute("create table sk as select distinct val, split_part(val,':',1) k from s where cls in ('key60','key60:tag:ord')")
con.execute("create table sh as select distinct val from s where cls='hex16'")
con.execute("create table si as select distinct val, regexp_extract(val,'input-([0-9a-f]+)',1) h from s where cls='input-name'")
res = {}
for name, cat in (('live', LIVE), ('c2', C2)):
    con.execute(f"create table m_{name} as select key, count(distinct dataset) nds, count(distinct unit_id) nu from read_parquet('{cat}/members.parquet') where key in (select k from sk) group by key")
    con.execute(f"create table u_{name} as select unit_id, regexp_extract(v2_unit,'input-([0-9a-f]{{16}})',1) h16, regexp_extract(v2_unit,'input-([0-9a-f]+)',1) hfull from read_parquet('{cat}/units.parquet')")
    con.execute(f"create table kj_{name} as select sk.val, m.nds, m.nu from sk left join m_{name} m on m.key=sk.k")
    con.execute(f"create table hj_{name} as select sh.val, (select count(*) from u_{name} u where u.unit_id=sh.val) as by_uid, (select count(*) from u_{name} u where u.h16=sh.val) as by_prefix from sh")
    con.execute(f"create table ij_{name} as select si.val, (select count(*) from u_{name} u where u.hfull=si.h) as by_hash from si")
q = """select s.pack, s.pattern, s.col, count(distinct s.val) n_distinct, any_value(s.cls) as cls_first,
 string_agg(distinct s.cls, ',') classes,
 count(distinct case when s.cls like 'key60%' then s.val end) n_key,
 count(distinct case when s.cls like 'key60%' and kl.nu>0 then s.val end) key_in_live,
 count(distinct case when s.cls like 'key60%' and kl.nds>1 then s.val end) key_multi_dataset_live,
 count(distinct case when s.cls like 'key60%' and k2.nu>0 then s.val end) key_in_c2,
 count(distinct case when s.cls='hex16' then s.val end) n_hex16,
 count(distinct case when s.cls='hex16' and hl.by_uid>0 then s.val end) hex16_is_live_unit_id,
 count(distinct case when s.cls='hex16' and hl.by_uid=0 and hl.by_prefix>0 then s.val end) hex16_is_v2_input_prefix_only,
 count(distinct case when s.cls='hex16' and h2.by_uid>0 then s.val end) hex16_is_c2_unit_id,
 count(distinct case when s.cls='input-name' then s.val end) n_input,
 count(distinct case when s.cls='input-name' and il.by_hash>0 then s.val end) input_in_live_v2_unit,
 count(distinct case when s.cls='abs-path' then s.val end) n_abs
 from s left join kj_live kl on kl.val=s.val left join kj_c2 k2 on k2.val=s.val
 left join hj_live hl on hl.val=s.val left join hj_c2 h2 on h2.val=s.val left join ij_live il on il.val=s.val
 group by s.pack,s.pattern,s.col order by 1,2,3"""
con.execute(f"copy ({q}) to '{sys.argv[2]}' (header, delimiter ',')")
print(con.execute("select count(*) from read_csv('" + sys.argv[2] + "')").fetchall())
