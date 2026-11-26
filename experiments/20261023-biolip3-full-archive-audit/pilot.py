#!/usr/bin/env python3
import concurrent.futures, hashlib, json, os, tarfile, time
from pathlib import Path
ROOT=Path('/nas/nas5/yjx/scinetics-unified-tokenizer/data/biolip3/raw-20261021/files')
OUT=Path(os.environ['RESOURCE_RUN_DIR'])/'biolip3-archive-scan-pilot.json'
SEED='biolip3-member-full-pilot-v1'; N=64
class HashingReader:
 def __init__(self,path): self.f=path.open('rb'); self.h=hashlib.sha256()
 def read(self,n=-1):
  b=self.f.read(n)
  if b:self.h.update(b)
  return b
 def close(self): self.f.close()
def choose(files):
 return sorted(files,key=lambda p:hashlib.sha256((SEED+'\0'+p.name).encode()).digest())[:N]
def scan(p):
 st=p.stat(); counts={'members':0,'regular':0,'pdb':0,'dirs':0}; errors=[]; h=HashingReader(p); t=time.time()
 try:
  with tarfile.open(fileobj=h,mode='r|bz2') as tar:
   for m in tar:
    counts['members']+=1
    if m.isdir(): counts['dirs']+=1
    if m.isfile():
     counts['regular']+=1
     if m.name.lower().endswith(('.pdb','.ent','.pdb.gz','.ent.gz')): counts['pdb']+=1
  while h.read(8*1024*1024): pass
  return {'archive':p.name,'size_bytes':st.st_size,'mtime_ns':st.st_mtime_ns,'sha256':h.h.hexdigest(),**counts,'elapsed_seconds':time.time()-t,'status':'complete'}
 except Exception as e:
  return {'archive':p.name,'size_bytes':st.st_size,'mtime_ns':st.st_mtime_ns,**counts,'elapsed_seconds':time.time()-t,'status':'error','error':type(e).__name__+': '+str(e)[:300]}
 finally:h.close()
def main():
 start=time.time(); files=[p for p in ROOT.iterdir() if p.is_file() and p.name.endswith('.tar.bz2')]
 sample=choose([p for p in files if p.name.startswith('receptor_')])+choose([p for p in files if p.name.startswith('ligand_')])
 workers=int(os.getenv('RESOURCE_CPU_CORES','8'))
 results=[]; done=0; errors=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
  fs=[ex.submit(scan,p) for p in sample]
  for f in concurrent.futures.as_completed(fs):
   r=f.result(); results.append(r); done+=1
   if r['status']!='complete':errors.append(r)
   if done%8==0 or done==len(sample):
    metrics={'at':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'completed':done,'accepted':done-len(errors),'rejected':0,'failed':len(errors),'throughput':done/max(time.time()-start,1e-6),'unit':'archives_per_second','queue_remaining':len(sample)-done,'total':len(sample),'workers':workers,'quality_gate':'tar-eof-and-sha256'}
    tmp=Path(os.environ['RESOURCE_RUN_DIR'])/'metrics.json.tmp'; tmp.write_text(json.dumps(metrics)); tmp.replace(tmp.with_suffix(''))
 report={'schema':'biolip3-full-archive-pilot-v1','seed':SEED,'sample_per_class':N,'inventory_files_seen':len(files),'class_files':{'receptor':sum(p.name.startswith('receptor_') for p in files),'ligand':sum(p.name.startswith('ligand_') for p in files)},'sample_count':len(results),'workers':workers,'archives':sorted(results,key=lambda x:x['archive']),'archive_errors':errors,'sample_bytes':sum(x['size_bytes'] for x in results),'member_count':sum(x['members'] for x in results),'pdb_member_count':sum(x['pdb'] for x in results),'elapsed_seconds':round(time.time()-start,3),'sha_pass':sum('sha256' in x for x in results)}
 OUT.write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({k:report[k] for k in ('inventory_files_seen','class_files','sample_count','workers','sample_bytes','member_count','pdb_member_count','archive_errors','sha_pass','elapsed_seconds')}))
if __name__=='__main__':main()
