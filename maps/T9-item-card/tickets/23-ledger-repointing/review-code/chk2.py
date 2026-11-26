import duckdb, glob, os, json, random, collections
R6='/nas/nas6/users/wzc/datasets/training-items-v1/'; NEW=R6+'t9-23-repoint-rev1/'
C1='/nas/nas3/users/wzc/datasets/_catalog-v3-candidate-20261112'; C2='/nas/nas3/users/wzc/datasets/_catalog-v3-candidate2-20261112'
V2='/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/'
out={}
for nm,C in (('c1',C1),('c2',C2)):
    con=duckdb.connect(); con.execute('set threads=1'); con.execute("set memory_limit='12GB'")
    con.execute(f"create table u as select unit_id,dataset,v2_unit,v3_unit,records from read_parquet('{C}/units.parquet')")
    con.execute(f"create table mh as select distinct dataset,h,unit_id from (select dataset,regexp_extract(v2_output,'input-([0-9a-f]+)',1) h,unit_id from read_parquet('{C}/members.parquet') union all select dataset,regexp_extract(v2_unit,'input-([0-9a-f]+)',1),unit_id from u) where h<>''")
    con.execute(f"create table led as select l1_dataset ds, unit_id id, row_hi-row_lo n from read_parquet('{R6}a-20261111-r1/coverage-final-r5/*/*.parquet')")
    con.execute("create table ids as select ds,id,sum(n) n from led group by 1,2")
    con.execute("create table mp as select ids.ds,ids.id,ids.n,count(distinct mh.unit_id) k,min(mh.unit_id) cu from ids left join mh on mh.dataset=ids.ds and starts_with(mh.h,ids.id) group by 1,2,3")
    r={}
    r['ids']=con.execute("select count(*) from ids").fetchone()[0]
    r['ids_k0'],r['ids_k1'],r['ids_k>1']=con.execute("select sum((k=0)::int),sum((k=1)::int),sum((k>1)::int) from mp").fetchone()
    r['ids_in_catalog_dist_units']=con.execute("select count(distinct cu) from mp where k=1").fetchone()[0]
    r['rows_ledger_matched']=con.execute("select count(*) from read_parquet('%sa-20261111-r1/coverage-final-r5/*/*.parquet') l join (select ds,id from mp where k=1) m on m.ds=l.l1_dataset and m.id=l.unit_id"%R6).fetchone()[0]
    e=con.execute("select count(*),sum((s.n=u.records)::int),sum((s.n<u.records)::int),sum((s.n>u.records)::int) from (select cu,sum(n) n from mp where k=1 group by 1) s join u on u.unit_id=s.cu").fetchone()
    r['extent_units'],r['extent_eq'],r['extent_less'],r['extent_more']=e
    r['ids_per_unit_hist']=con.execute("select c,count(*) from (select cu,count(*) c from mp where k=1 group by 1) group by 1 order by 1").fetchall()
    r['units_not_covered_by_A_in_catalog_for_A_datasets']=None
    out[nm]=r; print(nm,json.dumps(r),flush=True)
    if nm=='c1':
        # compare my mapping to written columns
        con.execute(f"create table w as select distinct l1_dataset ds,unit_id id,catalog_unit_id cu,resolved_via v,catalog_n_units k from read_parquet('{NEW}a-20261111-r1/coverage-final-r5/*/*.parquet')")
        out['map_vs_written']=con.execute("select count(*),sum((w.v='catalog')::int),sum((m.k=1 and w.cu=m.cu and w.v='catalog')::int),sum((m.k=0 and w.v<>'catalog')::int) from w join mp m on m.ds=w.ds and m.id=w.id").fetchone()
        print('map_vs_written (ids, written catalog, agree catalog, agree fallback)',out['map_vs_written'])
        # unmatched classification vs v2 catalog + disk
        con.execute(f"create table v2c as select dataset,output from read_parquet('{V2}*.parquet', union_by_name=true, filename=true) where filename not like '%source-aliases%'")
        con.execute("create table vh as select distinct dataset,regexp_extract(output,'input-([0-9a-f]+)',1) h, output from v2c")
        con.execute("create table um as select m.ds,m.id,m.n,(select count(*) from vh where vh.dataset=m.ds and starts_with(vh.h,m.id)) inv2, (select count(*)>0 from u where u.dataset=m.ds) dslive from mp m where k=0")
        out['unmatched_ids']=con.execute("select count(*),sum((inv2>0)::int),sum((inv2=0 and dslive)::int),sum((not dslive)::int), sum(n) from um").fetchone()
        out['unmatched_by_ds']=con.execute("select ds,dslive,inv2>0,count(*),sum(n) from um group by all order by 4 desc").fetchall()
        print('unmatched (ids,inv2,neither,nolive,ledger_rows)',out['unmatched_ids'],out['unmatched_by_ds'],flush=True)
        # disk existence sample
        rng=random.Random(20261112)
        rows=con.execute("select um.ds,um.id,vh.output from um join vh on vh.dataset=um.ds and starts_with(vh.h,um.id) where um.inv2>0").fetchall()
        s=rng.sample(rows,min(200,len(rows))); out['inv2_unmatched_dir_exists_of_200']=[sum(os.path.exists(x[2]) for x in s),len(s),len(rows)]
        print('v2-named unmatched dirs exist (of sample)',out['inv2_unmatched_dir_exists_of_200'])
        # neither: any dir with that hash on disk? cannot know; check pubmed v2 root listing sample skipped
# stats sidecar
con=duckdb.connect(); con.execute('set threads=1')
st=f"{NEW}a-20261111-r1/stats_l1_output.parquet"
out['stats']=con.execute(f"select count(*),count(distinct l1_output),sum((resolved_via='catalog')::int),sum((v2_path_exists=false)::int),sum((resolved_via='catalog' and v2_path_exists=false)::int) from read_parquet('{st}')").fetchone()
print('stats rows,distinct paths,catalog,absent,catalog&absent',out['stats'])
print(con.execute(f"select resolved_via,v2_path_exists,left(resolved_reason,60),count(*) from read_parquet('{st}') group by all").fetchall())
rows=con.execute(f"select distinct l1_output from read_parquet('{st}') where v2_path_exists=false").fetchall()
rng=random.Random(20261112); s=rng.sample(rows,min(200,len(rows))); out['stats_absent_recheck']=[sum(os.path.exists(r[0]) for r in s),len(s),len(rows)]
print('absent paths now exist? (exist,n,total_distinct_absent)',out['stats_absent_recheck'])
# independent path mapping
con.execute(f"create table pth as select distinct v2_output p,unit_id from read_parquet('{C1}/members.parquet') union select v2_unit,unit_id from read_parquet('{C1}/units.parquet') union select v3_unit,unit_id from read_parquet('{C1}/units.parquet')")
out['stats_indep']=con.execute(f"select sum((p.unit_id is not null)::int), sum(((p.unit_id is not null)=(s.resolved_via='catalog'))::int), sum((p.unit_id=s.catalog_unit_id)::int), count(*) from read_parquet('{st}') s left join pth p on p.p=s.l1_output")
out['stats_indep']=out['stats_indep'].fetchone(); print('stats indep (resolved, agree via, agree unit, n)',out['stats_indep'])
json.dump(out,open(os.path.dirname(os.path.abspath(__file__))+'/chk2.json','w'),indent=1,default=str)
