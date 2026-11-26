import duckdb, glob, os, sys, json, random, collections, hashlib
import pyarrow.parquet as pq, pyarrow as pa
pa.set_cpu_count(1)
R6='/nas/nas6/users/wzc/datasets/training-items-v1/'; R3='/nas/nas3/users/wzc/datasets/training-items-v1/'
NEW=R6+'t9-23-repoint-rev1/'
T=[('A',R6+'a-20261111-r1','coverage-final-r5/*/*.parquet'),('prot',R3+'prot-pack-s20261111','coverage-final/ledger.parquet'),
('t905',R3+'t9-05-cpd-20261111','coverage/coverage-final.parquet'),('struct1',R6+'struct-pack-s20261111','coverage-final-r2/ledger.parquet'),
('struct2',R6+'struct-pack-s20261111','coverage-final-r2/ledger_rows.parquet'),('pmc',R6+'t9-09-pmc-oa-20261111','coverage/*.parquet'),
('t922',R6+'t9-22-defn-text-20261112','pc/ledger/pcdesc.parquet'),('t914hold',R6+'t9-14-stitch-facets-20261112','hold/held_all_splits.parquet'),
('t914held',R6+'t9-14-stitch-facets-20261112','held_outcome/v4/*.parquet'),('t910parts',R6+'t9-10-prot-facets-20261111','parts.parquet'),
('t910src',R6+'t9-10-prot-facets-20261111','src_units.parquet'),('ppi',R6+'t9-16-facets-20261112','ledger/ppi_interface/*.parquet')]
only=sys.argv[1:]
rng=random.Random(20261112); out={}
for k,base,rel in T:
    if only and k not in only: continue
    pk=os.path.basename(base)
    fo=sorted(glob.glob(base+'/'+rel)); fn=sorted(glob.glob(NEW+pk+'/'+rel))
    ro=[os.path.relpath(f,base) for f in fo]; rn=[os.path.relpath(f,NEW+pk) for f in fn]
    r=dict(files_old=len(fo),files_new=len(fn),same_filenames=ro==rn)
    ho=[pq.ParquetFile(f).metadata.num_rows for f in fo]; hn=[pq.ParquetFile(f).metadata.num_rows for f in fn]
    r['rows_old']=sum(ho); r['rows_new']=sum(hn); r['per_file_rows_equal']=ho==hn
    # old-column equality: all rows if <3M else sampled files
    big=sum(ho)>=3_000_000
    idx=list(range(len(fo)))
    if big or len(fo)>400: idx=sorted(rng.sample(idx,min(len(idx),400 if k!='A' else 600)))
    if k=='ppi': idx=[0,1]
    eq=0;n=0;rows=0
    for i in idx:
        to=pq.read_table(fo[i]); tn=pq.read_table(fn[i])
        if big and k in('A','ppi') and to.num_rows>1_000_000:
            # sample row slice: first/last/mid 200k + whole hash of old cols
            sl=[(0,200000),(to.num_rows//2,200000),(to.num_rows-200000,200000)]
            ok=all(tn.select(to.column_names).slice(a,b).equals(to.slice(a,b)) for a,b in sl)
            rows+=600000
        else:
            ok=tn.select(to.column_names).equals(to); rows+=to.num_rows
        eq+=int(ok); n+=1
        cn=tn.column_names; assert cn[:len(to.column_names)]==to.column_names, ('order',fo[i])
    r['oldcols_checked_files']=n; r['oldcols_equal_files']=eq; r['oldcols_rows_checked']=rows; r['oldcols_scope']='all' if n==len(fo) and not (big and k in('A','ppi')) else 'sample'
    con=duckdb.connect(); con.execute('set threads=1')
    # dup keys: distinct old-column rows old vs new (all files)
    if rel.endswith('*.parquet') or len(fo)>1:
        gl=lambda g: "read_parquet(%r, union_by_name=true)"%g
    cols=pq.ParquetFile(fo[0]).schema_arrow.names
    cl=', '.join('"%s"'%c for c in cols)
    do=con.execute(f"select count(*) , count(distinct ({cl})) from read_parquet({fo!r}, union_by_name=true)" if len(cols)>1 else "select 1,1").fetchone()
    dn=con.execute(f"select count(*), count(distinct ({cl})), count(distinct catalog_unit_id) from read_parquet({fn!r}, union_by_name=true)").fetchone()
    r['distinct_oldcolrows_old']=do[1]; r['distinct_oldcolrows_new']=dn[1]; r['count_old']=do[0]; r['count_new']=dn[0]
    q=con.execute(f"select resolved_via, count(*), sum((catalog_n_units>1)::int), sum((resolved_via='catalog' and resolved_reason is not null)::int), sum((resolved_via<>'catalog' and (resolved_reason is null or catalog_unit_id is not null))::int) from read_parquet({fn!r}, union_by_name=true) group by 1").fetchall()
    r['via']={a:dict(n=b,multi=c,reason_on_catalog=d,bad_fallback=e) for a,b,c,d,e in q}
    tot=sum(v['n'] for v in r['via'].values()); r['pct_catalog']=round(100*r['via'].get('catalog',{}).get('n',0)/tot,4)
    out[k]=r; print(k,json.dumps(r),flush=True)
json.dump(out,open(os.path.dirname(os.path.abspath(__file__))+'/chk1.'+('_'.join(only) or 'all')+'.json','w'),indent=1)
