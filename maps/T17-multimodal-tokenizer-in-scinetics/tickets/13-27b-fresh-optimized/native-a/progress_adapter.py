import datetime,json,subprocess,time
from pathlib import Path
p=Path(__file__).parent;data=p.parents[2].parent/'T51-sft-eval-l4-delivery-20261117/tickets/10-original-qwen-reencode/first-batch.json'
def read(path):
 try:return json.loads(path.read_text())
 except (FileNotFoundError,json.JSONDecodeError):return None
cpu=read(p.parent/'native-cpu/result.json');first=read(data);consumer=read(data.parent/'consumer-first-batch.json');ready=read(p/'owner-ready.json');allocation=read(p/'allocation.json');launched=read(p/'launch-receipts.json');progress={'native_cpu_fixture_tests_passed':cpu['fixture_tests'] if cpu and cpu.get('passed') else 0,'data_first_batch_delivered':int(first is not None),'native_optimizer_updates':0,'native_input_tokens':0,'native_supervised_tokens':0,'consumer_gate_accepted':int(bool(consumer and consumer.get('accepted'))),'smoke_owner_ready_issued':int(ready is not None),'smoke_allocation_issued':int(allocation is not None),'smoke_launch_nodes':sum(int(v.get('rc')==0 and v.get('stdout','').strip().isdigit()) for v in (launched or []))}
observed=[(p/'execution-contract.json').stat().st_mtime];out={'run_id':'t17-13-27b-native-a-20261118-r1','state':'starting','completed':False,'accepted':False,'resources_released':True,'gpu_allocated':0,'progress':progress,'waiting_on':['CPU fixture lease/result' if not cpu else None,'DATA original first-batch' if not first else 'consumer gate + explicit phase membership'],'data_source':str(data),'worker':'/root/fresh27b_optimized','scope':'A h03-h06 native32 ZeRO2; no B/C task control; no GPU while waiting'}
if cpu:observed.append(cpu['time'])
if first:observed.append(data.stat().st_mtime)
if consumer:observed.append(consumer['checked_at'])
if ready:observed.append(datetime.datetime.fromisoformat(ready['ready_at'].replace('Z','+00:00')).timestamp())
if allocation:observed.append(datetime.datetime.fromisoformat(allocation['issued_at'].replace('Z','+00:00')).timestamp())
if launched:observed.extend(v['time'] for v in launched)
out['waiting_on']=['RESOURCE fresh32 allocation' if ready and not allocation else '32node launch/actual optimizer progress' if allocation else 'smoke owner-ready preparation']
out['consumer_gate']=consumer
out['smoke_owner_ready']=ready
if (p/'launch-receipts.json').exists():
 code="""import json,time
from pathlib import Path
r=Path('/mnt/h100t-30t/users/wzc/runs/t17-13-27b-native-a-20261118-r1');out={'nodes':{},'updates':[],'time':time.time()}
for h in ['h03','h04','h05','h06']:
 out['nodes'][h]={}
 for key in ['status','exit-evidence']:
  f=r/h/(key+'.json')
  if f.exists():out['nodes'][h][key]=json.loads(f.read_text())
f=r/'update-metrics.jsonl'
if f.exists():out['updates']=[json.loads(s) for s in f.read_text().splitlines()]
f=r/'sft-progress.json'
if f.exists():out['optimizer']=json.loads(f.read_text())
out['complete']=(r/'sft-complete.json').exists();out['failures']=[str(f) for f in r.glob('FAILED-*.json')]
print(json.dumps(out))
"""
 r=subprocess.run(['ssh','-o','BatchMode=yes','-o','ConnectTimeout=5','h03','python3 -'],input=code,text=True,capture_output=True,timeout=15);assert r.returncode==0,r.stderr
 live=json.loads(r.stdout);out['native']=live;out['gpu_allocated']=32;out['resources_released']=all('exit-evidence' in v for v in live['nodes'].values());progress['native_optimizer_updates']=len(live['updates']);progress['native_input_tokens']=sum(x['input_tokens'] for x in live['updates']);progress['native_supervised_tokens']=sum(x['shift_targets'] for x in live['updates']);observed.extend(x['time'] for x in live['updates'])
 out['state']='failed' if live['failures'] else 'completed' if live['complete'] and out['resources_released'] else 'running';out['completed']=out['state']=='completed';out['accepted']=out['completed'];out['waiting_on']=[]
out['observed_at']=datetime.datetime.fromtimestamp(max(observed),datetime.timezone.utc).isoformat();print(json.dumps(out))
