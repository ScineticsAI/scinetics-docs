#!/usr/bin/env python3
"""Read-only manifest-to-object inventory for AFDB raw and restore views."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json, hashlib, gzip, os, time
from collections import Counter, defaultdict
BASES=[]
for n in (2,3,4):
    BASES.append((f'afdb-original-nas{n}', Path(f'/nas/nas{n}/jiaxianyan/RSI-BioMatrix-afdb-raw-v1/objects')))
for n in (2,3,4):
    BASES.append((f'afdb-restore-view-nas{n}', Path(f'/nas/nas{n}/jiaxianyan/RSI-BioMatrix-afdb-restore-encoded-v1/objects')))
OUT=Path(os.environ.get('RESOURCE_RUN_DIR','/tmp'))
OUT.mkdir(parents=True,exist_ok=True)
records=[]; summaries={}; bad=[]; seen_sha=defaultdict(list); started=time.time()

def walk(root):
    # Known layout: objects/<first-two-hex>/<64-hex-object-id>/{download.json,source.tar}
    for pfx in root.iterdir():
        if not pfx.is_dir(): continue
        for obj in pfx.iterdir():
            if not obj.is_dir(): continue
            m=obj/'download.json'
            if m.is_file(): yield m

for name,root in BASES:
    counts=Counter(); n=0; actual_bytes=0; declared_bytes=0; complete_bytes=0; missing=0; mismatches=0; hashes=0
    if not root.is_dir():
        summaries[name]={'root':str(root),'exists':False}; continue
    paths=list(walk(root))
    print(f'{name}: manifest_count={len(paths)}',flush=True)
    outpath=OUT/f'{name}.jsonl.gz'
    with gzip.open(outpath,'wt',encoding='utf-8',compresslevel=3) as out:
      for i,m in enumerate(paths,1):
        try:
          meta=json.loads(m.read_text()); tar=m.parent/'source.tar'; st=tar.stat() if tar.is_file() else None
          actual=st.st_size if st else None; declared=meta.get('bytes'); sha=meta.get('sha256')
          status='complete' if meta.get('complete') is True else 'incomplete'
          counts[status]+=1; n+=1
          if st: actual_bytes+=actual
          else: missing+=1
          if isinstance(declared,int): declared_bytes+=declared
          if status=='complete' and st: complete_bytes+=actual
          if st and isinstance(declared,int) and actual!=declared: mismatches+=1
          if isinstance(sha,str): hashes+=1; seen_sha[sha].append((name,str(tar),actual))
          row={'root_view':name,'manifest':str(m),'object_id':m.parent.name,'source_tar':str(tar),'exists':bool(st),'actual_bytes':actual,'declared_bytes':declared,'complete':meta.get('complete'),'sha256':sha,'source':meta.get('source',{})}
          out.write(json.dumps(row,sort_keys=True)+'\n')
        except Exception as e:
          bad.append({'view':name,'manifest':str(m),'error':repr(e)})
        if i%10000==0: print(f'{name}: processed={i} elapsed_s={time.time()-started:.1f}',flush=True)
    summaries[name]={'root':str(root),'exists':True,'manifest_count':len(paths),'processed':n,'state_counts':dict(counts),'physical_source_tar_bytes':actual_bytes,'declared_bytes_sum':declared_bytes,'complete_source_tar_bytes':complete_bytes,'missing_tar':missing,'declared_actual_size_mismatch':mismatches,'sha_present':hashes,'manifest_errors':sum(1 for x in bad if x['view']==name),'manifest_stream':str(outpath)}
    print(f'{name}: {summaries[name]}',flush=True)
dups=[]
for sha,items in seen_sha.items():
    if len(items)>1: dups.append({'sha256':sha,'items':items})
result={'started_unix':started,'ended_unix':time.time(),'elapsed_seconds':time.time()-started,'views':summaries,'cross_view_duplicate_hash_groups':len(dups),'duplicate_hash_examples':dups[:100],'manifest_errors':bad}
(OUT/'summary.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print('FINAL',json.dumps({k:v for k,v in result.items() if k!='manifest_errors'},sort_keys=True),flush=True)
