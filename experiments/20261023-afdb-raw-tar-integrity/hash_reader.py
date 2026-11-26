#!/usr/bin/env python3
import argparse,concurrent.futures,hashlib,json,os,time
from pathlib import Path
MAN_DEFAULT=Path('/nas/nas1/shared/wzc-afdb-raw-tar-integrity-20261023/source-manifest-v1.json')
def atomic(p,obj):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_name(p.name+f'.{os.getpid()}.tmp');tmp.write_text(json.dumps(obj,indent=2)+'\n');os.replace(tmp,p)
def one(a):
 item=a['item'];p=Path(item['source_tar']);out=Path(a['out']);name=hashlib.sha256(item['source_tar'].encode()).hexdigest()+'.json';rp=out/'shards'/f"shard-{a['si']:02d}"/'receipts'/name
 if rp.exists():
  old=json.load(open(rp))
  if old.get('state')=='COMPLETE' and old.get('manifest_sha256')==a['manifest_sha'] and old.get('actual_sha256')==item['declared_sha256'] and old.get('source_size_bytes')==item['size_bytes'] and old.get('source_mtime_ns')==item['mtime_ns']:return old
 try:
  st0=p.stat()
  if (st0.st_size,st0.st_mtime_ns)!=(item['size_bytes'],item['mtime_ns']):raise RuntimeError('source_stat_differs_from_frozen_manifest')
  h=hashlib.sha256();n=0;t=time.time()
  with open(p,'rb') as f:
   for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b);n+=len(b)
  st1=p.stat();got=h.hexdigest()
  if (st1.st_size,st1.st_mtime_ns)!=(st0.st_size,st0.st_mtime_ns):raise RuntimeError('source_stat_changed_during_read')
  r={'state':'COMPLETE' if n==item['size_bytes'] and got==item['declared_sha256'] else 'HASH_MISMATCH','source_tar':item['source_tar'],'download_json':item['download_json'],'manifest_sha256':a['manifest_sha'],'source_size_bytes':n,'source_mtime_ns':st1.st_mtime_ns,'declared_sha256':item['declared_sha256'],'actual_sha256':got,'sha_match':got==item['declared_sha256'],'eof':True,'elapsed_seconds':round(time.time()-t,3)}
 except Exception as e:r={'state':'ERROR','source_tar':item['source_tar'],'manifest_sha256':a['manifest_sha'],'error':f'{type(e).__name__}: {e}'}
 atomic(rp,r);return r
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--manifest',type=Path,default=MAN_DEFAULT);ap.add_argument('--output',type=Path,default=Path('/nas/nas1/shared/wzc-afdb-raw-tar-integrity-20261023/production-v1'));ap.add_argument('--file-list',type=Path);ap.add_argument('--workers',type=int);a=ap.parse_args();m=json.load(open(a.manifest));files=m['files']
 if a.file_list:
  chosen=set(json.load(open(a.file_list)));files=[x for x in files if x['source_tar'] in chosen]
  if len(files)!=len(chosen):raise RuntimeError('pilot paths not in frozen manifest')
 si=int(os.environ.get('RESOURCE_SHARD_INDEX','0'));sc=int(os.environ.get('RESOURCE_SHARD_COUNT','1'))
 if si<0 or si>=sc:raise RuntimeError('invalid executor shard env')
 files=files[si::sc];workers=a.workers or int(os.environ.get('RESOURCE_CPU_CORES','1'));t=time.time()
 args=[{'item':x,'out':str(a.output),'manifest_sha':m['manifest_sha256'],'si':si} for x in files]
 with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as pool:results=list(pool.map(one,args))
 counts={}
 for x in results:counts[x['state']]=counts.get(x['state'],0)+1
 summary={'schema':'afdb-raw-source-tar-sha256-shard-v1','manifest_sha256':m['manifest_sha256'],'shard_index':si,'shard_count':sc,'assigned_files':len(files),'states':counts,'bytes_read':sum(x.get('source_size_bytes',0) for x in results),'elapsed_seconds':round(time.time()-t,3),'throughput_bytes_per_second':round(sum(x.get('source_size_bytes',0) for x in results)/max(.001,time.time()-t),2)}
 atomic(a.output/'shards'/f'shard-{si:02d}'/'summary.json',summary);print(json.dumps(summary))
 if counts.get('ERROR',0) or counts.get('HASH_MISMATCH',0) or counts.get('COMPLETE',0)!=len(files):raise SystemExit(2)
if __name__=='__main__':main()
