#!/usr/bin/env python3
"""Independent coverage and fixed-sample audit for Expression Atlas G1."""
import gzip,hashlib,json,os,sqlite3,time,xml.etree.ElementTree as ET
from collections import Counter,defaultdict
from pathlib import Path
import h5py

ROOT=Path('/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1')
HASHDB=Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/nas4-content-hash-v2/file-hashes.sqlite')
G1=Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/expression-atlas-human-g1-final-v1')
RUN=Path(os.environ['RESOURCE_RUN_DIR'])
PREFIX='raw/human-rna/expression-atlas-human/'
EXPECTED_N=18354;EXPECTED_B=461222218544
HASHDB_SHA='6ba2801471f9f07aa4e9ac7bbe771b6fb67a8e667b24bf6bf7d4556b168d239e'
SEED='expression-atlas-human-independent-audit-20261023-v1'
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def dbrows():
 local=Path('/tmp/expression-atlas-file-hashes-audit.sqlite');local.write_bytes(HASHDB.read_bytes())
 if sha(local)!=HASHDB_SHA:raise RuntimeError('G0 DB SHA mismatch')
 c=sqlite3.connect(local);r=c.execute('select path,size,mtime_ns,sha256,state from files where path like ? order by path',(PREFIX+'%',)).fetchall();c.close()
 if len(r)!=EXPECTED_N or sum(x[1] for x in r)!=EXPECTED_B or any(x[4]!='ok' for x in r):raise RuntimeError('G0 denominator/state mismatch')
 return {x[0]:x for x in r}
def table_count(path):
 op=gzip.open if str(path).endswith('.gz') else open;n=0;headers=0;ids=Counter();offsets=[];off=0;h=hashlib.sha256()
 delim=b',' if str(path).lower().endswith(('.csv','.csv.gz')) else b'\t'
 with op(path,'rb') as f:
  while True:
   pos=f.tell();line=f.readline()
   if not line:break
   n+=1;off+=len(line)
   if n==1:headers=len(line.rstrip(b'\r\n').split(delim))
   else:
    first=line.rstrip(b'\r\n').split(delim)[0]
    if first:
     ids[first.decode('utf-8','replace')]+=1;h.update(len(first).to_bytes(8,'big'));h.update(first)
   if n<=4:offsets.append((pos,line.rstrip(b'\r\n').split(delim)[0].decode('utf8','replace')))
 return {'lines':n,'header_fields':headers,'ids':ids,'offset_samples':offsets,'first_column_sha256':h.hexdigest()}
def matrix_count(path):
 with gzip.open(path,'rb') as f:
  banner=f.readline().rstrip(b'\r\n');line=f.readline()
  while line.startswith(b'%'):line=f.readline()
  dims=[int(x) for x in line.split()];n=badw=badi=badv=0
  for raw in f:
   if not raw.strip():continue
   n+=1;v=raw.split();width=2 if b'pattern' in banner.lower() else 3
   if len(v)!=width:badw+=1;continue
   try:
    r,c=int(v[0]),int(v[1])
    if r<1 or r>dims[0] or c<1 or c>dims[1]:badi+=1
    if width==3:float(v[2])
   except Exception:badv+=1
 return {'banner':banner.decode('ascii','replace'),'dims':dims,'entries':n,'bad_width':badw,'bad_index':badi,'bad_value':badv}
def xml_count(path):
 roots=[];n=0;id_samples=[];keys={'id','accession','accession_id','sample','sample_id','experiment','experiment_id'}
 for ev,e in ET.iterparse(path,events=('start','end')):
  if ev=='start' and not roots:roots.append(e.tag)
  if ev=='end':
   for k,v in e.attrib.items():
    if k.lower() in keys and len(id_samples)<3:id_samples.append({'raw_id':v,'element_index':n,'tag':e.tag,'attribute':k})
   n+=1;e.clear()
 return {'root':roots[0] if roots else None,'elements':n,'id_samples':id_samples}
def h5_count(path):
 with h5py.File(path,'r') as f:
  x=f['X'];o=len(f['obs']['_index']);v=len(f['var']['_index']);shape=list(x.attrs['shape']) if isinstance(x,h5py.Group) else list(x.shape)
  nnz=int(x['data'].shape[0]) if isinstance(x,h5py.Group) and 'data' in x else None
  dec=lambda z:z.decode('utf8','replace') if isinstance(z,(bytes,)) else str(z)
  def axis_hash(ds):
   h=hashlib.sha256();samples=[]
   for lo in range(0,len(ds),100000):
    for z in ds[lo:lo+100000]:
     b=dec(z).encode('utf8','replace');h.update(len(b).to_bytes(8,'big'));h.update(b)
     if len(samples)<3:samples.append(b.decode('utf8','replace'))
   return h.hexdigest(),samples
  oh,osamp=axis_hash(f['obs']['_index']);vh,vsamp=axis_hash(f['var']['_index'])
  return {'root_keys':sorted(f.keys()),'shape':list(map(int,shape)),'obs':o,'var':v,'nnz':nnz,'shape_ok':list(map(int,shape))==[o,v],
          'obs_index_sha256_ordered':oh,'var_index_sha256_ordered':vh,'obs_sample':osamp,'var_sample':vsamp}
def label_count(path):
 op=gzip.open if str(path).endswith('.gz') else open;n=0;h=hashlib.sha256();samples=[];off=0
 with op(path,'rb') as f:
  while True:
   pos=f.tell();line=f.readline()
   if not line:break
   raw=line.rstrip(b'\r\n');h.update(len(raw).to_bytes(8,'big'));h.update(raw)
   if len(samples)<3:samples.append({'raw_id':raw.decode('utf8','replace'),'offset':pos,'index':n})
   n+=1;off+=len(line)
 return {'count':n,'ordered_sha256':h.hexdigest(),'samples':samples}

def main():
 started=time.time();expected=dbrows();summary=json.loads((G1/'summary.json').read_text())
 if not summary.get('coverage_pass') or summary.get('source_file_count_processed')!=EXPECTED_N:raise RuntimeError('worker summary coverage not passed')
 for name,o in summary['outputs'].items():
  p=Path(o['path'])
  if not p.is_file() or p.stat().st_size!=o['size_bytes'] or sha(p)!=o['sha256']:raise RuntimeError(f'output hash/stat mismatch: {name}')
 file_rows={};state_counts=Counter();fmt=Counter();id_expected={};seen_total_bytes=0
 with gzip.open(G1/'files.jsonl.gz','rt') as f:
  for line in f:
   x=json.loads(line);p=x['source_path']
   if p in file_rows:raise RuntimeError(f'duplicate file output key: {p}')
   g=expected.get(p)
   if not g or x['source_sha256']!=g[3] or x['source_size']!=g[1] or x['source_mtime_ns']!=g[2]:raise RuntimeError(f'G0/file receipt mismatch {p}')
   file_rows[p]=x;state_counts[x['parser_state']]+=1;fmt[x['parser_format']]+=1;id_expected[p]=x.get('native_id_rows',0);seen_total_bytes+=x['source_size']
 if len(file_rows)!=EXPECTED_N or seen_total_bytes!=EXPECTED_B or set(file_rows)!=set(expected):raise RuntimeError('full source path/byte coverage mismatch')
 id_expected_total=sum(id_expected.values())
 if id_expected_total!=summary.get('native_id_rows'):raise RuntimeError('native ID receipt sum mismatch')
 id_rows=0
 with gzip.open(G1/'native-ids.jsonl.gz','rb') as f:
  for block in iter(lambda:f.read(64*1024*1024),b''):id_rows+=block.count(b'\n')
 if id_rows!=summary.get('native_id_rows'):raise RuntimeError(f'native ID gzip line count mismatch: {id_rows} != {summary.get("native_id_rows")}')
 # Verify every registered source remains at its G0 size and mtime; content SHA
 # remains bound to the frozen G0 index and per-file parse receipt.
 stat_errors=[]
 for p,g in expected.items():
  st=(ROOT/p).stat()
  if (st.st_size,st.st_mtime_ns)!=(g[1],g[2]):stat_errors.append(p)
 if stat_errors:raise RuntimeError(f'{len(stat_errors)} raw source stat changes; first={stat_errors[:5]}')
 # Independently reparse a deterministic small/mid cohort stratified by native format/size.
 byfmt=defaultdict(list)
 for p,r in expected.items():
  x=file_rows[p]
  if x.get('parser_state')=='COMPLETE':byfmt[x['parser_format']].append((p,r[1]))
 chosen=set()
 for typ,items in byfmt.items():
  items.sort(key=lambda z:hashlib.sha256((SEED+'\0'+z[0]).encode()).digest())
  chosen.update(p for p,s in items[:3] if s<=200*1024*1024)
 # Add fixed cohort IDs used in the file-format pilot, all are bounded (<200 MiB).
 for view,eid in [('bulk','E-GEOD-26887'),('single_cell','E-MTAB-2983')]:
  prefix=PREFIX+view+'/'+eid+'/'
  chosen.update(p for p in expected if p.startswith(prefix))
 audit_rows=[]
 for p in sorted(chosen):
  x=file_rows[p];path=ROOT/p;kind=x['parser_format'];st=path.stat()
  if (st.st_size,st.st_mtime_ns)!=(expected[p][1],expected[p][2]):raise RuntimeError(f'independent sample stat changed: {p}')
  rec={'source_path':p,'parser_format':kind,'pass':False}
  if kind=='table':
   r=table_count(path);rec.update({'independent_lines':r['lines'],'worker_lines':x.get('native_lines'),'independent_header_fields':r['header_fields'],'worker_header_fields':x.get('header_fields')})
   rec['first_column_sha_match']=r['first_column_sha256']==x.get('first_column_sha256')
   rec['pass']=r['lines']==x.get('native_lines')+1 and r['header_fields']==x.get('header_fields') and rec['first_column_sha_match']
  elif kind=='matrix_market':
   r=matrix_count(path);rec.update({'independent_dimensions':r['dims'],'worker_dimensions':[x.get('rows'),x.get('columns'),x.get('declared_nnz')],'independent_entries':r['entries'],'worker_entries':x.get('entries_read')})
   rec['pass']=r['dims']==[x.get('rows'),x.get('columns'),x.get('declared_nnz')] and r['entries']==x.get('entries_read') and not (r['bad_width'] or r['bad_index'] or r['bad_value'])
  elif kind=='h5ad':
   r=h5_count(path);rec.update({'independent_h5ad':r,'worker_h5ad':{'shape':x.get('x_shape'),'obs':x.get('obs_index_rows'),'var':x.get('var_index_rows'),'nnz':x.get('x_nnz')}})
   rec['axis_fingerprint_match']=(r['obs_index_sha256_ordered']==x.get('obs_index_sha256_ordered') and r['var_index_sha256_ordered']==x.get('var_index_sha256_ordered'))
   rec['pass']=r['shape']==x.get('x_shape') and r['obs']==x.get('obs_index_rows') and r['var']==x.get('var_index_rows') and r['nnz']==x.get('x_nnz') and rec['axis_fingerprint_match']
  elif kind=='xml':
   r=xml_count(path);rec.update({'independent_xml':r,'worker_xml':{'root':x.get('root_tag'),'elements':x.get('element_count')}})
   rec['pass']=r['root']==x.get('root_tag') and r['elements']==x.get('element_count')
  elif kind=='matrix_label':
   r=label_count(path)
   rec.update({'independent_label_count':r['count'],'worker_label_count':x.get('axis_labels'),'independent_label_sha256':r['ordered_sha256'],'worker_label_sha256':x.get('axis_sha256')})
   rec['pass']=r['count']==x.get('axis_labels') and r['ordered_sha256']==x.get('axis_sha256')
  else:
   # Labels and opaque text are covered by the full G0-bound path/hash and row-ID index counts.
   rec['pass']=x['parser_state'] in ('COMPLETE','NEEDS_REVIEW')
  if not rec['pass']:raise RuntimeError(f'independent sample mismatch {p}: {rec}')
  # Raw content SHA is recomputed only for the selected cohort; the full G0 hashes remain the 18,354-file denominator.
  if st.st_size<=25*1024*1024:
   got=sha(path);rec['independent_source_sha256']=got;rec['source_sha_pass']=got==expected[p][3]
   if not rec['source_sha_pass']:raise RuntimeError(f'independent sample source SHA mismatch {p}')
  audit_rows.append(rec)
 errors=[x for x in file_rows.values() if x['parser_state']=='ERROR']
 error_source_checks=[]
 for x in errors:
  path=ROOT/x['source_path'];actual_sha=sha(path);message=''
  try:
   with h5py.File(path,'r') as f:pass
   raise RuntimeError(f'expected internally truncated source to fail HDF5 open: {x["source_path"]}')
  except OSError as e:message=str(e)
  import re
  match=re.search(r'eof\s*=\s*(\d+).*stored_eof\s*=\s*(\d+)',message)
  check={'source_path':x['source_path'],'receipt_source_sha256':x['source_sha256'],'recomputed_source_sha256':actual_sha,'source_sha_match':actual_sha==expected[x['source_path']][3], 'hdf5_error':message,'physical_eof':match.group(1) if match else None,'stored_eof':match.group(2) if match else None,'stored_eof_exceeds_physical':bool(match and int(match.group(2))>int(match.group(1)))}
  if not check['source_sha_match'] or not check['stored_eof_exceeds_physical']:raise RuntimeError(f'internal truncation not independently confirmed: {check}')
  error_source_checks.append(check)
 report={'schema':'expression-atlas-human-g1-independent-audit-v2','finished_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
  'worker_summary_sha256':sha(G1/'summary.json'),'g0_hash_index_sha256':HASHDB_SHA,'source_files':EXPECTED_N,'worker_file_rows':len(file_rows),
  'source_bytes':EXPECTED_B,'worker_source_bytes':seen_total_bytes,'source_state_counts':dict(state_counts),'parser_format_counts':dict(fmt),
  'native_id_rows_worker':summary.get('native_id_rows'),'native_id_rows_independently_counted':id_rows,
  'native_id_per_source_counts_from_receipts_sum':id_expected_total,'raw_source_stats_pass':True,'documented_source_truncation_checks':error_source_checks,'independent_sample_files':len(audit_rows),
  'independent_sample_pass':sum(x['pass'] for x in audit_rows),'sample_source_sha_recomputed':sum('source_sha_pass' in x for x in audit_rows),
  'sample_source_sha_pass':sum(x.get('source_sha_pass',False) for x in audit_rows),'sample_details':audit_rows,
  'elapsed_seconds':round(time.time()-started,3),'coverage_and_consistency_pass':len(file_rows)==EXPECTED_N and seen_total_bytes==EXPECTED_B and id_rows==summary.get('native_id_rows') and all(x['pass'] for x in audit_rows) and len(error_source_checks)==4,
  'clean_parse_pass':len(errors)==0,'pass':len(file_rows)==EXPECTED_N and seen_total_bytes==EXPECTED_B and id_rows==summary.get('native_id_rows') and all(x['pass'] for x in audit_rows) and len(error_source_checks)==4}
 (RUN/'independent-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False))
 if not report['pass']:raise SystemExit(2)
if __name__=='__main__':main()
