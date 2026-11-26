#!/usr/bin/env python3
"""Independent AFDB object-tree versus prior manifest receipts audit."""
from pathlib import Path
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor,as_completed
import gzip,json,hashlib,os,time
ROOTS={}
for n in (2,3,4): ROOTS[f'afdb-original-nas{n}']=Path(f'/nas/nas{n}/jiaxianyan/RSI-BioMatrix-afdb-raw-v1/objects')
for n in (2,3,4): ROOTS[f'afdb-restore-view-nas{n}']=Path(f'/nas/nas{n}/jiaxianyan/RSI-BioMatrix-afdb-restore-encoded-v1/objects')
PRIOR={}
for n in (2,3,4): PRIOR[f'afdb-original-nas{n}']=Path(f'/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/afdb-objects-current-g0-v1/afdb-original-nas{n}.jsonl.gz')
PRIOR['afdb-restore-view-nas2']=Path('/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/afdb-objects-current-g0-v1/afdb-restore-view-nas2.jsonl.gz')
for n in (3,4): PRIOR[f'afdb-restore-view-nas{n}']=Path(f'/nas/nas8/users/wzc/.local/state/cluster-resource-executor/runs/afdb-restore-views-34-g0-v1/afdb-restore-view-nas{n}.jsonl.gz')
OUT=Path(os.environ['RESOURCE_RUN_DIR']); OUT.mkdir(parents=True,exist_ok=True)
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def iter_manifest(root):
 for pfx in root.iterdir():
  if pfx.is_dir():
   for obj in pfx.iterdir():
    m=obj/'download.json'
    if m.is_file():yield m
def verify_manifest(m,name):
 data=json.loads(m.read_text()); tar=m.parent/'source.tar'; exists=tar.is_file(); size=tar.stat().st_size if exists else None
 return {'view':name,'manifest':str(m),'source_tar':str(tar),'exists':exists,'actual_bytes':size,'declared_bytes':data.get('bytes'),'complete':data.get('complete'),'sha256':data.get('sha256'),'source':data.get('source',{})}
def main():
 t=time.time(); per={}; all_rows=[]; errors=[]; sample=[]
 for name,root in ROOTS.items():
  paths=list(iter_manifest(root)); expected={}
  with gzip.open(PRIOR[name],'rt') as f:
   for line in f:
    r=json.loads(line); expected[r['source_tar']]=r
  if len(expected)!=len(paths): errors.append({'view':name,'reason':'manifest_count_mismatch','source':len(paths),'prior':len(expected)})
  out=[]; diffs=[]; bypath={}
  with ThreadPoolExecutor(max_workers=int(os.getenv('RESOURCE_CPU_CORES','4'))) as ex:
   fut={ex.submit(verify_manifest,m,name):m for m in paths}
   for f in as_completed(fut):
    try:
     r=f.result(); out.append(r); bypath[r['source_tar']]=r; old=expected.get(r['source_tar'])
     if old is None: diffs.append({'path':r['source_tar'],'reason':'path_not_in_prior'})
     else:
      oldsha=old.get('sha256'); oldcomplete=old.get('complete'); oldbytes=old.get('actual_bytes',old.get('size_bytes'))
      if oldsha!=r['sha256'] or oldcomplete is not r['complete'] or oldbytes!=r['actual_bytes'] or old.get('declared_bytes')!=r['declared_bytes']:
       diffs.append({'path':r['source_tar'],'reason':'field_mismatch'})
    except Exception as e: diffs.append({'path':str(fut[f]),'reason':'read_error','error':repr(e)})
  extra=set(expected)-set(bypath)
  if extra: diffs.extend({'path':p,'reason':'path_missing_from_live'} for p in sorted(extra)[:100])
  sha_groups=Counter(r['sha256'] for r in out if r.get('sha256'))
  complete=sum(r.get('complete') is True for r in out); missing=sum(not r.get('exists') for r in out); sizebad=sum(r.get('exists') and r.get('actual_bytes')!=r.get('declared_bytes') for r in out)
  selected=sorted(out,key=lambda r:hashlib.sha256((name+'\0'+r['manifest']).encode()).digest())[:4]
  for r in selected:
   got=sha(Path(r['source_tar'])); sample.append({'view':name,'source_tar':r['source_tar'],'expected_sha256':r['sha256'],'actual_sha256':got,'pass':got==r['sha256']})
  per[name]={'manifest_count':len(paths),'prior_rows':len(expected),'complete':complete,'missing_tar':missing,'size_mismatch':sizebad,'declared_bytes_sum':sum(r.get('declared_bytes') or 0 for r in out),'actual_bytes_sum':sum(r.get('actual_bytes') or 0 for r in out),'sha_present':sum(bool(r.get('sha256')) for r in out),'duplicate_sha_groups_within_view':sum(v>1 for v in sha_groups.values()),'prior_mismatch_count':len(diffs),'diff_examples':diffs[:20]}
  errors.extend({'view':name,**d} for d in diffs[:100]); all_rows.extend(out)
 groups=defaultdict(list)
 for r in all_rows:
  if r.get('sha256'):groups[r['sha256']].append((r['view'],r['source_tar'],r['actual_bytes']))
 dup=[v for v in groups.values() if len(v)>1]
 report={'schema':'independent-afdb-object-g0-audit-v1','at_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'views':per,'total_manifest_rows':len(all_rows),'total_actual_bytes':sum(r.get('actual_bytes') or 0 for r in all_rows),'unique_source_tar_paths':len({r['source_tar'] for r in all_rows}),'sha_fields':sum(bool(r.get('sha256')) for r in all_rows),'duplicate_sha_groups_across_views':len(dup),'duplicate_sha_examples':dup[:50],'independent_full_content_sha_sample_n':len(sample),'independent_full_content_sha_sample_pass':sum(x['pass'] for x in sample),'sample':sample,'errors':errors[:200],'elapsed_seconds':round(time.time()-t,2),'pass':not errors and len(all_rows)==107336 and len(sample)==24 and all(x['pass'] for x in sample)}
 (OUT/'independent-afdb-g0-audit.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n'); print(json.dumps(report,indent=2))
 if not report['pass']: raise SystemExit(2)
if __name__=='__main__':main()
