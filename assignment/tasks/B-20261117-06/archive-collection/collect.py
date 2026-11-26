"""Archive DNA submission reports only; preserve paths, versions and timestamps."""
import io,json,os,re,shutil,subprocess,sys,tarfile,time,zipfile
from pathlib import Path
from datetime import datetime,timezone

REMOTE=r'''
import io,json,os,re,sys,tarfile
from pathlib import Path
from datetime import datetime,timezone
work=Path('/nas/nas8/users/dzh/work')
roots=[p for p in sorted(work.iterdir()) if p.is_dir() and not p.is_symlink() and p.name not in {'models','shared-data'}]
roots+=[Path('/nas/nas8/users/dzh/.local/state/cluster-resource-executor/runs')]
exclude={'.git','.venv','venv','__pycache__','node_modules','.cache','site-packages'}
pattern=re.compile(r'manifest|validation|verification|metrics|progress|summary|report|result|coverage|inventory|receipt|status|counts|stats|disposition|sample|function|link|recipe|config|acceptance|comparison|task|plan|probe|request|pass|fail|handoff',re.I)
def wanted(p):
 suffix=p.suffix.lower()
 return suffix in {'.md','.rst','.log'} or (suffix in {'.json','.csv','.txt'} and bool(pattern.search(p.name))) or (suffix=='.jsonl' and ('family-tags' in p.name or 'sample-replay' in p.name))
files=[];errors=[];links=[]
started=datetime.now(timezone.utc).isoformat()
with tarfile.open(fileobj=sys.stdout.buffer,mode='w|')as tar:
 for root in roots:
  if not root.exists():errors.append({'path':str(root),'error':'missing root'});continue
  def walk_error(e):errors.append({'path':str(e.filename),'error':str(e)})
  for base,dirs,names in os.walk(root,followlinks=False,onerror=walk_error):
   keep=[]
   for d in sorted(dirs):
    p=Path(base)/d
    if d in exclude:continue
    if p.is_symlink():links.append({'path':str(p),'target':os.readlink(p)});continue
    keep.append(d)
   dirs[:]=keep
   for name in sorted(names):
    p=Path(base)/name
    if not wanted(p):continue
    try:
     st=p.stat();data=p.read_bytes();arc='dzh/'+str(p.relative_to('/nas/nas8/users/dzh'))
     ti=tarfile.TarInfo(arc);ti.size=len(data);ti.mtime=st.st_mtime;tar.addfile(ti,io.BytesIO(data))
     files.append({'original_path':str(p),'archive_path':arc,'bytes':len(data),'source_mtime_ns':st.st_mtime_ns})
    except Exception as e:errors.append({'path':str(p),'error':str(e)})
 m={'status':'COMPLETE'if not errors else'PARTIAL','collected_at':started,'roots':[str(x)for x in roots],'files':files,'errors':errors,'directory_links':links,'selection':'All Markdown/RST and logs; named report/manifest/validation/metrics/coverage/inventory/receipt/configuration JSON/CSV/TXT and report annotations; training payloads/models/code excluded. Links are recorded without walking shared data.','report_files':len(files),'bytes':sum(x['bytes']for x in files)}
 data=json.dumps(m,ensure_ascii=False,indent=2).encode();ti=tarfile.TarInfo('_archive/collection.json');ti.size=len(data);tar.addfile(ti,io.BytesIO(data))
'''

def main():
 out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
 command=['sudo','-n','-u','dzh','python3','-c',REMOTE]
 proc=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 tmp=out/'dna-reports.zip.partial';manifest=None
 try:
  with tarfile.open(fileobj=proc.stdout,mode='r|')as incoming,zipfile.ZipFile(tmp,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as archive:
   for member in incoming:
    path=Path(member.name)
    if member.name.startswith('/')or'..'in path.parts:raise RuntimeError('invalid archive path')
    source=incoming.extractfile(member)
    if member.name=='_archive/collection.json':
     data=source.read();manifest=json.loads(data);archive.writestr(member.name,data)
    else:
     info=zipfile.ZipInfo(member.name,date_time=time.gmtime(max(member.mtime,315532800))[:6]);info.compress_type=zipfile.ZIP_DEFLATED
     with archive.open(info,'w')as dest:shutil.copyfileobj(source,dest)
  err=proc.stderr.read().decode();rc=proc.wait()
  if rc:raise RuntimeError(err)
  if manifest is None:raise RuntimeError('collector did not return manifest')
 except BaseException:
  if proc.poll()is None:proc.terminate();proc.wait()
  raise
 tmp.rename(out/'dna-reports.zip')
 manifest['archive']=str(out/'dna-reports.zip');manifest['archive_bytes']=(out/'dna-reports.zip').stat().st_size
 earlier=[]
 for source in ['/nas/nas8/users/wzc/dzh-stage1-review.zip','/nas/nas8/users/wzc/dzh-stage1-README.md']:
  p=Path(source);dest=out/('earlier-'+p.name);shutil.copy2(p,dest);earlier.append({'original_path':source,'archive_path':str(dest),'bytes':dest.stat().st_size})
 manifest['earlier_submissions']=earlier
 (out/'collection.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
 (Path(os.environ['RESOURCE_RUN_DIR'])/'metrics.json').write_text(json.dumps({'completed':manifest['report_files'],'unit':'report files','bytes':manifest['bytes'],'errors':len(manifest['errors'])}))
 print(json.dumps({k:v for k,v in manifest.items()if k not in ['files','directory_links']},ensure_ascii=False),flush=True)
 if manifest['errors']:raise SystemExit(2)
if __name__=='__main__':main()
