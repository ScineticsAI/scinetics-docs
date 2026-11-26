#!/usr/bin/env python3
"""Independent BioLiP3 package/member/annotation audit; run after full worker EOF."""
import gzip,hashlib,json,os,sqlite3,time
from pathlib import Path
ROOT=Path('/nas/nas5/yjx/scinetics-unified-tokenizer/data/biolip3/raw-20261021/files')
OUT=Path('/nas/nas8/users/wzc/experiments/20261023_biolip3_member_full_v1/full-v1')
RUN=Path(os.environ['RESOURCE_RUN_DIR'])
EXPECTED_ARCHIVES=1976; EXPECTED_ANNOTATIONS=989058

def sha(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def main():
 start=time.time(); summary=json.loads((OUT/'summary.json').read_text())
 if not summary.get('coverage_pass'): raise RuntimeError('worker summary coverage_pass false')
 # Reconcile output package manifest to live source inventory and independently hash stable 32-object sample.
 rows=[]
 with gzip.open(OUT/'archives.jsonl.gz','rt') as f:
  for line in f: rows.append(json.loads(line))
 src={p.name:p for p in ROOT.glob('*.tar.bz2')}
 if len(rows)!=EXPECTED_ARCHIVES or len(src)!=EXPECTED_ARCHIVES: raise RuntimeError(f'archive denominator mismatch output={len(rows)} source={len(src)}')
 source_archive_count=len(src)
 seen=set(); metadata_diff=[]
 for r in rows:
  name=r['archive']; p=src.get(name)
  if p is None or name in seen: metadata_diff.append({'archive':name,'reason':'missing_or_duplicate'}); continue
  seen.add(name); st=p.stat()
  if st.st_size!=r['size_bytes'] or st.st_mtime_ns!=r['mtime_ns']: metadata_diff.append({'archive':name,'reason':'stat_mismatch'})
 if len(seen)!=EXPECTED_ARCHIVES: raise RuntimeError(f'unique source packages={len(seen)}')
 if metadata_diff: raise RuntimeError(f'package metadata diffs={len(metadata_diff)}')
 # Deterministic sample full content hash, in addition to worker-computed all-archive hashes.
 sample=sorted(rows,key=lambda r:hashlib.sha256(('biolip3-audit-v1\0'+r['archive']).encode()).digest())[:32]
 sample_results=[]
 for r in sample:
  got=sha(src[r['archive']]); ok=got==r['sha256']; sample_results.append({'archive':r['archive'],'expected_sha256':r['sha256'],'observed_sha256':got,'pass':ok})
 if not all(x['pass'] for x in sample_results): raise RuntimeError('independent archive sha sample mismatch')
 # Rebuild separate SQLite lookup from member output, then independently redo source annotation key join.
 dbp=Path('/tmp/biolip3-member-audit-v2.sqlite')
 if dbp.exists(): dbp.unlink()
 db=sqlite3.connect(dbp); db.execute('PRAGMA journal_mode=OFF'); db.execute('PRAGMA synchronous=OFF'); db.execute('CREATE TABLE member(class TEXT,member_name TEXT,archive TEXT,size_bytes INT,member_type TEXT,tar_header_checksum INT)')
 member_n=0
 with gzip.open(OUT/'members.jsonl.gz','rt') as f:
  batch=[]
  for line in f:
   r=json.loads(line); batch.append((r['class'],r['member_name'],r['archive'],r['size_bytes'],r['member_type'],r['tar_header_checksum'])); member_n+=1
   if len(batch)>=10000: db.executemany('INSERT INTO member VALUES (?,?,?,?,?,?)',batch); batch.clear()
  if batch: db.executemany('INSERT INTO member VALUES (?,?,?,?,?,?)',batch)
 db.execute('CREATE INDEX lookup_member ON member(class,member_name)'); db.commit()
 member_sha=sha(OUT/'members.jsonl.gz')
 if member_sha!='b41941922a8b7fbfcde2e51fb4072cc0825cb8d5cb92466a02449000bf00a0ce': raise RuntimeError('member manifest SHA mismatch')
 if member_n!=1225093: raise RuntimeError(f'member denominator mismatch={member_n}')
 raw=ROOT/'BioLiP.txt.gz'; raw_sha=sha(raw)
 if raw_sha!=summary['annotation_sha256']: raise RuntimeError('raw annotation SHA differs from worker summary')
 counts={'both_unique':0,'both_missing':0,'one_or_ambiguous':0,'malformed':0}; ann_n=0; output_n=0; mismatch=[]
 with gzip.open(raw,'rt',encoding='utf-8',errors='strict',newline='') as src, gzip.open(OUT/'annotation-member-join.jsonl.gz','rt',encoding='utf-8') as dst:
  for line_no,(line,outline) in enumerate(zip(src,dst),1):
   ann_n+=1; got=json.loads(outline); f=line.rstrip('\r\n').split('\t')
   if len(f)!=21: counts['malformed']+=1; continue
   expected={'receptor':f'receptor/{f[0]}{f[1]}.pdb','ligand':f'ligand/{f[0]}_{f[4]}_{f[5]}_{f[6]}.pdb'}
   matches={k:db.execute('SELECT archive,size_bytes,tar_header_checksum FROM member WHERE class=? AND member_name=? ORDER BY archive',(k,v)).fetchall() for k,v in expected.items()}
   status='both_unique' if len(matches['receptor'])==len(matches['ligand'])==1 else ('both_missing' if not matches['receptor'] and not matches['ligand'] else 'one_or_ambiguous')
   counts[status]+=1; output_n+=1
   expected_match_rows={k:[{'archive':x[0],'size_bytes':x[1],'tar_header_checksum':x[2]} for x in v] for k,v in matches.items()}
   if got.get('annotation_line')!=line_no or got.get('expected_members')!=expected or got.get('receptor_match_count')!=len(matches['receptor']) or got.get('ligand_match_count')!=len(matches['ligand']) or got.get('receptor_matches')!=expected_match_rows['receptor'] or got.get('ligand_matches')!=expected_match_rows['ligand'] or got.get('status')!=status:
    if len(mismatch)<100: mismatch.append({'line':line_no,'expected':expected,'computed_status':status,'output':got})
  extra=next(dst,None)
  extra_source=next(src,None)
 db.close()
 if ann_n!=EXPECTED_ANNOTATIONS or output_n!=EXPECTED_ANNOTATIONS or extra is not None or extra_source is not None: raise RuntimeError(f'join EOF mismatch source={ann_n} output={output_n} extra_output={extra is not None} extra_source={extra_source is not None}')
 if mismatch: raise RuntimeError(f'independent join mismatches={len(mismatch)}')
 report={'schema':'biolip3-independent-audit-v1','at_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'worker_summary_sha256':sha(OUT/'summary.json'),'archive_rows':len(rows),'source_archive_count':source_archive_count,'source_stat_diff_count':len(metadata_diff),'member_manifest_rows_reloaded':member_n,'member_manifest_sha256':member_sha,'audit_sqlite_local_path':str(dbp),'annotation_rows_rejoined':ann_n,'annotation_sha256':raw_sha,'annotation_join_status_counts':counts,'independent_full_sha_sample_n':len(sample_results),'independent_full_sha_sample_pass':sum(x['pass'] for x in sample_results),'sample':sample_results,'join_mismatch_count':len(mismatch),'elapsed_seconds':round(time.time()-start,3),'pass':not mismatch and len(sample_results)==32 and ann_n==EXPECTED_ANNOTATIONS}
 path=RUN/'independent-audit.json'; path.write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report,indent=2))
 if not report['pass']: raise SystemExit(2)
if __name__=='__main__': main()
