#!/usr/bin/env python3
"""Full receipt/output closure and independent sampled payload hash audit."""
import hashlib,gzip,json,os,random,time,zlib
from pathlib import Path
import pyarrow.parquet as pq
BASE=Path('/nas/nas1/shared/wzc-foldcomp-afdb-v4-g1-20261023')
MAN=BASE/'source-manifest-v1.json'; OUT=BASE/'payload-g1-v1'; AUD=BASE/'payload-g1-v1'/'independent-audit.json'
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def stream_gzip(path):
 h=hashlib.sha256();d=zlib.decompressobj(31);n=0;tail=b'';total=0
 with open(path,'rb') as f:
  for b in iter(lambda:f.read(4*1024*1024),b''):
   h.update(b);raw=d.decompress(b);total+=len(raw)
   n+=raw.count(b'\n')
  if not d.eof:raise RuntimeError('gzip missing EOF/CRC: '+str(path))
  if d.unused_data:raise RuntimeError('unexpected trailing bytes: '+str(path))
 return h.hexdigest(),n,total
def main():
 t=time.time();m=json.load(open(MAN)); files={x['path']:x for x in m['files'] if x['path'].startswith('blobs/') and x['path'].endswith('.parquet')}
 assert len(files)==340 and sum(x['parquet_rows'] for x in files.values())==17016219
 receipts={};outputs=[];states={};rows=blobbytes=0
 for shard in (0,1):
  sroot=OUT/f'shard-{shard:02d}'; summary=json.load(open(sroot/'summary.json'))
  assert summary['manifest_sha256']==m['manifest_sha256'] and summary['shard_count']==2 and summary['shard_index']==shard
  assert summary['assigned_files']==170 and summary['completed_files']==170 and summary['error_files']==0
  recs=list((sroot/'receipts').glob('*.json'));assert len(recs)==170
  shard_rows=0
  for rp in recs:
   r=json.load(open(rp));assert r['state']=='COMPLETE' and r['complete_eof'] is True
   rel=r['source_path'];assert rel in files and rel not in receipts
   x=files[rel];assert (r['source_size_bytes'],r['source_mtime_ns'],r['footer_rows'],r['rows_read_to_eof'])==(x['size_bytes'],x['mtime_ns'],x['parquet_rows'],x['parquet_rows'])
   assert r['source_manifest_sha256']==m['manifest_sha256'] and r['blob_sha256_rows']==r['rows_read_to_eof']-r['blob_null_rows']
   op=Path(r['output']['path']);assert op.is_file() and op.stat().st_size==r['output']['size_bytes']
   oh,n,rawsize=stream_gzip(op);assert oh==r['output']['sha256'] and n==r['rows_read_to_eof']
   receipts[rel]=r;outputs.append({'source_path':rel,'compressed_sha256':oh,'jsonl_lines':n,'uncompressed_jsonl_bytes':rawsize})
   shard_rows+=n;rows+=n;blobbytes+=r['blob_bytes_total'];states[r['state']]=states.get(r['state'],0)+1
  assert shard_rows==summary['rows_read_to_eof']
  assert (sroot/'records').exists() and not list((sroot/'records').glob('*.partial'))
  for p in (sroot/'records').glob('*.failed'):raise RuntimeError('failed partial exists '+str(p))
  for rp in recs:
   r=json.load(open(rp));rel=r['source_path']
   st=(Path(m['source_root'])/rel).stat();assert (st.st_size,st.st_mtime_ns)==(r['source_size_bytes'],r['source_mtime_ns'])
 assert set(receipts)==set(files)
 assert rows==sum(x['parquet_rows'] for x in files.values())==17016219
 # Deterministic, independently re-read 3 sizeable sources. Compare IDs and raw blob hashes to output records.
 chosen=['blobs/00000.parquet','blobs/00113.parquet','blobs/00339.parquet']
 samples=[]
 for rel in chosen:
  x=files[rel];shard=sorted(files).index(rel)%2;r=receipts[rel];op=Path(r['output']['path']);pf=pq.ParquetFile(Path(m['source_root'])/rel)
  row_ord=0
  with gzip.open(op,'rb') as gz:
   for batch in pf.iter_batches(batch_size=512,columns=['afdb_id','blob'],use_threads=False):
    ids=batch.column(0).to_pylist();blobs=batch.column(1).to_pylist()
    for ident,blob in zip(ids,blobs):
     line=gz.readline();rec=json.loads(line)
     assert rec['afdb_id']==ident and rec['blob_bytes']==len(blob) and rec['blob_sha256']==hashlib.sha256(blob).hexdigest()
     assert rec['source_path']==rel and rec['row_ordinal']==row_ord
     row_ord+=1
     samples.append(1)
   assert gz.read()==b''
 report={'schema':'foldcomp-afdb-v4-d21m-g1-independent-audit-v1','manifest_sha256':m['manifest_sha256'],'source_files_expected':340,'source_files_receipted':len(receipts),'footer_rows_expected':17016219,'rows_read_to_eof':rows,'blob_bytes_total':blobbytes,'state_counts':states,'output_files_gzip_crc_sha_linecount_checked':len(outputs),'source_stat_rechecks':len(receipts),'sampled_source_shards':chosen,'sampled_rows_with_independent_blob_sha':len(samples),'independent_pass':True,'scope':'Parquet payload readability and per-row source/hash evidence only; no FoldComp structure decoding or AFDB identity bridge','elapsed_seconds':round(time.time()-t,3)}
 AUD.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
