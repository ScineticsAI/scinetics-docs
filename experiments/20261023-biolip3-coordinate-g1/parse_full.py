#!/usr/bin/env python3
"""Full BioLiP3 PDB/ENT member coordinate syntax and chain/residue projection."""
import gzip,hashlib,json,os,tarfile,time,traceback
from collections import Counter,defaultdict
from multiprocessing import get_context
from pathlib import Path
ROOT=Path('/nas/nas5/yjx/scinetics-unified-tokenizer/data/biolip3/raw-20261021/files')
FULL=Path('/nas/nas8/users/wzc/experiments/20261023_biolip3_member_full_v1/full-v1')
OUT=Path('/nas/nas8/users/wzc/experiments/20261023_biolip3_coordinate_g1_v1/full-v1')
RUN=Path(os.environ['RESOURCE_RUN_DIR'])
EXPECTED_ARCHIVES=1976; EXPECTED_MEMBERS=1225093; EXPECTED_PDBS=1223117
EXPECTED_ARCHIVE_INDEX_SHA='41adf57abd139e8a169eeb3734ef695c7a2ed8640c08d377e5a7e2468a948ad2'
EXPECTED_MEMBER_INDEX_SHA='b41941922a8b7fbfcde2e51fb4072cc0825cb8d5cb92466a02449000bf00a0ce'
SUFFIXES=('.pdb','.ent','.pdb.gz','.ent.gz')
EXPECTED=defaultdict(Counter)
class HashReader:
 def __init__(self,path):self.f=open(path,'rb');self.h=hashlib.sha256()
 def read(self,n=-1):
  b=self.f.read(n)
  if b:self.h.update(b)
  return b
 def close(self):self.f.close()
def sha(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def parse_stream(fh):
 counts=Counter();chains=defaultdict(Counter);residues=defaultdict(set);bad=short=0;models=0;has_coord=False
 for raw in fh:
  if raw.startswith(b'MODEL '):models+=1
  rec=raw[:6].strip()
  if rec not in (b'ATOM',b'HETATM'):continue
  key=rec.decode('ascii').lower();line=raw.rstrip(b'\r\n')
  if len(line)<54:counts[key]+=1;short+=1;continue
  try:float(line[30:38]);float(line[38:46]);float(line[46:54])
  except (ValueError,IndexError):counts[key]+=1;bad+=1;continue
  counts[key]+=1;has_coord=True;cid=line[21:22].decode('ascii','replace').strip() or '_'
  rid=(line[22:27].decode('ascii','replace').strip(),line[17:20].decode('ascii','replace').strip())
  chains[cid][key]+=1;residues[cid].add(rid)
 chain_rows=[{'chain':c,'atom_records':v['atom'],'hetatm_records':v['hetatm'],'residues':len(residues[c])} for c,v in sorted(chains.items())]
 total=counts['atom']+counts['hetatm'];status='empty_or_no_coordinate_records' if total==0 else ('coordinate_review' if bad or short else 'coordinate_syntax_ok')
 return {'status':status,'atom_records':counts['atom'],'hetatm_records':counts['hetatm'],'bad_xyz_rows':bad,'short_coordinate_rows':short,'models':models or (1 if has_coord else 0),'has_numeric_coordinate':has_coord,'chains':chain_rows,'chain_count':len(chain_rows),'residue_count':sum(x['residues'] for x in chain_rows)}
def parse_member(tar,m):
 f=tar.extractfile(m)
 if f is None:return {'status':'extract_error','error':'tar.extractfile returned None'}
 try:
  if m.name.lower().endswith('.gz'):
   with gzip.GzipFile(fileobj=f,mode='rb') as z:return parse_stream(z)
  return parse_stream(f)
 except Exception as e:return {'status':'parse_error','error':type(e).__name__+': '+str(e)[:300]}
 finally:f.close()
def write_state(index,doc):
 target=RUN/f'shard-{index:02d}.state.json';tmp=target.with_suffix('.json.tmp');tmp.write_text(json.dumps(doc));tmp.replace(target)
def worker(index,archive_rows,workers):
 state={'worker':index,'archives_done':0,'archives_total':len(archive_rows),'pdb_members_done':0,'coordinate_status_counts':{},'archive_errors':0,'archive_sha_mismatches':0,'member_set_mismatches':0,'compressed_bytes':0,'finished':False}
 status=Counter(); archive_errors=[]; shard_members=OUT/f'shard-{index:02d}.members.jsonl.gz';shard_archives=OUT/f'shard-{index:02d}.archives.jsonl'
 with gzip.open(shard_members,'wt',encoding='utf-8',compresslevel=1) as mout, open(shard_archives,'w',encoding='utf-8') as aout:
  for ar in archive_rows:
   name=ar['archive'];path=ROOT/name;st=path.stat();expected=EXPECTED[name]
   rec={'archive':name,'class':ar['class'],'expected_size_bytes':ar['size_bytes'],'observed_size_bytes':st.st_size,'expected_mtime_ns':ar['mtime_ns'],'observed_mtime_ns':st.st_mtime_ns,'expected_sha256':ar['sha256'],'observed_sha256':None,'expected_pdb_members':sum(expected.values()),'observed_pdb_members':0,'member_set_match':False,'manifest_missing_count':0,'tar_unlisted_count':0,'member_header_mismatch_count':0,'coordinate_status_counts':{},'archive_status':'running','archive_error':None,'elapsed_seconds':None}
   started=time.time();actual=Counter();hash_reader=HashReader(path);member_header_mismatch=0
   try:
    with tarfile.open(fileobj=hash_reader,mode='r|bz2') as tar:
     for m in tar:
      if not m.isfile() or not m.name.lower().endswith(SUFFIXES):continue
      key=(m.name,int(m.size),int(m.chksum));actual[key]+=1;rec['observed_pdb_members']+=1
      fact=parse_member(tar,m);status[fact['status']]+=1;rec['coordinate_status_counts'][fact['status']]=rec['coordinate_status_counts'].get(fact['status'],0)+1
      is_manifest=actual[key]<=expected[key]
      if not is_manifest:member_header_mismatch+=1
      out={'archive':name,'class':ar['class'],'member_name':m.name,'member_size_bytes':int(m.size),'tar_header_checksum':int(m.chksum),'manifest_member_match':is_manifest,**fact}
      mout.write(json.dumps(out,separators=(',',':'),ensure_ascii=False)+'\n')
    while hash_reader.read(8*1024*1024):pass
   except Exception as e:rec['archive_error']=type(e).__name__+': '+str(e)[:500]
   finally:hash_reader.close()
   rec['observed_sha256']=hash_reader.h.hexdigest();sha_match=rec['observed_sha256']==ar['sha256'];size_match=st.st_size==ar['size_bytes'];mtime_match=st.st_mtime_ns==ar['mtime_ns']
   missing=sum((expected-actual).values());extra=sum((actual-expected).values())
   rec.update({'archive_sha_match':sha_match,'size_match':size_match,'mtime_match':mtime_match,'member_set_match':not missing and not extra,'manifest_missing_count':missing,'tar_unlisted_count':extra,'member_header_mismatch_count':member_header_mismatch,'elapsed_seconds':round(time.time()-started,3)})
   rec['archive_status']='complete' if sha_match and size_match and mtime_match and rec['member_set_match'] and rec['archive_error'] is None else 'review'
   if rec['archive_status']!='complete':archive_errors.append(name)
   aout.write(json.dumps(rec,separators=(',',':'),ensure_ascii=False)+'\n');aout.flush();mout.flush()
   state['archives_done']+=1;state['pdb_members_done']+=rec['observed_pdb_members'];state['coordinate_status_counts']=dict(status);state['archive_errors']=len(archive_errors);state['archive_sha_mismatches']+=int(not sha_match);state['member_set_mismatches']+=int(not rec['member_set_match']);state['compressed_bytes']+=st.st_size
   if state['archives_done']%8==0 or state['archives_done']==state['archives_total']:write_state(index,state)
 state['finished']=True;state['coordinate_status_counts']=dict(status);write_state(index,state)
 return state
def write_metrics(states,total_archives,total_members,started):
 done=sum(s.get('archives_done',0) for s in states);members=sum(s.get('pdb_members_done',0) for s in states);errs=sum(s.get('archive_errors',0) for s in states)
 doc={'at':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'phase':'full_coordinate_parse','completed':members,'accepted':sum(s.get('coordinate_status_counts',{}).get('coordinate_syntax_ok',0) for s in states),'rejected':sum(s.get('coordinate_status_counts',{}).get('coordinate_review',0) for s in states),'failed':sum(s.get('coordinate_status_counts',{}).get(k,0) for s in states for k in ('parse_error','extract_error','empty_or_no_coordinate_records')),'unit':'pdb_members','throughput':round(members/max(time.time()-started,1),3),'queue_remaining':max(0,total_members-members),'total':total_members,'archives_completed':done,'archives_total':total_archives,'archive_errors':errs,'quality_gate':'all-pdb-candidate-coordinate-chain-residue-projection'}
 p=RUN/'metrics.json';tmp=RUN/'metrics.json.tmp';tmp.write_text(json.dumps(doc));tmp.replace(p)
def main():
 OUT.mkdir(parents=True,exist_ok=False);started=time.time()
 archive_sha=sha(FULL/'archives.jsonl.gz');member_sha=sha(FULL/'members.jsonl.gz')
 if archive_sha!=EXPECTED_ARCHIVE_INDEX_SHA or member_sha!=EXPECTED_MEMBER_INDEX_SHA:raise RuntimeError('G0 manifest SHA mismatch')
 with gzip.open(FULL/'archives.jsonl.gz','rt') as f:archives=[json.loads(x) for x in f]
 if len(archives)!=EXPECTED_ARCHIVES:raise RuntimeError('archive count mismatch')
 with gzip.open(FULL/'members.jsonl.gz','rt') as f:
  member_rows=0;pdb_n=0
  for line in f:
   x=json.loads(line);member_rows+=1
   if x['member_type']=='file' and x['member_name'].lower().endswith(SUFFIXES):EXPECTED[x['archive']][(x['member_name'],int(x['size_bytes']),int(x['tar_header_checksum']))]+=1;pdb_n+=1
 if member_rows!=EXPECTED_MEMBERS or pdb_n!=EXPECTED_PDBS:raise RuntimeError(f'G0 member denominator mismatch rows={member_rows},pdb={pdb_n}')
 workers=min(8,int(os.getenv('RESOURCE_CPU_CORES','8')))
 # Deterministic byte-balanced assignment, with archive name as stable tie-breaker.
 buckets=[[] for _ in range(workers)];loads=[0]*workers
 for ar in sorted(archives,key=lambda x:(-x['size_bytes'],x['archive'])):
  i=min(range(workers),key=lambda j:(loads[j],j));buckets[i].append(ar);loads[i]+=ar['size_bytes']
 ctx=get_context('fork');procs=[]
 for i,b in enumerate(buckets):
  p=ctx.Process(target=worker,args=(i,b,workers),name=f'biolip-g1-{i}');p.start();procs.append(p)
 while any(p.is_alive() for p in procs):
  states=[]
  for i in range(workers):
   sp=RUN/f'shard-{i:02d}.state.json'
   try:states.append(json.loads(sp.read_text()))
   except Exception:states.append({'archives_done':0,'pdb_members_done':0,'coordinate_status_counts':{},'archive_errors':0})
  write_metrics(states,EXPECTED_ARCHIVES,EXPECTED_PDBS,started);time.sleep(2)
 for p in procs:p.join()
 states=[]
 for i,p in enumerate(procs):
  sp=RUN/f'shard-{i:02d}.state.json';states.append(json.loads(sp.read_text()) if sp.exists() else {})
  if p.exitcode!=0:raise RuntimeError(f'worker {i} exited {p.exitcode}')
 archives_done=sum(s.get('archives_done',0) for s in states);members_done=sum(s.get('pdb_members_done',0) for s in states);status=Counter()
 for s in states:status.update(s.get('coordinate_status_counts',{}))
 archive_errors=sum(s.get('archive_errors',0) for s in states);sha_mis=sum(s.get('archive_sha_mismatches',0) for s in states);member_mis=sum(s.get('member_set_mismatches',0) for s in states)
 outputs=[]
 for i in range(workers):
  for p in (OUT/f'shard-{i:02d}.members.jsonl.gz',OUT/f'shard-{i:02d}.archives.jsonl'):
   outputs.append({'path':str(p),'size_bytes':p.stat().st_size,'sha256':sha(p)})
 coverage=archives_done==EXPECTED_ARCHIVES and members_done==EXPECTED_PDBS and archive_errors==0 and sha_mis==0 and member_mis==0
 summary={'schema':'biolip3-coordinate-g1-v1','finished_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'source_root':str(ROOT),'g0_archive_manifest_sha256':archive_sha,'g0_member_manifest_sha256':member_sha,'source_archive_rows_expected':EXPECTED_ARCHIVES,'source_archive_rows_processed':archives_done,'source_pdb_member_rows_expected':EXPECTED_PDBS,'source_pdb_member_rows_parsed':members_done,'archive_error_count':archive_errors,'archive_sha_mismatch_count':sha_mis,'archive_member_set_mismatch_count':member_mis,'coordinate_status_counts':dict(status),'worker_count':workers,'worker_archive_assignment_bytes':loads,'worker_exit_codes':[p.exitcode for p in procs],'outputs':outputs,'elapsed_seconds':round(time.time()-started,3),'pdb_members_per_second':round(members_done/max(time.time()-started,1),3),'coverage_pass':coverage,'scope':'member-level PDB/ENT coordinate syntax, model, chain and residue facts only; does not validate BioLiP chain semantics or global identity'}
 (OUT/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n');write_metrics(states,EXPECTED_ARCHIVES,EXPECTED_PDBS,started)
 print(json.dumps(summary,ensure_ascii=False))
 if not coverage:raise SystemExit(2)
if __name__=='__main__':main()
