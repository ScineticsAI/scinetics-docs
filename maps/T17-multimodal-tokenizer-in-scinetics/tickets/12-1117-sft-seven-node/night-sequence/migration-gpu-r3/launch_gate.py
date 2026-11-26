"""One authorized seven-node launch after verified9B release; fixed shared deadline."""
import concurrent.futures,fcntl,json,shlex,subprocess,time
from pathlib import Path
P=Path(__file__).resolve().parent
ROOT='/mnt/h100t-30t/users/wzc/runs/t17-48rank-native-gate-20261118-r2401'
DEADLINE=None
lock=(P/'launch27.lock').open('a+');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
assert json.loads((P/'allocation.json').read_text())['approved']
assert not (P/'27b-launch-attempt.json').exists(), 'never duplicate a partly launched run'
assert time.time()<__import__('datetime').datetime.fromisoformat(json.loads((P/'allocation.json').read_text())['start_by']).timestamp()
allocation=json.loads((P/'allocation.json').read_text());nodes=[{'host':n['node'],'cpus':n['cpu_affinity'],'gpus':n['gpu_indices'],'ram_gib':n['ram_gib']} for n in allocation['placements']]
assert [n['host'] for n in nodes]==['h03','h04','h05','h06','h07','h08']
for node in nodes:
 assert node['cpus']==list(range(8))+list(range(64,72))
 assert node['gpus']==list(range(8))
 assert node['ram_gib']>=768
assert allocation['approved'] and float(allocation['max_runtime_seconds'])==1800
python='/mnt/h100t-30t/users/wzc/envs/adt-rl/bin/python'
def check(node):
 command='CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 '+shlex.join(['taskset','-c',','.join(map(str,node['cpus'])),python,ROOT+'/packet/preflight.py'])
 result=subprocess.run(['ssh','-o','BatchMode=yes','-o','ConnectTimeout=8',node['host'],command],capture_output=True,text=True,timeout=100)
 (P/(node['host']+'-27b-preflight.log')).write_text(result.stdout+result.stderr)
 assert result.returncode==0,node['host']+' path preflight failed'
 return {'host':node['host'],'time':time.time(),'rc':0}
cached=json.loads((P/'preflight-cache.json').read_text()) if (P/'preflight-cache.json').exists() else []
if len(cached)==6 and {x['host'] for x in cached}=={x['host'] for x in nodes} and all(x['rc']==0 and 0<=time.time()-x['time']<=180 for x in cached):checks=cached
else:
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:checks=list(pool.map(check,nodes))
assert time.time()<__import__('datetime').datetime.fromisoformat(allocation['start_by']).timestamp()
# CPU preflight precedes the single inclusive launch clock. Never reset on retry.
if (P/'clock.json').exists():
 window=json.loads((P/'clock.json').read_text());started=window['start'];DEADLINE=window['deadline']
else:
 started=time.time();DEADLINE=min(started+1800,__import__('datetime').datetime.fromisoformat(allocation['absolute_cleanup_by']).timestamp())
 window={'start':started,'deadline':DEADLINE,'allocation':allocation['allocation_id']}
 with (P/'clock.json').open('x') as stream:stream.write(json.dumps(window,indent=2))
assert DEADLINE-time.time()>1710,'insufficient original clock; do not reset'
(P/'run-window.json').write_text(json.dumps(window,indent=2))
execution_allocation={**allocation,'start_epoch':started,'deadline_epoch':DEADLINE,'actual_run_id':Path(ROOT).name}
subprocess.run(['ssh','-o','BatchMode=yes',nodes[0]['host'],'cat > '+shlex.quote(ROOT+'/packet/allocation.json')],input=json.dumps(execution_allocation,indent=2),text=True,check=True,timeout=15)
(P/'27b-launch-attempt.json').write_text(json.dumps({'time':time.time(),'deadline':DEADLINE,'allocation':allocation,'preflights':checks},indent=2))
records=[]
for rank,node in enumerate(nodes):
 remaining=DEADLINE-time.time()-2
 command=['python3',ROOT+'/packet/node_run.py','--host',node['host'],'--rank',str(rank),'--master',nodes[0]['host'],'--cpus',','.join(map(str,node['cpus'])),'--remaining',str(remaining)]
 shell='nohup '+shlex.join(command)+' > '+shlex.quote(ROOT+'/'+node['host']+'-owner.log')+' 2>&1 < /dev/null & echo $!'
 result=subprocess.run(['ssh','-o','BatchMode=yes','-o','ConnectTimeout=8',node['host'],shell],capture_output=True,text=True,timeout=15)
 record={'host':node['host'],'rank':rank,'rc':result.returncode,'stdout':result.stdout,'stderr':result.stderr,'time':time.time()};records.append(record)
 (P/'27b-launch-receipts.json').write_text(json.dumps(records,indent=2))
 if result.returncode != 0 or not result.stdout.strip().isdigit():
  failure=json.dumps({'error':'coordinator launch failed','record':record,'time':time.time()})
  cleanup='printf %s '+shlex.quote(failure)+' > '+shlex.quote(ROOT+'/FAILED-coordinator.json')
  subprocess.run(['ssh','-o','BatchMode=yes','-o','ConnectTimeout=8',nodes[0]['host'],cleanup],timeout=20,check=False)
  raise RuntimeError(record)
def collect(node):
 code="""import json,time
from pathlib import Path
r=Path(ROOT);h=HOST;q=r/h/'lease.json'
if not q.exists():
 print(json.dumps({'host':h,'lease':None,'live':False}));raise SystemExit(0)
a=json.loads(q.read_text());proc=Path('/proc')/str(a['supervisor_pid'])
live=proc.exists() and (proc/'stat').read_text().rsplit(') ',1)[1].split()[0]!='Z'
print(json.dumps({'host':h,'lease':a,'live':live,'time':time.time(),'failure':json.loads((r/('FAILED-'+h+'.json')).read_text()) if (r/('FAILED-'+h+'.json')).exists() else None}))
""".replace('ROOT',repr(ROOT)).replace('HOST',repr(node['host']))
 result=subprocess.run(['ssh','-o','BatchMode=yes','-o','ConnectTimeout=5',node['host'],'python3 -'],input=code,text=True,capture_output=True,timeout=10)
 assert result.returncode==0,result.stderr
 return json.loads(result.stdout)
until=time.time()+35
while True:
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:live=list(pool.map(collect,nodes))
 (P/'27b-start.json').write_text(json.dumps({'time':time.time(),'deadline':DEADLINE,'nodes':live},indent=2))
 if all(x['live'] and not x.get('failure') for x in live):break
 if time.time()>until or any(x.get('failure') for x in live):raise RuntimeError('27B node lease/live confirmation failed; inspect27b-start.json')
 time.sleep(3)
print(json.dumps({'launch_receipts':records,'leases_live':live,'deadline':DEADLINE}),flush=True)
