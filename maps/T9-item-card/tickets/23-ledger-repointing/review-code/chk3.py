import os, sys, json, glob, hashlib, random, collections
C1='/nas/nas3/users/wzc/datasets/_catalog-v3-candidate-20261112'
os.environ['L1_V3_CATALOG']=C1
sys.path.insert(0,'/nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3'); sys.path.insert(0,'/nas/nas8/users/wzc/code/scinetics-data')
import duckdb, pyarrow as pa, pyarrow.parquet as pq
pa.set_cpu_count(1); pa.set_io_thread_count(1)
import reader
assert reader.CATALOG==C1 and 'l1-v3' not in reader.CATALOG
R6='/nas/nas6/users/wzc/datasets/training-items-v1/'; R3='/nas/nas3/users/wzc/datasets/training-items-v1/'; NEW=R6+'t9-23-repoint-rev1/'
N=600; SEED=7919; LOC=('_unit','_unit_row'); BAD='1c7e2bc3'
U=reader.units_by_id(); PK=reader._packed_into()
def dig(r): return hashlib.sha256(json.dumps({k:v for k,v in r.items() if k not in LOC},sort_keys=True,default=str).encode()).hexdigest()
def d():
    c=duckdb.connect(); c.execute('set threads=1'); c.execute("set memory_limit='10GB'"); return c
def samp(g,where,cols,extra=''):
    fs=sorted(glob.glob(g)); return d().execute(f"select * from (select {cols} from read_parquet({fs!r}, union_by_name=true) where {where}) using sample reservoir({N} rows) repeatable ({SEED})").fetchall()
def unit_ok(lc,uid):
    if lc[0]!='v3': return False
    if lc[1]['unit_id']==uid: return True
    canon=PK.get(U[uid]['v3_unit'],(None,))[0]
    return canon is not None and lc[1]['v3_unit']==canon
key=sys.argv[1]; rng=random.Random(SEED); res=collections.Counter(); bad=[]
def check_rid(rid,ds,uid,tag):
    if rid.startswith(BAD) and rid.endswith(':v2:000000000000'): res['skipped_cred']+=1; return
    lc=reader.locate(rid,ds); res['unit_ok']+=int(unit_ok(lc,uid)); 
    if not unit_ok(lc,uid): bad.append((tag,rid,uid,lc[0]))
    new=reader.read_record(rid,ds,unit=U[uid]['v3_unit']) if lc[1].get('unit_id')==uid else reader.read_record(rid,ds)
    old=reader.read_record(rid,ds)
    res['digest_equal']+=int(dig(new)==dig(old)); res['n']+=1
def ord_rid(uid,pos): return reader._record_ids_at(U[uid]['v3_unit'],[pos])[pos]
def selfcons(pack_rel, ordinal=False):
    g=NEW+pack_rel
    if ordinal: rows=samp(g,"resolved_via='catalog' and catalog_n_units=1 and catalog_ordinal_hi>catalog_ordinal_lo","catalog_unit_id,catalog_dataset,catalog_ordinal_lo,catalog_ordinal_hi")
    else: rows=samp(g,"resolved_via='catalog' and catalog_n_units=1","catalog_unit_id,catalog_dataset,0,0")
    for uid,ds,lo,hi in rows:
        pos=rng.randrange(lo,hi) if ordinal else rng.randrange(int(U[uid]['records']))
        try: check_rid(ord_rid(uid,pos),ds,uid,'pos%d'%pos)
        except Exception as e: res['errors']+=1; bad.append((uid,pos,repr(e)[:120]))
if key=='A':
    fs=sorted(glob.glob(R6+'a-20261111-r1/items/*/*.parquet'))
    rows=d().execute(f"select l1_dataset,l1_record_id,l1_part,l1_row from read_parquet({fs!r}) where l1_record_id is not null using sample reservoir({N} rows) repeatable ({SEED})").fetchall()
    con=d(); cv=glob.glob(NEW+'a-20261111-r1/coverage-final-r5/*/*.parquet')
    con.execute(f"create table cv as select l1_dataset,l1_part,row_lo,row_hi,catalog_unit_id,resolved_via,unit_id from read_parquet({cv!r})")
    for ds,rid,part,row in rows:
        m=con.execute("select distinct catalog_unit_id,resolved_via from cv where l1_dataset=? and l1_part=? and row_lo<=? and row_hi>?",[ds,part,row,row]).fetchall()
        res['ledger_cover_rows']+=int(len(m)>=1); res['ledger_cover_multi']+=int(len(m)>1)
        if not m: bad.append(('A-nocover',rid)); continue
        cats=[x[0] for x in m if x[1]=='catalog']
        if not cats: res['fallback_row_skipped']+=1; continue
        try:
            lc=reader.locate(rid,ds); res['n_chk']+=1
            ok=any(unit_ok(lc,c) for c in cats); res['item_unit_in_candidate_ledger_units']+=int(ok)
            if len(m)==1: res['unique_match_n']+=1; res['unique_match_unit_equal']+=int(ok)
            if not ok: bad.append(('A-unitdiff',rid,cats[:3],lc[1].get('unit_id')))
            uid=[c for c in cats if unit_ok(lc,c)]
            if uid: check_rid(rid,ds,uid[0],'A')
        except Exception as e: res['errors']+=1; bad.append((rid,repr(e)[:120]))
elif key=='struct':
    fs=[f for f in sorted(glob.glob(R6+'struct-pack-s20261111/items/B/struct-pack-v1/*.parquet')) if 'l1_record_id' in pq.ParquetFile(f).schema_arrow.names]
    rows=d().execute(f"select l1_unit_id,l1_unit_row,l1_record_id from read_parquet({fs!r}, union_by_name=true) where l1_record_id is not null using sample reservoir({N} rows) repeatable ({SEED})").fetchall()
    con=d(); con.execute(f"create table l as select unit_id,unit_row,catalog_unit_id,catalog_ordinal_lo from read_parquet('{NEW}struct-pack-s20261111/coverage-final-r2/ledger_rows.parquet') where resolved_via='catalog'")
    for u,r,rid in rows:
        m=con.execute("select catalog_unit_id,catalog_ordinal_lo from l where unit_id=? and unit_row=?",[u,r]).fetchall()
        if not m: res['not_in_ledger_rows']+=1; continue
        res['rid_at_ordinal_equals_item_rid']+=int(ord_rid(m[0][0],m[0][1])==rid)
        try: check_rid(rid,None,m[0][0],'struct')
        except Exception as e: res['errors']+=1; bad.append((rid,repr(e)[:120]))
elif key=='t922':
    rows=samp(NEW+'t9-22-defn-text-20261112/pc/ledger/pcdesc.parquet',"resolved_via='catalog'","record_id,catalog_unit_id,catalog_dataset,catalog_ordinal_lo")
    for rid,uid,ds,o in rows:
        rr=ord_rid(uid,o); res['key_at_ordinal_equals_old_key']+=int(rr.split(':')[0]==rid.split(':')[0])
        check_rid(rid,ds,uid,'t922')
elif key=='ppi':
    for f in sorted(glob.glob(NEW+'t9-16-facets-20261112/ledger/ppi_interface/*.parquet')):
        rows=d().execute(f"select record_id,catalog_unit_id,catalog_dataset,catalog_part,catalog_part_row from read_parquet('{f}') where resolved_via='catalog' using sample reservoir({N//2+1} rows) repeatable ({SEED})").fetchall()
        for rid,uid,ds,part,prow in rows:
            p,r=rid.split('#'); res['path_split_equal']+=int(p==U[uid]['v3_unit']+'/records/'+part and int(r)==prow)
            pf=pq.ParquetFile(p); 
            if 'record_id' not in pf.schema_arrow.names: res['no_rid_col']+=1; continue
            rr=pf.read(columns=['record_id']).column(0)[int(r)].as_py()
            try: check_rid(rr,ds,uid,'ppi')
            except Exception as e: res['errors']+=1; bad.append((rr,repr(e)[:120]))
else:
    spec={'prot':('prot-pack-s20261111/coverage-final/ledger.parquet',R3,False),'pmc':('t9-09-pmc-oa-20261111/coverage/*.parquet',R6,False),
     't905':('t9-05-cpd-20261111/coverage/coverage-final.parquet',R3,True),'t914hold':('t9-14-stitch-facets-20261112/hold/held_all_splits.parquet',R6,True),
     't914held':('t9-14-stitch-facets-20261112/held_outcome/v4/*.parquet',R6,True),'t910parts':('t9-10-prot-facets-20261111/parts.parquet',R6,False),
     't910src':('t9-10-prot-facets-20261111/src_units.parquet',R6,False),'astats':('a-20261111-r1/stats_l1_output.parquet',R6,False)}[key]
    selfcons(spec[0],spec[2])
out=dict(check=key,catalog=C1,seed=SEED,n_target=N,**dict(res),first_problems=bad[:5])
json.dump(out,open(os.path.dirname(os.path.abspath(__file__))+f'/chk3.{key}.json','w'),indent=1,default=str); print(json.dumps(out,default=str))
