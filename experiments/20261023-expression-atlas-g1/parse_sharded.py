#!/usr/bin/env python3
"""Resumable, manifest-bound worker for Expression Atlas G1 file shards."""
import concurrent.futures, gzip, hashlib, json, os, sqlite3, sys, time
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import parse_expression_atlas_g1_parallel_lib_v1 as lib

RUN=Path(os.environ['RESOURCE_RUN_DIR'])
ROOT_OUT=Path(os.environ['ATLAS_PARALLEL_ROOT'])
SHARD=int(os.environ['RESOURCE_SHARD_INDEX'])
SHARDS=int(os.environ['RESOURCE_SHARD_COUNT'])
MANIFEST=Path(os.environ['ATLAS_SHARD_MANIFEST'])
OUT=ROOT_OUT/f'shard-{SHARD:02d}'
RUN.mkdir(parents=True,exist_ok=True)
OUT.mkdir(parents=True,exist_ok=True)
lib.RUN=RUN
lib.G1=OUT
LOCAL_WORKERS=max(1,int(os.environ.get('RESOURCE_CPU_CORES','1')))

def process_one(payload):
    lib.RUN=RUN/f'worker-{os.getpid()}'
    lib.RUN.mkdir(parents=True,exist_ok=True)
    index,item=payload
    rel=item['path'];size=int(item['size']);mtime=int(item['mtime_ns']);digest=item['sha256']
    p=lib.ROOT/rel;view=Path(rel).parts[3];experiment=Path(rel).parts[4];cat=lib.classify(rel);nf=lib.native_format(rel)
    before=p.stat();status='COMPLETE';error=None
    base={'source_path':rel,'source_sha256':digest,'source_size':size,'source_mtime_ns':mtime,'view':view,'experiment':experiment,'format_group':cat,'parser_format':nf}
    temp_ids=OUT/f'.ids-{SHARD:02d}-{index:06d}-{os.getpid()}.part.gz';temp_file=OUT/f'.file-{SHARD:02d}-{index:06d}-{os.getpid()}.part.gz'
    with gzip.open(temp_ids,'wb'):pass
    if (before.st_size,before.st_mtime_ns)!=(size,mtime):status='SOURCE_STAT_CHANGED';error='G0 stat mismatch'
    else:
        idstats={'native_id_rows':0}
        try:
            with gzip.open(temp_ids,'wt',encoding='utf-8',compresslevel=1) as iw:
                if nf=='h5ad':one=lib.parse_h5ad(p,rel,digest,experiment,iw)
                elif nf=='matrix_market':one=lib.parse_matrix_market(p)
                elif nf=='matrix_label':one=lib.parse_matrix_label(p,rel,digest,experiment,iw)
                elif nf=='xml':one=lib.parse_xml(p,rel,digest,experiment,iw)
                else:one=lib.parse_table(p,rel,digest,experiment,iw)
            idstats['native_id_rows']=one.get('native_id_rows',0)
            if nf=='matrix_market' and (not one['nnz_match'] or one['bad_width_rows'] or one['bad_coordinate_rows'] or one['bad_value_rows']):status='NEEDS_REVIEW'
            if nf=='h5ad' and not one['shape_matches_indices']:status='NEEDS_REVIEW'
            if nf=='table' and one['bad_utf8_lines']:status='NEEDS_REVIEW'
        except Exception as e:
            status='ERROR';error=f'{type(e).__name__}: {e}';one={}
            with gzip.open(temp_ids,'wb'):pass
        after=p.stat()
        if (after.st_size,after.st_mtime_ns,after.st_ino)!=(before.st_size,before.st_mtime_ns,before.st_ino):status='SOURCE_CHANGED_DURING_PARSE';error='input stat changed during parse'
        base.update(one)
    base.update({'native_id_rows':idstats.get('native_id_rows',0),'parser_state':status,'error':error})
    with gzip.open(temp_file,'wt',encoding='utf-8',compresslevel=1) as fw:fw.write(json.dumps(base,ensure_ascii=False,separators=(',',':'))+'\n')
    return base,str(temp_ids),str(temp_file)

def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
    return h.hexdigest()

def main():
    manifest=json.loads(MANIFEST.read_text())
    if manifest['shard_count']!=SHARDS or manifest['manifest_sha256']!=sha(MANIFEST):
        # The digest excludes its own field, checked below instead.
        body=dict(manifest); claimed=body.pop('manifest_sha256')
        actual=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        if manifest['shard_count']!=SHARDS or claimed!=actual:raise RuntimeError('manifest identity/count mismatch')
    else:
        body=dict(manifest); claimed=body.pop('manifest_sha256')
        actual=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        if claimed!=actual:raise RuntimeError('manifest canonical SHA mismatch')
    assigned=manifest['shards'][str(SHARD)]
    expected_paths={x['path'] for x in assigned}
    if len(expected_paths)!=len(assigned):raise RuntimeError('duplicate path in shard manifest')
    files=OUT/'files.jsonl.gz';ids=OUT/'native-ids.jsonl.gz';ckp=OUT/'checkpoint.json'
    if ckp.exists():
        ck=json.loads(ckp.read_text())
        for p,k in ((files,'files_size'),(ids,'ids_size')):
            if not p.exists() or p.stat().st_size<int(ck[k]):raise RuntimeError('checkpoint output truncated')
            with open(p,'r+b') as f:f.truncate(int(ck[k]))
        facts=[]
        with gzip.open(files,'rt') as f:
            for line in f:facts.append(json.loads(line))
        completed={x['source_path'] for x in facts}
        if completed!=set(ck['completed_paths']) or not completed<=expected_paths:raise RuntimeError('checkpoint path mismatch')
    else:
        if files.exists() or ids.exists():raise RuntimeError('partial shard outputs without checkpoint')
        files.touch();ids.touch();facts=[];completed=set()
        ck={'completed_files':0,'completed_bytes':0,'files_size':0,'ids_size':0,'ids_rows':0,'completed_paths':[]}
        lib.write_checkpoint(ckp,ck)
    expected_bytes=sum(int(x['size']) for x in assigned)
    processed_bytes=sum(int(x['source_size']) for x in facts)
    id_rows=sum(int(x.get('native_id_rows',0)) for x in facts)
    start_files=len(facts);start_bytes=processed_bytes
    elapsed_base=float(ck.get('elapsed_seconds',0))
    ACTIVE=lib.ACTIVE
    ACTIVE.update({'base_files':len(facts),'base_bytes':processed_bytes,'started':time.time(),'elapsed_before':float(ck.get('elapsed_seconds',0)),'last':0})
    counts={}
    for x in facts:counts[x['parser_state']]=counts.get(x['parser_state'],0)+1
    begun=time.time();last_metrics=0
    todo=[(i,item) for i,item in enumerate(assigned,1) if item['path'] not in completed]
    def commit(result):
        nonlocal processed_bytes,id_rows,ck,last_metrics
        base,temp_ids,temp_file=result;rel=base['source_path'];size=int(base['source_size'])
        lib.append_gzip_member(ids,temp_ids);lib.append_gzip_member(files,temp_file)
        Path(temp_ids).unlink(missing_ok=True);Path(temp_file).unlink(missing_ok=True)
        facts.append(base);completed.add(rel);counts[base['parser_state']]=counts.get(base['parser_state'],0)+1;processed_bytes+=size;id_rows+=base['native_id_rows']
        ck={'completed_files':len(facts),'completed_bytes':processed_bytes,'files_size':files.stat().st_size,'ids_size':ids.stat().st_size,'ids_rows':id_rows,
            'completed_paths':sorted(completed),'last_source_path':rel,'elapsed_seconds':round(elapsed_base+time.time()-begun,3)}
        lib.write_checkpoint(ckp,ck)
        now=time.time()
        if len(facts)%100==0 or now-last_metrics>=10 or len(facts)==len(assigned):
            metrics={'at':now,'shard_index':SHARD,'shard_count':SHARDS,'file_workers_per_shard':LOCAL_WORKERS,'completed_files':len(facts),'total_files':len(assigned),'completed_bytes':processed_bytes,'expected_bytes':expected_bytes,
                'states':counts,'native_id_rows':id_rows,'queue_remaining':len(assigned)-len(facts),'throughput_files_per_second':round((len(facts)-start_files)/max(now-begun,0.001),3),
                'throughput_source_bytes_per_second':round((processed_bytes-start_bytes)/max(now-begun,0.001),3),'unit':'source_files_and_bytes'}
            (RUN/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n');last_metrics=now
    with concurrent.futures.ProcessPoolExecutor(max_workers=LOCAL_WORKERS) as pool:
        futures=[pool.submit(process_one,payload) for payload in todo]
        for future in concurrent.futures.as_completed(futures):commit(future.result())
    unique={x['source_path'] for x in facts}
    summary={'shard_index':SHARD,'shard_count':SHARDS,'manifest_sha256':manifest['manifest_sha256'],'expected_files':len(assigned),'processed_files':len(facts),
        'expected_bytes':expected_bytes,'processed_bytes':processed_bytes,'source_states':counts,'native_id_rows':id_rows,
        'coverage_pass':len(unique)==len(expected_paths) and processed_bytes==expected_bytes and unique==expected_paths,
        'outputs':{p.name:{'path':str(p),'size_bytes':p.stat().st_size,'sha256':sha(p)} for p in (files,ids)},'finished_epoch':time.time()}
    (OUT/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    (RUN/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(summary,ensure_ascii=False))
    if not summary['coverage_pass'] or any(k not in ('COMPLETE','NEEDS_REVIEW') for k in counts):raise SystemExit(2)

if __name__=='__main__':main()
