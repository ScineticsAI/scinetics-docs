#!/usr/bin/env python3
"""Independent reparse and archive/member coverage audit of the fixed pilot."""
import gzip,hashlib,json,os,tarfile,time
from collections import Counter,defaultdict
from pathlib import Path
ROOT=Path('/nas/nas5/yjx/scinetics-unified-tokenizer/data/biolip3/raw-20261021/files')
FULL=Path('/nas/nas8/users/wzc/experiments/20261023_biolip3_member_full_v1/full-v1')
PILOT=Path('/nas/nas8/users/wzc/experiments/20261023_biolip3_coordinate_g1_v1/pilot-v1/pilot.json')
RUN=Path(os.environ['RESOURCE_RUN_DIR'])
SEED='20261023-biolip3-coordinate-pilot-v1'
MEMBER_SHA='b41941922a8b7fbfcde2e51fb4072cc0825cb8d5cb92466a02449000bf00a0ce'
class HashReader:
 def __init__(self,path): self.f=open(path,'rb'); self.h=hashlib.sha256()
 def read(self,n=-1):
  b=self.f.read(n)
  if b:self.h.update(b)
  return b
 def close(self): self.f.close()
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def coords(fh):
 atom=het=bad=short=models=0; seen=False; chains=defaultdict(lambda:[0,0,set()])
 for b in fh:
  if b.startswith(b'MODEL '): models+=1
  rec=b[:6].strip()
  if rec not in (b'ATOM',b'HETATM'):continue
  if rec==b'ATOM':atom+=1
  else:het+=1
  line=b.rstrip(b'\r\n')
  if len(line)<54: short+=1;continue
  try:
   float(line[30:38]);float(line[38:46]);float(line[46:54])
  except (ValueError,IndexError):bad+=1;continue
  seen=True;cid=line[21:22].decode('ascii','replace').strip() or '_'; res=(line[22:27].decode('ascii','replace').strip(),line[17:20].decode('ascii','replace').strip())
  x=chains[cid];x[0 if rec==b'ATOM' else 1]+=1;x[2].add(res)
 chain_rows=[{'chain':k,'atom_records':v[0],'hetatm_records':v[1],'residues':len(v[2])} for k,v in sorted(chains.items())]
 status='empty_or_no_coordinate_records' if atom+het==0 else ('coordinate_review' if bad or short else 'coordinate_syntax_ok')
 return {'status':status,'atom_records':atom,'hetatm_records':het,'bad_xyz_rows':bad,'short_coordinate_rows':short,'models':models or (1 if seen else 0),'has_numeric_coordinate':seen,'chains':chain_rows,'chain_count':len(chain_rows),'residue_count':sum(x['residues'] for x in chain_rows)}
def main():
 t=time.time(); mh=sha(FULL/'members.jsonl.gz')
 if mh!=MEMBER_SHA:raise RuntimeError('G0 member manifest SHA mismatch')
 pilot=json.loads(PILOT.read_text())
 if not pilot.get('gate_pass'):raise RuntimeError('worker pilot gate failed')
 archives=[]
 with gzip.open(FULL/'archives.jsonl.gz','rt') as f:archives=[json.loads(x) for x in f]
 selected={}
 for cls in ('receptor','ligand'):
  a=[r for r in archives if r['class']==cls]
  for r in sorted(a,key=lambda x:hashlib.sha256((SEED+'\0'+x['archive']).encode()).digest())[:16]:selected[r['archive']]=r
 if set(selected)!=set(x['archive'] for x in pilot['archives']):raise RuntimeError('fixed archive cohort differs')
 expected=defaultdict(list); total_members=0
 with gzip.open(FULL/'members.jsonl.gz','rt') as f:
  for line in f:
   r=json.loads(line); total_members+=1
   if r['archive'] in selected and r['member_type']=='file' and r['member_name'].lower().endswith(('.pdb','.ent','.pdb.gz','.ent.gz')):expected[r['archive']].append(r)
 if total_members!=1225093:raise RuntimeError('member manifest row count mismatch')
 worker={ (x['archive'],x['member_name']):x for x in pilot['members'] }
 if len(worker)!=pilot['parsed_member_count']:raise RuntimeError('worker member output duplicate key')
 recomputed={}; archive_audit=[]; sha_ok=0
 for name,ar in sorted(selected.items()):
  path=ROOT/name; st=path.stat()
  if st.st_size!=ar['size_bytes'] or st.st_mtime_ns!=ar['mtime_ns']:raise RuntimeError(f'stat mismatch {name}')
  h=HashReader(path); seen=[]; count=0
  try:
   with tarfile.open(fileobj=h,mode='r|bz2') as tar:
    for m in tar:
     if not m.isfile() or not m.name.lower().endswith(('.pdb','.ent','.pdb.gz','.ent.gz')):continue
     count+=1;seen.append(m.name);f=tar.extractfile(m)
     if f is None:raise RuntimeError(f'extract None {name}:{m.name}')
     try:
      if m.name.lower().endswith('.gz'):
       with gzip.GzipFile(fileobj=f,mode='rb') as z: fact=coords(z)
      else:fact=coords(f)
     finally:f.close()
     recomputed[(name,m.name)]={'archive':name,'class':ar['class'],'member_name':m.name,'member_size_bytes':int(m.size),'tar_header_checksum':int(m.chksum),**fact}
   while h.read(8*1024*1024):pass
  finally:h.close()
  eh=[r['member_name'] for r in expected[name]]
  if Counter(seen)!=Counter(eh):raise RuntimeError(f'member set mismatch: {name}')
  got=h.h.hexdigest();ok=got==ar['sha256'];sha_ok+=int(ok)
  if not ok:raise RuntimeError(f'archive SHA mismatch {name}')
  archive_audit.append({'archive':name,'member_count':len(seen),'pdb_candidate_count':count,'full_sha256':got,'sha_match':ok})
 mismatches=[]
 if set(recomputed)!=set(worker):raise RuntimeError(f'member key set mismatch expected={len(recomputed)} worker={len(worker)}')
 for k,x in recomputed.items():
  y=worker[k]
  for field,value in x.items():
   if y.get(field)!=value:
    if len(mismatches)<50:mismatches.append({'key':k,'field':field,'expected':value,'observed':y.get(field)})
 if mismatches:raise RuntimeError(f'pilot coordinate differences {len(mismatches)}; sample={mismatches[:3]}')
 report={'schema':'biolip3-coordinate-pilot-independent-audit-v1','at_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'pilot_sha256':sha(PILOT),'g0_member_manifest_sha256':mh,'source_archive_denominator':1976,'pilot_archives':len(selected),'pilot_archive_sha_pass':sha_ok,'pilot_archive_sha_expected':len(selected),'source_member_rows':total_members,'pilot_pdb_members_recomputed':len(recomputed),'worker_pdb_members':len(worker),'member_key_diff_count':0,'coordinate_fact_diff_count':0,'status_counts':dict(Counter(x['status'] for x in recomputed.values())),'archive_audit':archive_audit,'elapsed_seconds':round(time.time()-t,3),'pass':sha_ok==32 and len(recomputed)==pilot['parsed_member_count'] and not mismatches}
 (RUN/'independent-pilot-audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False))
 if not report['pass']:raise SystemExit(2)
if __name__=='__main__':main()
