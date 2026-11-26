#!/usr/bin/env python3
"""Read-only concurrent metadata reconciliation for AFDB restore views on NAS3/4."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import json,gzip,os,time,hashlib
BASES=[('afdb-restore-view-nas3',Path('/nas/nas3/jiaxianyan/RSI-BioMatrix-afdb-restore-encoded-v1/objects')),('afdb-restore-view-nas4',Path('/nas/nas4/jiaxianyan/RSI-BioMatrix-afdb-restore-encoded-v1/objects'))]
OUT=Path(os.environ['RESOURCE_RUN_DIR']); OUT.mkdir(parents=True,exist_ok=True)

def iter_manifests(root):
 for pfx in root.iterdir():
  if pfx.is_dir():
   for obj in pfx.iterdir():
    m=obj/'download.json'
    if m.is_file(): yield m

def read_one(m,name):
 meta=json.loads(m.read_text()); tar=m.parent/'source.tar'; st=tar.stat() if tar.is_file() else None
 return {'view':name,'manifest':str(m),'object_id':m.parent.name,'source_tar':str(tar),'exists':bool(st),'actual_bytes':st.st_size if st else None,'declared_bytes':meta.get('bytes'),'complete':meta.get('complete'),'sha256':meta.get('sha256'),'source':meta.get('source',{})}

def main():
 start=time.time(); sums={}; allsha={}
 workers=int(os.getenv('RESOURCE_CPU_CORES','4'))
 for name,root in BASES:
  paths=list(iter_manifests(root)); outpath=OUT/f'{name}.jsonl.gz'; n=0; total=0; missing=0; mismatch=0; errors=0; state={}
  print(name,'manifests_discovered',len(paths),flush=True)
  with gzip.open(outpath,'wt',compresslevel=3) as out, ThreadPoolExecutor(max_workers=workers) as pool:
   fut={pool.submit(read_one,m,name):m for m in paths}
   for f in as_completed(fut):
    try:
     r=f.result(); n+=1; total+=r['actual_bytes'] or 0; missing+=not r['exists']; mismatch+=r['exists'] and r['actual_bytes']!=r['declared_bytes']; state[str(r['complete'])]=state.get(str(r['complete']),0)+1
     if r['sha256']: allsha.setdefault(r['sha256'],[]).append(r['source_tar'])
     out.write(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n')
    except Exception as e:
     errors+=1; out.write(json.dumps({'view':name,'manifest':str(fut[f]),'error':type(e).__name__+':'+str(e)[:200]},sort_keys=True)+'\n')
    if n and n%5000==0: print(name,'processed',n,'/',len(paths),'elapsed_s',round(time.time()-start,1),flush=True)
  sums[name]={'root':str(root),'manifest_count':len(paths),'processed':n,'complete_counts':state,'physical_source_tar_bytes':total,'missing_tar':missing,'size_mismatch':mismatch,'errors':errors,'manifest_stream':str(outpath)}
  print(name,sums[name],flush=True)
 dup={k:v for k,v in allsha.items() if len(v)>1}
 summary={'started_unix':start,'finished_unix':time.time(),'elapsed_seconds':round(time.time()-start,2),'views':sums,'duplicate_sha_groups':len(dup),'duplicate_sha_examples':list(dup.items())[:50],'workers':workers}
 (OUT/'summary.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
 print('FINAL',json.dumps(summary,sort_keys=True),flush=True)
if __name__=='__main__': main()
