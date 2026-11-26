from concurrent.futures import ThreadPoolExecutor
import json, os
from pathlib import Path
import subprocess,time
source=Path('/mnt/h100t-30t/users/wzc/models/qwen3.5-9b-c2022362')
base=Path('/root/nfsdata/teams/scinetics/models/base')
stage=base/'.incoming-qwen3.5-9b-c2022362-20261120'
final=base/'qwen3.5-9b-c2022362'
assert source.is_dir() and (source/'stage-manifest.json').is_file()
assert Path('/root/nfsdata').is_mount() and not stage.exists() and not final.exists()
base.mkdir(parents=True,exist_ok=True)
stage.mkdir(mode=0o700)
files=[p for p in source.iterdir() if p.is_file()]
lanes=[([],0) for _ in range(4)]
for path in sorted(files,key=lambda p:-p.stat().st_size):
 i=min(range(4),key=lambda i:lanes[i][1]);lanes[i][0].append(path.name);lanes[i]=(lanes[i][0],lanes[i][1]+path.stat().st_size)
def copy(i):
 names,planned=lanes[i]
 run=subprocess.run(['rsync','-rlt','--whole-file','--fsync','--partial','--files-from=-',str(source)+'/',str(stage)+'/'],input=''.join(n+'\n' for n in names),capture_output=True,text=True,timeout=300)
 return dict(lane=i,files=len(names),bytes_planned=planned,exit=run.returncode,stderr=run.stderr[-250:])
start=time.time()
with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(copy,range(4)))
if any(r['exit'] for r in rows):raise RuntimeError(str(rows))
assert json.loads((stage/'stage-manifest.json').read_text())
assert (stage/'model.safetensors.index.json').is_file()
stage.rename(final)
print(json.dumps(dict(source=str(source),target=str(final),source_files=len(files),source_bytes=sum(p.stat().st_size for p in files),seconds=time.time()-start,lanes=rows,manifest_readable=True,published_at=time.time())))
