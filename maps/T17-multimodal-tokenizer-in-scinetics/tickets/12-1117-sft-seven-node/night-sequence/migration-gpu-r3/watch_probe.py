"""Read-only R074 save/native-resume progress. No recovery launches."""
import datetime,json,time
from pathlib import Path
r=Path('/mnt/h100t-30t/users/wzc/runs/t17-48rank-native-gate-20261118-r2401')
def read(p):
 try:return json.loads(p.read_text())
 except (FileNotFoundError,json.JSONDecodeError):return None
files=list(r.glob('nccl-rank-*.json'))+list(r.glob('MIGRATION_*.json'))
valid=[p for p in files if read(p)]
counts={name:len([p for p in r.glob(pattern) if read(p)]) for name,pattern in [('nccl_ranks','nccl-rank-*.json'),('restored104','MIGRATION_RESTORE-step-104-rank-*.json'),('saved106','MIGRATION_SAVED-step-106-rank-*.json'),('restored106','MIGRATION_RESTORE-step-106-rank-*.json'),('saved108','MIGRATION_SAVED-step-108-rank-*.json')]}
history=[]
try:
 for line in (r/'sft-history.jsonl').read_text().splitlines():
  try:history.append(json.loads(line))
  except json.JSONDecodeError:pass
except FileNotFoundError:pass
perrank=[]
for rank in range(48):
 records={}
 try:
  for line in (r/f'actual-consumption-rank-{rank}.jsonl').read_text().splitlines():
   try:a=json.loads(line);records[a['optimizer_step_before']]=a
   except (json.JSONDecodeError,KeyError):pass
 except FileNotFoundError:pass
 perrank.append(records)
step=104
logged={x['step']:x for x in history if 'step' in x}
while step+1 in logged and all(step in x for x in perrank):step+=1
consumed=[v[s] for v in perrank for s in range(104,step)]
counts.update(optimizer_updates=step-104,input_tokens=sum(x['input_tokens'] for x in consumed),supervised_tokens=sum(x['shift_targets'] for x in consumed))
cleanup=[read(r/f'h{i:02}/cleanup.json') for i in range(3,9)]
failed=[read(p) for p in r.glob('FAILED-*.json')];failed=[x for x in failed if x]
released=all(c is not None for c in cleanup)
complete=step==108 and counts['restored104']==counts['saved106']==counts['restored106']==counts['saved108']==48 and all(c and c['success'] for c in cleanup)
state='completed' if complete else 'failed' if failed or released else 'running' if valid else 'starting'
times=[p.stat().st_mtime for p in valid]
if step>104:times.append(logged[step]['time'])
times += [c['time'] for c in cleanup if c]
lease=[read(r/f'h{i:02}/lease.json') for i in range(3,9)];times += [x['start_wall'] for x in lease if x] if not times else []
observed=max(times) if times else time.time()
print(json.dumps({'run_id':r.name,'state':state,'observed_at':datetime.datetime.fromtimestamp(observed,datetime.timezone.utc).isoformat(),'progress':counts,'completed':complete,'accepted':complete,'resources_released':released,'failures':failed,'optimizer_step':step,'scope':'A native48rank validation only','root':str(r)}))
