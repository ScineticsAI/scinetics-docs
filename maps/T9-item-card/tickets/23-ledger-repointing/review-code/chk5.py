import os,sys,glob,collections,json
C1='/nas/nas3/users/wzc/datasets/_catalog-v3-candidate-20261112'; os.environ['L1_V3_CATALOG']=C1
sys.path.insert(0,'/nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3'); sys.path.insert(0,'/nas/nas8/users/wzc/code/scinetics-data')
import duckdb, reader
assert reader.CATALOG==C1
U=reader.units_by_id(); R6='/nas/nas6/users/wzc/datasets/training-items-v1/'; R3='/nas/nas3/users/wzc/datasets/training-items-v1/'; Rev=R6+'t9-23-repoint-rev1/'
c=duckdb.connect(); c.execute('set threads=1'); out={}
def rec_at(uid,lo):
    v3=U[uid]['v3_unit']; rid=reader._record_ids_at(v3,[lo])[lo]; return rid,reader.read_record(rid,U[uid]['dataset'],unit=v3)
rows=c.execute(f"select * from (select cid,catalog_unit_id,catalog_ordinal_lo,unit_row from '{Rev}t9-14-stitch-facets-20261112/hold/held_all_splits.parquet' where resolved_via='catalog') using sample reservoir(700 rows) repeatable (4242)").fetchall()
r=collections.Counter(); ex=[]
for cid,uid,lo,ur in rows:
    rid,rec=rec_at(uid,lo); r['n']+=1; r['ord_eq_unit_row']+=int(lo==ur)
    r['cid_match']+=int(str(rec.get('source_record_id'))==str(cid))
    if len(ex)<2 and str(rec.get('source_record_id'))!=str(cid): ex.append((cid,rid,list(rec)[:8],str(rec.get('source_record_id'))))
out['hold']=dict(r); out['hold_ex']=ex
fs=glob.glob(R3+'t9-05-cpd-20261111/items/*/*.parquet')
rows=c.execute(f"select * from (select anchor_ns,anchor_value,l1_unit_id,l1_unit_row from read_parquet({fs!r}) where l1_unit_id is not null) using sample reservoir(700 rows) repeatable (4242)").fetchall()
cov=c.execute(f"select unit_id,row_lo,row_hi,catalog_unit_id,catalog_ordinal_lo from '{Rev}t9-05-cpd-20261111/coverage/coverage-final.parquet' where resolved_via='catalog'").fetchall()
import bisect
by=collections.defaultdict(list)
for u,lo,hi,cu,ol in cov: by[u].append((lo,hi,cu,ol))
r=collections.Counter(); ex=[]
for ns,av,u,row in rows:
    h=[x for x in by.get(u,[]) if x[0]<=row<x[1]]
    r['n']+=1
    if len(h)!=1: r['cov_not_unique']+=1; continue
    lo,hi,cu,ol=h[0]; rid,rec=rec_at(cu,ol+(row-lo)); 
    r['ns_'+str(ns)]+=1; r['anchor_eq_srcid']+=int(str(rec.get('source_record_id'))==str(av))
    if len(ex)<2 and str(rec.get('source_record_id'))!=str(av): ex.append((ns,av,str(rec.get('source_record_id'))))
out['t905']=dict(r); out['t905_ex']=ex
print(json.dumps(out,default=str)); json.dump(out,open('chk5.json','w'),default=str)
