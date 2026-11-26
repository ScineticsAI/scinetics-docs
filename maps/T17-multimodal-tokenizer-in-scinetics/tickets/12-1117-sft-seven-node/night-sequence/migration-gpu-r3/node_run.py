"""Future allocation required. Same supervisor with consistent phase/save timing."""
from phase_budget import phase_window
import argparse,fcntl,json,os,signal,socket,subprocess,time
from pathlib import Path
ROOT=Path('/mnt/h100t-30t/users/wzc/runs/t17-48rank-native-gate-20261118-r2401')
PYTHON='/mnt/h100t-30t/users/wzc/envs/adt-rl/bin/python'
def write(path,obj):
 tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(obj,indent=2));tmp.replace(path)
def stop(child):
 if child is None:return
 try:os.killpg(child.pid,signal.SIGTERM)
 except ProcessLookupError:return
 try:child.wait(timeout=10)
 except subprocess.TimeoutExpired:pass
 try:os.killpg(child.pid,signal.SIGKILL)
 except ProcessLookupError:pass
 child.wait()
def main():
 p=argparse.ArgumentParser();p.add_argument('--host',required=True);p.add_argument('--rank',type=int,required=True);p.add_argument('--master',required=True);p.add_argument('--cpus',required=True);p.add_argument('--remaining',type=float,required=True);a=p.parse_args()
 assert socket.gethostname()==a.host and 0<=a.rank<6 and 0<a.remaining<=1800
 allocation=json.loads((ROOT/'packet/allocation.json').read_text())
 assert time.time()<__import__('datetime').datetime.fromisoformat(allocation['start_by']).timestamp(),'allocation start gate expired'
 assert time.time()+a.remaining<=allocation['deadline_epoch'],'deadline would extend allocation'
 started=time.monotonic();deadline=started+a.remaining;wall=time.time();cpus=sorted({int(x) for x in a.cpus.split(',')});assert len(cpus)==16
 os.sched_setaffinity(0,cpus);out=ROOT/a.host;out.mkdir(exist_ok=False)
 locks=[];child=None;ok=False;phase="preflight";last_status=0
 def status(state):
  pid=child.pid if child else None;proc=Path("/proc")/str(pid)
  record={"run_id":ROOT.name,"node":a.host,"state":state,"phase":phase,"heartbeat_at":time.time(),"started_at":wall,"pid":pid,"supervisor_pid":os.getpid(),"resources":{"cpus":cpus,"cpu":len(cpus),"gpus":list(range(8)),"ram_gib":768},"deadline":wall+a.remaining}
  if proc.exists():record["process_start_ticks"]=int((proc/"stat").read_text().rsplit(") ",1)[1].split()[19])
  if state!="RUNNING":record["finished_at"]=time.time()
  write(out/"status.json",record)
 def interrupted(*_):raise SystemExit(143)
 signal.signal(signal.SIGTERM,interrupted);signal.signal(signal.SIGINT,interrupted)
 try:
  lease=Path('/tmp')/f'cluster-resource-executor-{os.getuid()}';lease.mkdir(mode=0o700,exist_ok=True)
  assert not lease.is_symlink() and lease.stat().st_uid==os.getuid() and not lease.stat().st_mode&0o077
  with (lease/'allocation.lock').open('a+') as gate:
   fcntl.flock(gate,fcntl.LOCK_EX)
   rows=subprocess.check_output(['nvidia-smi','--query-gpu=index,uuid,memory.used','--format=csv,noheader,nounits'],text=True).strip().splitlines();assert len(rows)==8
   names=[f'cpu-{i}' for i in cpus]
   for row in rows:
    _,uuid,used=[x.strip() for x in row.split(',')];assert int(used)<20,row;names.append(uuid)
   for name in names:
    f=(lease/(name+'.lock')).open('a+');fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(f)
   assert not subprocess.check_output(['nvidia-smi','--query-compute-apps=pid','--format=csv,noheader,nounits'],text=True).strip()
   available=int(next(x.split()[1] for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')))*1024
   assert available>=768*2**30
   assert os.statvfs(ROOT).f_bavail*os.statvfs(ROOT).f_frsize>=1024*2**30
   write(out/'lease.json',{'supervisor_pid':os.getpid(),'host':a.host,'node_rank':a.rank,'cpus':cpus,'gpus':rows,'start_wall':wall,'deadline_wall_estimate':wall+a.remaining,'deadline_monotonic':deadline,'remaining_seconds_at_start':a.remaining})
  env={**os.environ,'CUDA_VISIBLE_DEVICES':'0,1,2,3,4,5,6,7','OMP_NUM_THREADS':'2','MKL_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'2','NUMEXPR_NUM_THREADS':'2','RAYON_NUM_THREADS':'2','TOKENIZERS_PARALLELISM':'false','HF_HUB_OFFLINE':'1','PYTHONPATH':'/mnt/h100t-30t/users/wzc/streaming-fast-20261117/attempt-a2/deps:'+str(ROOT/'env-overlay')+':'+str(ROOT/'source/src'),'FORMAL_ROOT':str(ROOT),'TORCH_NCCL_ASYNC_ERROR_HANDLING':'1','NCCL_DEBUG':'WARN','TORCH_EXTENSIONS_DIR':str(Path('/tmp')/f'scinetics-{os.getuid()}'/ROOT.name/'extensions')}
  for phase,port,script,extra in [('nccl',29861,'nccl_probe.py',[]),('save106',29862,'migration_entry.py',['--config',str(ROOT/'packet/config.json'),'--recipe',str(ROOT/'packet/recipe106.json')]),('resume108',29863,'migration_entry.py',['--config',str(ROOT/'packet/config.json'),'--recipe',str(ROOT/'packet/recipe108.json')])]:
   if phase=='resume108':
    assert json.loads((ROOT/'model/checkpoint-106/trainer_state.json').read_text())['global_step']==106,'save106 incomplete; refuse next phase'
    assert json.loads((ROOT/'model/checkpoint-106/MIGRATION_GATE_SAVED.json').read_text())['step']==106
    assert len([x for x in ROOT.glob('MIGRATION_SAVED-step-106-rank-*.json') if json.loads(x.read_text())['step']==106])==48,'all-rank106 save incomplete'
   phase_deadline,save_by = phase_window(phase,time.monotonic(),deadline)
   command=[PYTHON,'-m','torch.distributed.run','--nnodes=6','--nproc_per_node=8','--rdzv_conf=timeout=180',f'--node_rank={a.rank}',f'--master_addr={a.master}',f'--master_port={port}',str(ROOT/'packet'/script),*extra]
   if phase!='nccl':env.update(MIGRATION_STOP_STEP='106' if phase=='save106' else '108',MIGRATION_SAVE_BY_MONOTONIC=str(save_by))
   with (out/(phase+'.log')).open('x') as log:
    child=subprocess.Popen(command,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
    write(out/(phase+'-launch.json'),{'pid':child.pid,'supervisor_pid':os.getpid(),'time':time.time(),'argv':command,'cpus':cpus})
    while child.poll() is None:
     if time.monotonic()>=phase_deadline:raise TimeoutError('phase deadline; preserving last complete checkpoint')
     if list(ROOT.glob('FAILED-*.json')):raise RuntimeError('peer node failed; stopping own processes')
     if time.monotonic()-last_status>=10:
      status('RUNNING');last_status=time.monotonic()
     time.sleep(2)
    write(out/(phase+'-exit.json'),{'pid':child.pid,'rc':child.returncode,'time':time.time()})
    assert child.returncode==0,phase+' failed'
    stop(child);child=None
  ok=True
 except BaseException as error:
  write(ROOT/f'FAILED-{a.host}.json',{'error':repr(error),'time':time.time(),'supervisor_pid':os.getpid()});raise
 finally:
  stop(child)
  write(out/'cleanup.json',{'success':ok,'time':time.time(),'elapsed':time.monotonic()-started,'deadline_monotonic':deadline,'own_child_pid':child.pid if child else None})
  status('COMPLETED' if ok else 'FAILED')
  for f in locks:f.close()
if __name__=='__main__':main()
