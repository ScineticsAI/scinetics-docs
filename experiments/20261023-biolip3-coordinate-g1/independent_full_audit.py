#!/usr/bin/env python3
"""Independent full BioLiP3 G1 coverage audit plus fixed raw coordinate reparse."""
import gzip,hashlib,json,os,sqlite3,tarfile,time
from collections import Counter,defaultdict
from pathlib import Path
ROOT=Path('/nas/nas5/yjx/scinetics-unified-tokenizer/data/biolip3/raw-20261021/files')
FULL=Path('/nas/nas8/users/wzc/experiments/20261023_biolip3_member_full_v1/full-v1')
G1=Path('/nas/nas8/users/wzc/experiments/20261023_biolip3_coordinate_g1_v1/full-v1')
RUN=Path(os.environ['RESOURCE_RUN_DIR'])
G0A='41adf57abd139e8a169eeb3734ef695c7a2ed8640c08d377e5a7e2468a948ad2'
G0M='b41941922a8b7fbfcde2e51fb4072cc0825cb8d5cb92466a02449000bf00a0ce'
SUFFIXES=('.pdb','.ent','.pdb.gz','.ent.gz')
SAMPLE_SEED='20261023-biolip3-coordinate-g1-finalizer-v1'
class HashReader:
 def __init__(self,p):self.f=open(p,'rb');self.h=hashlib.sha256()
 def read(self,n=-1):
  b=self.f.read(n)
  if b:self.h.update(b)
  return b
 def close(self):self.f.close()
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def parse(fh):
 atom=het=bad=short=models=0;seen=False;chains=defaultdict(lambda:[0,0,set()])
 for raw in fh:
  if raw.startswith(b'MODEL '):models+=1
  rec=raw[:6].strip()
  if rec not in (b'ATOM',b'HETATM'):continue
  ix=0 if rec==b'ATOM' else 1
  if ix==0:atom+=1
  else:het+=1
  line=raw.rstrip(b'\r\n')
  if len(line)<54:short+=1;continue
  try:float(line[30:38]);float(line[38:46]);float(line[46:54])
  except (ValueError,IndexError):bad+=1;continue
  seen=True;cid=line[21:22].decode('ascii','replace').strip() or '_'
  residue=(line[22:27].decode('ascii','replace').strip(),line[17:20].decode('ascii','replace').strip())
  chains[cid][ix]+=1;chains[cid][2].add(residue)
 c=[{'chain':k,'atom_records':v[0],'hetatm_records':v[1],'residues':len(v[2])} for k,v in sorted(chains.items())]
 status='empty_or_no_coordinate_records' if atom+het==0 else ('coordinate_review' if bad or short else 'coordinate_syntax_ok')
 return {'status':status,'atom_records':atom,'hetatm_records':het,'bad_xyz_rows':bad,'short_coordinate_rows':short,'models':models or (1 if seen else 0),'has_numeric_coordinate':seen,'chains':c,'chain_count':len(c),'residue_count':sum(x['residues'] for x in c)}
def parse_member(tar,m):
 fh=tar.extractfile(m)
 if fh is None:raise RuntimeError('extractfile returned None')
 try:
  if m.name.lower().endswith('.gz'):
   with gzip.GzipFile(fileobj=fh,mode='rb') as z:return parse(z)
  return parse(fh)
 finally:fh.close()
def main():
 started=time.time();g0a=sha(FULL/'archives.jsonl.gz');g0m=sha(FULL/'members.jsonl.gz')
 if g0a!=G0A or g0m!=G0M:raise RuntimeError('G0 index SHA mismatch')
 summary=json.loads((G1/'summary.json').read_text())
 if not summary.get('coverage_pass'):raise RuntimeError('G1 summary coverage_pass false')
 # Bind all worker output files to the summary's hashes.
 for item in summary['outputs']:
  p=Path(item['path'])
  if not p.is_file() or p.stat().st_size!=item['size_bytes'] or sha(p)!=item['sha256']:raise RuntimeError(f'output hash/stat mismatch: {p}')
 with gzip.open(FULL/'archives.jsonl.gz','rt') as f: archive_rows={r['archive']:r for r in map(json.loads,f)}
 if len(archive_rows)!=1976:raise RuntimeError('G0 archive denominator mismatch')
 dbp=Path('/tmp/biolip3-g1-finalizer.sqlite')
 if dbp.exists():dbp.unlink()
 db=sqlite3.connect(dbp);db.execute('PRAGMA journal_mode=OFF');db.execute('PRAGMA synchronous=OFF')
 db.execute('CREATE TABLE expected(archive TEXT,name TEXT,size INT,chksum INT,n INT,actual INT DEFAULT 0,PRIMARY KEY(archive,name,size,chksum))')
 expected_n=0; expected_by_archive=Counter()
 with gzip.open(FULL/'members.jsonl.gz','rt') as f:
  batch=[]
  for line in f:
   r=json.loads(line)
   if r['member_type']!='file' or not r['member_name'].lower().endswith(SUFFIXES):continue
   key=(r['archive'],r['member_name'],int(r['size_bytes']),int(r['tar_header_checksum']))
   batch.append((*key,1));expected_n+=1;expected_by_archive[r['archive']]+=1
   if len(batch)>=10000:
    db.executemany('INSERT INTO expected VALUES (?,?,?,?,?,0) ON CONFLICT(archive,name,size,chksum) DO UPDATE SET n=n+1',batch);batch.clear()
  if batch:db.executemany('INSERT INTO expected VALUES (?,?,?,?,?,0) ON CONFLICT(archive,name,size,chksum) DO UPDATE SET n=n+1',batch)
 db.commit()
 if expected_n!=1223117:raise RuntimeError(f'G0 PDB candidate denominator mismatch {expected_n}')
 # Read all eight data shards, exact-key match each output row against G0 and enforce EOF totals.
 archives_seen={}; output_n=0; status_counts=Counter(); output_mismatches=0; sample_output={}
 sample_archives={}
 for cls in ('receptor','ligand'):
  cohort=[r for r in archive_rows.values() if r['class']==cls]
  for r in sorted(cohort,key=lambda x:hashlib.sha256((SAMPLE_SEED+'\0'+x['archive']).encode()).digest())[:16]:sample_archives[r['archive']]=r
 sample_expected=defaultdict(list)
 with gzip.open(FULL/'members.jsonl.gz','rt') as f:
  for line in f:
   r=json.loads(line)
   if r['archive'] in sample_archives and r['member_type']=='file' and r['member_name'].lower().endswith(SUFFIXES):sample_expected[r['archive']].append(r)
 chosen={}
 for name,rows in sample_expected.items():
  for r in sorted(rows,key=lambda x:hashlib.sha256((SAMPLE_SEED+'\0'+name+'\0'+x['member_name']).encode()).digest())[:4]:chosen[(name,r['member_name'],int(r['size_bytes']),int(r['tar_header_checksum']))]=None
 for i in range(summary['worker_count']):
  ap=G1/f'shard-{i:02d}.archives.jsonl';mp=G1/f'shard-{i:02d}.members.jsonl.gz'
  for line in open(ap):
   r=json.loads(line);name=r['archive']
   if name in archives_seen:raise RuntimeError(f'duplicate archive output {name}')
   archives_seen[name]=r
   g=archive_rows.get(name)
   if g is None or r['expected_sha256']!=g['sha256'] or r['expected_size_bytes']!=g['size_bytes'] or r['expected_mtime_ns']!=g['mtime_ns'] or r['observed_sha256']!=g['sha256'] or not r['archive_sha_match'] or not r['size_match'] or not r['mtime_match'] or not r['member_set_match'] or r['archive_error'] is not None or r['archive_status']!='complete':
    raise RuntimeError(f'archive receipt disagreement: {name}')
   if r['expected_pdb_members']!=expected_by_archive[name] or r['observed_pdb_members']!=expected_by_archive[name]:raise RuntimeError(f'archive member denominator mismatch: {name}')
  with gzip.open(mp,'rt') as f:
   for line in f:
    r=json.loads(line);output_n+=1;status_counts[r['status']]+=1
    if not r.get('manifest_member_match'):output_mismatches+=1
    cur=db.execute('UPDATE expected SET actual=actual+1 WHERE archive=? AND name=? AND size=? AND chksum=?',(r['archive'],r['member_name'],int(r['member_size_bytes']),int(r['tar_header_checksum'])))
    if cur.rowcount!=1:output_mismatches+=1
    k=(r['archive'],r['member_name'],int(r['member_size_bytes']),int(r['tar_header_checksum']))
    if k in chosen:sample_output[k]=r
 db.commit()
 missing=db.execute('SELECT COUNT(*) FROM expected WHERE actual!=n').fetchone()[0]
 if len(archives_seen)!=1976 or output_n!=expected_n or missing or output_mismatches:raise RuntimeError(f'full coverage failure archives={len(archives_seen)},output={output_n},expected={expected_n},expected-key-count-mismatch={missing},row-mismatch={output_mismatches}')
 if set(sample_output)!=set(chosen):raise RuntimeError(f'fixed sample output missing rows {len(chosen)-len(sample_output)}')
 # Independent raw reparse of 4 deterministic members per each of 32 fixed archives; hash each entire raw package during that read.
 sample_results=[]; sample_archive_results=[]
 for name,ar in sorted(sample_archives.items()):
  path=ROOT/name;st=path.stat()
  if st.st_size!=ar['size_bytes'] or st.st_mtime_ns!=ar['mtime_ns']:raise RuntimeError(f'sample archive stat mismatch {name}')
  target={k[1:]:k for k in chosen if k[0]==name};seen=Counter();h=HashReader(path)
  with tarfile.open(fileobj=h,mode='r|bz2') as tar:
   for m in tar:
    if not m.isfile() or not m.name.lower().endswith(SUFFIXES):continue
    key=(m.name,int(m.size),int(m.chksum));seen[key]+=1
    if key in target:
     fact=parse_member(tar,m);out=sample_output[target[key]]
     fields=['status','atom_records','hetatm_records','bad_xyz_rows','short_coordinate_rows','models','has_numeric_coordinate','chains','chain_count','residue_count']
     diff=[f for f in fields if fact.get(f)!=out.get(f)]
     sample_results.append({'archive':name,'member_name':m.name,'parsed_status':fact['status'],'field_diff':diff,'pass':not diff and out.get('manifest_member_match')})
  while h.read(8*1024*1024):pass
  got=h.h.hexdigest();h.close(); expected_members=Counter((r['member_name'],int(r['size_bytes']),int(r['tar_header_checksum'])) for r in sample_expected[name])
  if seen!=expected_members:raise RuntimeError(f'independent sample tar/member mismatch: {name}')
  if got!=ar['sha256']:raise RuntimeError(f'independent sample full SHA mismatch: {name}')
  sample_archive_results.append({'archive':name,'pdb_members':sum(seen.values()),'sha256':got,'pass':True})
 if len(sample_results)!=len(chosen) or not all(x['pass'] for x in sample_results):raise RuntimeError('independent coordinate reparse mismatch')
 report={'schema':'biolip3-coordinate-g1-independent-audit-v1','at_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'worker_summary_sha256':sha(G1/'summary.json'),'g0_archive_index_sha256':g0a,'g0_member_index_sha256':g0m,'source_archive_rows':len(archive_rows),'archive_receipts':len(archives_seen),'source_pdb_member_rows':expected_n,'worker_pdb_member_rows':output_n,'status_counts':dict(status_counts),'expected_key_count_diff':missing,'output_row_mismatch_count':output_mismatches,'output_files_hash_verified':len(summary['outputs']),'independent_sample_archives':len(sample_archive_results),'independent_sample_archive_sha_pass':sum(x['pass'] for x in sample_archive_results),'independent_sample_coordinate_members':len(sample_results),'independent_coordinate_reparse_pass':sum(x['pass'] for x in sample_results),'sample_member_facts':sample_results,'elapsed_seconds':round(time.time()-started,3),'pass':len(archive_rows)==len(archives_seen)==1976 and expected_n==output_n==1223117 and missing==0 and output_mismatches==0 and len(sample_archive_results)==32 and len(sample_results)==len(chosen) and all(x['pass'] for x in sample_results)}
 db.close();(RUN/'independent-finalizer.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False))
 if not report['pass']:raise SystemExit(2)
if __name__=='__main__':main()
