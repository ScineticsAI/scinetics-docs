"""T9-23 step 1c': for sampled id values: key found in live v3 members / only in the v2 catalog (reader fallback) / neither;
for v2-catalog-only keys: is the v2 output dir registered in live members.v2_output, does it exist on disk (<=200 sampled per tag).
read-only, duckdb threads=1.  usage: inv_join2.py key_samples.parquet out.csv"""
import duckdb, sys, os, random, collections
LIVE = '/nas/nas3/users/wzc/datasets/_catalog/l1-v3'
C2 = '/nas/nas3/users/wzc/datasets/_catalog-v3-candidate2-20261112'
V2 = '/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/'
con = duckdb.connect(); con.execute('set threads=1')
con.execute("create table k as select distinct pack,pattern,col,val,split_part(val,':',1) as key from read_parquet('%s') where regexp_matches(val,'^[0-9a-f]{56,64}(:[^:]+:[0-9]+)?$')" % sys.argv[1])
con.execute("create table ks as select distinct key from k")
for n, cat in (('live', LIVE), ('c2', C2)):
    con.execute(f"create table m_{n} as select key, count(distinct dataset) nds from read_parquet('{cat}/members.parquet') where key in (select key from ks) group by key")
    con.execute(f"create table vo_{n} as select distinct v2_output from read_parquet('{cat}/members.parquet')")
con.execute(f"create table v2c as select key, dataset, output from read_parquet('{V2}*.parquet', union_by_name=true, filename=true) where filename not like '%source-aliases%' and key in (select key from ks)")
con.execute("create table v2s as select key, count(distinct dataset) nds, count(distinct output) nout, min(output) out1 from v2c group by key")
con.execute("""create table j as select k.pack,k.pattern,k.col,k.val,k.key, ml.key is not null in_live, m2.key is not null in_c2, coalesce(ml.nds,0) nds_live,
  vs.key is not null in_v2cat, coalesce(vs.nds,0) nds_v2, coalesce(vs.nout,0) nout_v2, vs.out1,
  (vs.out1 in (select v2_output from vo_live)) out_in_live, (vs.out1 in (select v2_output from vo_c2)) out_in_c2
  from k left join m_live ml on ml.key=k.key left join m_c2 m2 on m2.key=k.key left join v2s vs on vs.key=k.key""")
rows = con.execute("select pack,pattern,col,val,in_live,in_c2,nds_live,in_v2cat,nds_v2,nout_v2,out1,out_in_live,out_in_c2 from j").fetchall()
agg = collections.OrderedDict()
for r in rows:
    a = agg.setdefault(r[:3], dict(n=0, live=0, c2=0, multi=0, v2only=0, neither=0, v2multi=0, v2out_live=0, v2out_c2=0, outs=set()))
    a['n'] += 1; a['live'] += bool(r[4]); a['c2'] += bool(r[5]); a['multi'] += r[6] > 1
    if not r[4]:
        if r[7]:
            a['v2only'] += 1; a['v2multi'] += (r[8] > 1 or r[9] > 1); a['v2out_live'] += bool(r[11]); a['v2out_c2'] += bool(r[12])
            if r[10]: a['outs'].add(r[10])
        else: a['neither'] += 1
import csv
w = csv.writer(open(sys.argv[2], 'w'))
w.writerow('pack pattern col n_keys_distinct in_live_v3_members in_candidate2_members multi_dataset_in_live not_in_live_but_in_v2_catalog v2cat_multi_dataset_or_output of_those_v2_output_registered_in_live of_those_v2_output_registered_in_c2 in_neither v2_outputs_sampled v2_outputs_exist'.split())
random.seed(0)
for (p, pat, c), a in agg.items():
    outs = sorted(a['outs']); random.shuffle(outs); outs = outs[:200]
    w.writerow([p, pat, c, a['n'], a['live'], a['c2'], a['multi'], a['v2only'], a['v2multi'], a['v2out_live'], a['v2out_c2'], a['neither'], len(outs), sum(os.path.exists(o) for o in outs)])
