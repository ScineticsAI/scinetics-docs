#!/usr/bin/env python3
"""Fixed BioLiP3 coordinate parser pilot over audited member/archive manifests."""
import gzip, hashlib, json, os, tarfile, time, traceback
from concurrent.futures import ProcessPoolExecutor
from collections import Counter, defaultdict
from pathlib import Path
ROOT=Path('/nas/nas5/yjx/scinetics-unified-tokenizer/data/biolip3/raw-20261021/files')
FULL=Path('/nas/nas8/users/wzc/experiments/20261023_biolip3_member_full_v1/full-v1')
OUT=Path('/nas/nas8/users/wzc/experiments/20261023_biolip3_coordinate_g1_v1/pilot-v2')
RUN=Path(os.environ['RESOURCE_RUN_DIR'])
SEED='20261023-biolip3-coordinate-pilot-v1'
EXPECTED_MEMBER_SHA='b41941922a8b7fbfcde2e51fb4072cc0825cb8d5cb92466a02449000bf00a0ce'
EXPECTED_ARCHIVE_COUNT=1976
EXPECTED_PDB_COUNT=1223117

def sha(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''): h.update(b)
 return h.hexdigest()
def parse_pdb_stream(fh):
 counts=Counter(); chain=defaultdict(Counter); residue=defaultdict(set); bad_xyz=0; short=0; model_n=0; any_coord=False
 for line_no,raw in enumerate(fh,1):
  if raw.startswith(b'MODEL '): model_n+=1
  rec=raw[:6].strip()
  if rec not in (b'ATOM',b'HETATM'): continue
  if len(raw.rstrip(b'\r\n'))<54:
   counts[rec.decode().lower()]+=1; short+=1; continue
  b=raw.rstrip(b'\r\n')
  try: xyz=(float(b[30:38]),float(b[38:46]),float(b[46:54]))
  except (ValueError,IndexError):
   counts[rec.decode().lower()]+=1; bad_xyz+=1; continue
  counts[rec.decode().lower()]+=1; any_coord=True
  chain_id=b[21:22].decode('ascii','replace').strip() or '_'
  resseq=b[22:27].decode('ascii','replace').strip(); resname=b[17:20].decode('ascii','replace').strip()
  chain[chain_id][rec.decode().lower()]+=1
  residue[chain_id].add((resseq,resname))
 return {'atom_records':counts['atom'],'hetatm_records':counts['hetatm'],'bad_xyz_rows':bad_xyz,'short_coordinate_rows':short,'models':model_n or (1 if any_coord else 0),'has_numeric_coordinate':any_coord,'chains':[{'chain':c,'atom_records':v['atom'],'hetatm_records':v['hetatm'],'residues':len(residue[c])} for c,v in sorted(chain.items())],'chain_count':len(chain),'residue_count':sum(map(len,residue.values()))}
def parse_member(tar,member):
 f=tar.extractfile(member)
 if f is None: return {'status':'extract_error','error':'extractfile returned None'}
 try:
  if member.name.lower().endswith('.gz'):
   with gzip.GzipFile(fileobj=f,mode='rb') as z: stats=parse_pdb_stream(z)
  else: stats=parse_pdb_stream(f)
  n=stats['atom_records']+stats['hetatm_records']
  if n==0: status='empty_or_no_coordinate_records'
  elif stats['bad_xyz_rows'] or stats['short_coordinate_rows']: status='coordinate_review'
  else: status='coordinate_syntax_ok'
  return {'status':status,**stats}
 except Exception as e:
  return {'status':'parse_error','error':type(e).__name__+': '+str(e)[:300]}
 finally: f.close()
def write_metrics(phase,completed,total,accepted,failed,start,unit):
 m={'at':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'phase':phase,'completed':completed,'accepted':accepted,'rejected':0,'failed':failed,'throughput':completed/max(time.time()-start,1e-6),'unit':unit+'_per_second','queue_remaining':max(0,total-completed),'total':total,'quality_gate':'all-pdb-member-coordinate-syntax-chain-residue-facts'}
 tmp=RUN/'metrics.json.tmp'; tmp.write_text(json.dumps(m)); tmp.replace(RUN/'metrics.json')
def parse_archive(payload):
 archive,record,expected=payload
 path=ROOT/archive; st=path.stat()
 if st.st_size!=record['size_bytes'] or st.st_mtime_ns!=record['mtime_ns']:
  raise RuntimeError(f'archive stat mismatch: {archive}')
 seen=[]; class_name=record['class']; t0=time.time()
 row={'archive':archive,'class':class_name,'size_bytes':st.st_size,'archive_sha256_expected':record['sha256'],'pdb_manifest_members':len(expected),'tar_pdb_members':0,'parsed_members':0,'archive_error':None}
 facts=[]
 try:
  with tarfile.open(path,mode='r:bz2') as tar:
   for m in tar:
    if not m.isfile() or not m.name.lower().endswith(('.pdb','.ent','.pdb.gz','.ent.gz')): continue
    row['tar_pdb_members']+=1; seen.append(m.name)
    fact=parse_member(tar,m); row['parsed_members']+=1
    facts.append({'archive':archive,'class':class_name,'member_name':m.name,'member_size_bytes':int(m.size),'tar_header_checksum':int(m.chksum),**fact})
  expected_names=[r['member_name'] for r in expected]
  if Counter(seen)!=Counter(expected_names):
   row['member_set_match']=False; row['manifest_missing_count']=sum((Counter(expected_names)-Counter(seen)).values()); row['tar_unlisted_count']=sum((Counter(seen)-Counter(expected_names)).values())
  else:
   row['member_set_match']=True; row['manifest_missing_count']=0; row['tar_unlisted_count']=0
 except Exception as e:
  row['archive_error']=type(e).__name__+': '+str(e)[:300]
 row['elapsed_seconds']=round(time.time()-t0,3)
 return row,facts,st.st_size
def main():
 OUT.mkdir(parents=True,exist_ok=False); started=time.time()
 workers=min(8,int(os.getenv('RESOURCE_CPU_CORES','8')))
 member_hash=sha(FULL/'members.jsonl.gz')
 if member_hash!=EXPECTED_MEMBER_SHA: raise RuntimeError('audited member manifest SHA mismatch')
 archive_rows=[]
 with gzip.open(FULL/'archives.jsonl.gz','rt') as f:
  for line in f: archive_rows.append(json.loads(line))
 if len(archive_rows)!=EXPECTED_ARCHIVE_COUNT: raise RuntimeError('archive denominator mismatch')
 selected={}
 for cls in ('receptor','ligand'):
  candidates=[r for r in archive_rows if r.get('class')==cls]
  chosen=sorted(candidates,key=lambda r:hashlib.sha256((SEED+'\0'+r['archive']).encode()).digest())[:16]
  selected.update({r['archive']:r for r in chosen})
 selected_members=defaultdict(list); member_n=0; pdb_n=0
 with gzip.open(FULL/'members.jsonl.gz','rt') as f:
  for line in f:
   r=json.loads(line); member_n+=1
   if r['archive'] in selected and r['member_type']=='file' and r['member_name'].lower().endswith(('.pdb','.ent','.pdb.gz','.ent.gz')):
    selected_members[r['archive']].append(r); pdb_n+=1
 if member_n!=1225093: raise RuntimeError('member manifest row denominator mismatch')
 payloads=[(name,record,selected_members[name]) for name,record in sorted(selected.items())]
 rows=[]; errors=[]; member_results=[]; bytes_read=0
 with ProcessPoolExecutor(max_workers=workers) as pool:
  for done,(row,facts,nbytes) in enumerate(pool.map(parse_archive,payloads),1):
   rows.append(row); member_results.extend(facts); bytes_read+=nbytes
   if row.get('archive_error'):errors.append({'archive':row['archive'],'error':row['archive_error']})
   if done%4==0 or done==len(payloads): write_metrics('coordinate_parse_pilot_parallel',len(member_results),pdb_n,sum(x['status']=='coordinate_syntax_ok' for x in member_results),len(errors),started,'members')
 status=Counter(x['status'] for x in member_results)
 report={'schema':'biolip3-coordinate-parse-pilot-v2','seed':SEED,'workers':workers,'started_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(started)),'finished_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'raw_root':str(ROOT),'member_manifest_path':str(FULL/'members.jsonl.gz'),'member_manifest_sha256':member_hash,'member_manifest_rows_seen':member_n,'full_archive_manifest_rows':len(archive_rows),'selected_archive_count':len(selected),'selected_archive_count_by_class':dict(Counter(r['class'] for r in selected.values())),'selected_archive_bytes':bytes_read,'selected_pdb_member_count':pdb_n,'parsed_member_count':len(member_results),'member_status_counts':dict(status),'archives':rows,'members':member_results,'archive_error_count':len(errors),'member_set_mismatch_count':sum(not r.get('member_set_match',False) for r in rows),'errors':errors,'elapsed_seconds':round(time.time()-started,3),'compressed_mib_per_second':round(bytes_read/(1024**2)/max(time.time()-started,1e-6),3),'members_per_second':round(len(member_results)/max(time.time()-started,1e-6),3),'gate_pass':len(selected)==32 and len(member_results)==pdb_n and not errors and all(r.get('member_set_match') for r in rows)}
 (OUT/'pilot.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 write_metrics('coordinate_parse_pilot_parallel_complete',len(member_results),pdb_n,sum(x['status']=='coordinate_syntax_ok' for x in member_results),len(errors),started,'members')
 print(json.dumps({k:report[k] for k in ('workers','selected_archive_count','selected_archive_bytes','selected_pdb_member_count','parsed_member_count','member_status_counts','archive_error_count','member_set_mismatch_count','elapsed_seconds','compressed_mib_per_second','members_per_second','gate_pass')},ensure_ascii=False))

if __name__=='__main__': main()
