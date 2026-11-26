#!/usr/bin/env python3
import glob,json,hashlib,os,time
from pathlib import Path
ROOTS=[Path('/nas/nas2/jiaxianyan/RSI-BioMatrix-afdb-raw-v1/objects'),Path('/nas/nas3/jiaxianyan/RSI-BioMatrix-afdb-raw-v1/objects'),Path('/nas/nas4/jiaxianyan/RSI-BioMatrix-afdb-raw-v1/objects')]
EXPECTED_N=1520;EXPECTED_B=74236965376
out=Path('/nas/nas1/shared/wzc-afdb-raw-tar-integrity-20261023');out.mkdir(parents=True,exist_ok=True)
files=[];seen=set()
for root in ROOTS:
 for mp in sorted(root.glob('*/*/download.json')):
  d=json.loads(mp.read_text());tar=mp.with_name('source.tar');st=tar.stat()
  if d.get('complete') is not True or not d.get('sha256'):raise RuntimeError(f'bad declaration {mp}')
  if st.st_size!=int(d['bytes']) or st.st_size!=int(d['source']['size']):raise RuntimeError(f'size mismatch {tar}')
  rel=str(tar)
  if rel in seen:raise RuntimeError('duplicate path '+rel)
  seen.add(rel);files.append({'source_tar':rel,'download_json':str(mp),'size_bytes':st.st_size,'mtime_ns':st.st_mtime_ns,'declared_sha256':d['sha256'],'upstream_source_name':d['source'].get('name'),'upstream_generation':d['source'].get('generation')})
assert len(files)==EXPECTED_N and sum(x['size_bytes'] for x in files)==EXPECTED_B
body={'schema':'afdb-raw-source-tar-sha256-manifest-v1','captured_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'roots':[str(x) for x in ROOTS],'file_count':len(files),'bytes_total':sum(x['size_bytes'] for x in files),'files':files}
body['manifest_sha256']=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(',',':')).encode()).hexdigest()
p=out/'source-manifest-v1.json';p.write_text(json.dumps(body,indent=2)+'\n');print(p,body['manifest_sha256'],body['file_count'],body['bytes_total'])
