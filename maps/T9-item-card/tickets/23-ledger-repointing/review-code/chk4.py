import os,sys,glob,random,collections,json
C1='/nas/nas3/users/wzc/datasets/_catalog-v3-candidate-20261112'; os.environ['L1_V3_CATALOG']=C1
sys.path.insert(0,'/nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3'); sys.path.insert(0,'/nas/nas8/users/wzc/code/scinetics-data')
import duckdb, reader, pyarrow.parquet as pq
assert reader.CATALOG==C1
U=reader.units_by_id(); R6='/nas/nas6/users/wzc/datasets/training-items-v1/'; R3='/nas/nas3/users/wzc/datasets/training-items-v1/'; N=Rev=R6+'t9-23-repoint-rev1/'
c=duckdb.connect(); c.execute('set threads=1'); out={}
# t9-22
P=Rev+'t9-22-defn-text-20261112/pc/ledger/pcdesc.parquet'; O=R6+'t9-22-defn-text-20261112/pc/ledger/pcdesc.parquet'
import pyarrow as pa
to=pq.read_table(O); tn=pq.read_table(P)
out['t922_rows']=(to.num_rows,tn.num_rows); out['t922_oldcols_equal']=tn.select(to.column_names).equals(to)
out['t922_ordinal_stats']=c.execute(f"select min(catalog_ordinal_lo),max(catalog_ordinal_lo),count(distinct catalog_ordinal_lo),sum((catalog_ordinal_hi=catalog_ordinal_lo+1)::int),count(distinct catalog_unit_id),sum((resolved_via='catalog')::int) from '{P}'").fetchone()
rows=c.execute(f"select * from (select record_id,catalog_unit_id,catalog_ordinal_lo from '{P}') using sample reservoir(700 rows) repeatable (4242)").fetchall()
r=collections.Counter()
for rid,uid,lo in rows:
    v3=U[uid]['v3_unit']; got=reader._record_ids_at(v3,[lo])[lo]; r['n']+=1; r['rid_equal']+=int(got==rid)
out['t922_ord']=dict(r)
# t905 / t914hold: independent via anchor? use items schema discovery
for k,g in (('t905',R3+'t9-05-cpd-20261111/items/*/*/*.parquet'),('t905b',R3+'t9-05-cpd-20261111/items/*/*.parquet'),('t914',R6+'t9-14-stitch-facets-20261112/items/*/*/*.parquet')):
    fs=glob.glob(g); 
    if fs: out['schema_'+k]=[x.name for x in pq.ParquetFile(fs[0]).schema_arrow][:40]; out['nfiles_'+k]=len(fs)
for k,g in (('t905_cov',Rev+'t9-05-cpd-20261111/coverage/coverage-final.parquet'),('hold',Rev+'t9-14-stitch-facets-20261112/hold/held_all_splits.parquet')):
    out['cols_'+k]=[x.name for x in pq.ParquetFile(g).schema_arrow]
print(json.dumps(out,default=str,indent=1))
json.dump(out,open('chk4.json','w'),default=str,indent=1)
