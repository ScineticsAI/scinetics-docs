import concurrent.futures,fcntl,json,shlex,subprocess,time
from pathlib import Path
P=Path(__file__).parent;ROOT='/mnt/h100t-30t/users/wzc/runs/t17-13-27b-native-a-20261118-r1'
lock=(P/'intent.lock').open('a+');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
c=json.loads((P/'config.json').read_text());assert c['ready_to_launch'] and c['phase_manifest_accepted']
a=json.loads((P/'allocation.json').read_text());assert a.get('approved',a.get('status') in ['allocated_pending_owner_start','allocated_pending_owner_acceptance','allocated']) and a['unique_intent_id']=='t17-13-native-a32-20261118-r1';assert time.time()<__import__('datetime').datetime.fromisoformat(a['start_by']).timestamp()
assert [v['node'] for v in a['placements']]==['h03','h04','h05','h06'];assert not (P/'launch-attempt.json').exists()
clock=json.loads((P.parent/'clock.json').read_text());assert clock['deadline']==1795025224.7978356 and time.time()<clock['deadline']-1800
phase={'start':time.time(),'deadline':min(time.time()+2400,clock['deadline']),'original_deadline':clock['deadline'],'allocation_id':a['allocation_id']}
assert not (P/'phase-clock.json').exists(),'never reset smoke clock on retry'
(P/'phase-clock.json').write_text(json.dumps(phase,indent=2))
(P/'original-clock.json').write_text(json.dumps(clock,indent=2));subprocess.run(['scp','-q',str(P/'allocation.json'),str(P/'original-clock.json'),str(P/'phase-clock.json'),str(P/'config.json'),'h03:'+ROOT+'/packet/'],check=True)
with (P/'launch-attempt.json').open('x') as f:json.dump({'time':time.time(),'original_clock':clock,'allocation_id':a['allocation_id']},f,indent=2)
def launch(item):
 rank,n=item;assert n['gpu_indices']==list(range(8)) and len(n['cpu_affinity'])==16
 command=['python3',ROOT+'/packet/node_run.py','--host',n['node'],'--rank',str(rank),'--cpus',','.join(map(str,n['cpu_affinity']))]
 shell='nohup '+shlex.join(command)+' > '+shlex.quote(ROOT+'/'+n['node']+'-owner.log')+' 2>&1 < /dev/null & echo $!'
 r=subprocess.run(['ssh','-o','BatchMode=yes','-o','ConnectTimeout=8',n['node'],shell],capture_output=True,text=True,timeout=20);return {'host':n['node'],'rc':r.returncode,'stdout':r.stdout,'stderr':r.stderr,'time':time.time()}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(launch,enumerate(a['placements'])))
(P/'launch-receipts.json').write_text(json.dumps(rows,indent=2));assert all(x['rc']==0 and x['stdout'].strip().isdigit() for x in rows);print(json.dumps(rows,indent=2),flush=True)
