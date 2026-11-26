#!/usr/bin/env python3
"""Read FoldComp Parquet payloads into recoverable per-record hash receipts."""
import argparse, concurrent.futures, gzip, hashlib, json, os, statistics, tempfile, time
from pathlib import Path
import pyarrow.parquet as pq

DEFAULT_MANIFEST=Path('/nas/nas1/shared/wzc-foldcomp-afdb-v4-g1-20261023/source-manifest-v1.json')

def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
    return h.hexdigest()

def atomic_json(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(path.name+f'.{os.getpid()}.tmp')
    tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n');os.replace(tmp,path)

def record_one(arg):
    source_root=Path(arg['source_root']);out_root=Path(arg['out_root']);manifest_sha=arg['manifest_sha256'];item=arg['item']
    rel=item['path'];source=source_root/rel;token=Path(rel).stem
    shard_root=out_root/f"shard-{arg['shard_index']:02d}";data_dir=shard_root/'records';receipt_dir=shard_root/'receipts'
    output=data_dir/f'{token}.jsonl.gz';receipt_path=receipt_dir/f'{token}.json'
    try:
        if output.is_file() and receipt_path.is_file():
            old=json.loads(receipt_path.read_text())
            if old.get('state')=='COMPLETE' and old.get('manifest_sha256')==manifest_sha and old.get('output',{}).get('sha256')==sha(output):
                return old
        st0=source.stat()
        if (st0.st_size,st0.st_mtime_ns)!=(item['size_bytes'],item['mtime_ns']):raise RuntimeError('source_stat_differs_from_frozen_manifest')
        pf=pq.ParquetFile(source,pre_buffer=False)
        if pf.metadata.num_rows!=item['parquet_rows'] or str(pf.schema_arrow)!=item['schema']:
            raise RuntimeError('parquet_footer_or_schema_differs_from_frozen_manifest')
        group_limits=[];start=0
        for gi in range(pf.metadata.num_row_groups):
            n=pf.metadata.row_group(gi).num_rows;group_limits.append((start,start+n,gi));start+=n
        output.parent.mkdir(parents=True,exist_ok=True);receipt_dir.mkdir(parents=True,exist_ok=True)
        tmp=output.with_name(output.name+f'.{os.getpid()}.partial')
        blob_sizes=[];ids_missing=blob_null=blob_empty=0;rows=0;group_ptr=0
        with open(tmp,'wb') as raw:
            with gzip.GzipFile(filename='',mode='wb',fileobj=raw,compresslevel=3,mtime=0) as gz:
                for batch in pf.iter_batches(batch_size=512,columns=['afdb_id','blob'],use_threads=False):
                    id_col=batch.column(0).to_pylist();blob_col=batch.column(1).to_pylist()
                    for afdb_id,blob in zip(id_col,blob_col):
                        while group_ptr+1<len(group_limits) and rows>=group_limits[group_ptr][1]:group_ptr+=1
                        gstart,gend,gi=group_limits[group_ptr]
                        if not isinstance(afdb_id,str) or not afdb_id:ids_missing+=1
                        if blob is None:
                            blob_null+=1;blob_len=0;digest=None
                        else:
                            if not isinstance(blob,bytes):blob=bytes(blob)
                            blob_len=len(blob);blob_sizes.append(blob_len)
                            if blob_len==0:blob_empty+=1
                            digest=hashlib.sha256(blob).hexdigest()
                        row={'source_path':rel,'source_manifest_sha256':manifest_sha,'source_size_bytes':item['size_bytes'],'source_mtime_ns':item['mtime_ns'],
                             'row_group':gi,'row_index_in_row_group':rows-gstart,'row_ordinal':rows,'afdb_id':afdb_id,'blob_bytes':blob_len,'blob_sha256':digest,
                             'record_state':'OK' if afdb_id and blob is not None and blob_len>0 else ('NULL_BLOB' if blob is None else ('EMPTY_BLOB' if blob_len==0 else 'EMPTY_AFDB_ID'))}
                        gz.write((json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n').encode())
                        rows+=1
        st1=source.stat()
        if (st1.st_size,st1.st_mtime_ns)!=(st0.st_size,st0.st_mtime_ns):raise RuntimeError('source_stat_changed_during_read')
        if rows!=item['parquet_rows']:raise RuntimeError(f'row_count_mismatch:{rows}!={item["parquet_rows"]}')
        os.replace(tmp,output)
        receipt={'state':'COMPLETE','source_path':rel,'source_manifest_sha256':manifest_sha,'source_size_bytes':st1.st_size,'source_mtime_ns':st1.st_mtime_ns,
                 'footer_rows':item['parquet_rows'],'rows_read_to_eof':rows,'complete_eof':True,'id_missing_rows':ids_missing,'blob_null_rows':blob_null,'blob_empty_rows':blob_empty,
                 'blob_bytes_total':sum(blob_sizes),'blob_bytes_min':min(blob_sizes) if blob_sizes else None,'blob_bytes_max':max(blob_sizes) if blob_sizes else None,
                 'blob_sha256_rows':sum(x is not None for x in blob_sizes),'reader':'pyarrow.ParquetFile.iter_batches(batch_size=512,columns=[afdb_id,blob],use_threads=False)','finished_epoch':time.time(),
                 'output':{'path':str(output),'size_bytes':output.stat().st_size,'sha256':sha(output)}}
        atomic_json(receipt_path,receipt);return receipt
    except Exception as e:
        try:
            if 'tmp' in locals() and tmp.exists():tmp.replace(tmp.with_suffix(tmp.suffix+'.failed'))
        except Exception:pass
        receipt={'state':'ERROR','source_path':rel,'source_manifest_sha256':manifest_sha,'error':f'{type(e).__name__}: {e}','finished_epoch':time.time()}
        atomic_json(receipt_path,receipt);return receipt

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--manifest',type=Path,default=DEFAULT_MANIFEST);ap.add_argument('--output-root',type=Path,default=Path('/nas/nas1/shared/wzc-foldcomp-afdb-v4-g1-20261023/payload-g1-v1'));ap.add_argument('--workers',type=int,default=None);ap.add_argument('--file-list-json',type=Path);a=ap.parse_args()
    manifest=json.loads(a.manifest.read_text());manifest_sha=manifest['manifest_sha256'];root=Path(manifest['source_root'])
    files=[x for x in manifest['files'] if x['path'].startswith('blobs/') and x['path'].endswith('.parquet')]
    if a.file_list_json:
        chosen=set(json.loads(a.file_list_json.read_text()));files=[x for x in files if x['path'] in chosen]
        if len(files)!=len(chosen):raise RuntimeError('pilot file list contains paths outside frozen manifest')
    shard_idx=int(os.environ.get('RESOURCE_SHARD_INDEX','0'));shard_count=int(os.environ.get('RESOURCE_SHARD_COUNT','1'))
    if shard_count<1 or shard_idx<0 or shard_idx>=shard_count:raise RuntimeError('invalid RESOURCE shard binding')
    files=files[shard_idx::shard_count]
    workers=a.workers or int(os.environ.get('RESOURCE_CPU_CORES','1'))
    a.output_root.mkdir(parents=True,exist_ok=True)
    args=[{'source_root':str(root),'out_root':str(a.output_root),'manifest_sha256':manifest_sha,'item':x,'shard_index':shard_idx} for x in files]
    results=[];started=time.time()
    run_dir=os.environ.get('RESOURCE_RUN_DIR')
    def emit_metrics():
        completed=sum(r.get('state')=='COMPLETE' for r in results);failed=sum(r.get('state')=='ERROR' for r in results)
        rows=sum(r.get('rows_read_to_eof',0) for r in results)
        m={'at':time.time(),'completed':completed,'failed':failed,'processed':rows,'throughput_rows_per_second':round(rows/max(0.001,time.time()-started),2),'unit':'rows_to_parquet_eof','queue_remaining':len(files)-completed-failed}
        if run_dir:atomic_json(Path(run_dir)/'metrics.json',m)
    if workers==1:
        for obj in args:results.append(record_one(obj));emit_metrics()
    else:
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as pool:
            futures=[pool.submit(record_one,obj) for obj in args]
            for future in concurrent.futures.as_completed(futures):results.append(future.result());emit_metrics()
    states={}
    for r in results:states[r['state']]=states.get(r['state'],0)+1
    rows=sum(r.get('rows_read_to_eof',0) for r in results);blobs=sum(r.get('blob_bytes_total',0) for r in results)
    summary={'schema':'foldcomp-parquet-payload-shard-g1-v1','shard_index':shard_idx,'shard_count':shard_count,'worker_count':workers,'manifest_sha256':manifest_sha,
             'assigned_files':len(files),'completed_files':states.get('COMPLETE',0),'error_files':states.get('ERROR',0),'rows_read_to_eof':rows,'blob_bytes_total':blobs,
             'finished_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'elapsed_seconds':round(time.time()-started,3),'throughput_rows_per_second':round(rows/max(0.001,time.time()-started),2),'states':states}
    atomic_json(a.output_root/f'shard-{shard_idx:02d}'/'summary.json',summary)
    metrics={'at':time.time(),'completed':summary['completed_files'],'failed':summary['error_files'],'processed':rows,'throughput_rows_per_second':summary['throughput_rows_per_second'],'unit':'rows_to_parquet_eof','queue_remaining':len(files)-summary['completed_files']-summary['error_files']}
    if run_dir:atomic_json(Path(run_dir)/'metrics.json',metrics)
    print(json.dumps(summary,ensure_ascii=False))
    if summary['error_files'] or summary['completed_files']!=len(files):raise SystemExit(2)

if __name__=='__main__':main()
