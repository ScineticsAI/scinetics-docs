"""A only: four-node native ZeRO2, original shared deadline, owned cleanup."""
import argparse,fcntl,json,os,resource,signal,socket,subprocess,sys,time
from pathlib import Path
ROOT=Path('/mnt/h100t-30t/users/wzc/runs/t17-13-27b-native-a-20261118-r1');sys.path.insert(0,str(ROOT/'packet'))
from resource_execution import exit_evidence,_process_group_alive

def write(path,value):
 tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(value,indent=2));tmp.replace(path)
def stop(child):
 if child is None:return
 if child.poll() is None:
  child.send_signal(signal.SIGTERM)
  try:child.wait(timeout=20)
  except subprocess.TimeoutExpired:
   try:os.killpg(child.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   child.wait()
 if _process_group_alive(child.pid):
  try:os.killpg(child.pid,signal.SIGKILL)
  except ProcessLookupError:pass

def main():
 p=argparse.ArgumentParser();p.add_argument('--host',required=True);p.add_argument('--rank',type=int,required=True);p.add_argument('--cpus',required=True);a=p.parse_args();assert socket.gethostname()==a.host and a.host in ['h03','h04','h05','h06'] and 0<=a.rank<4
 alloc=json.loads((ROOT/'packet/allocation.json').read_text());clock=json.loads((ROOT/'packet/original-clock.json').read_text());assert alloc.get('approved',alloc.get('status') in ['allocated_pending_owner_start','allocated_pending_owner_acceptance','allocated']) and time.time()<__import__('datetime').datetime.fromisoformat(alloc['start_by']).timestamp();original_deadline=clock['deadline'];assert original_deadline==1795025224.7978356
 phase_clock=json.loads((ROOT/'packet/phase-clock.json').read_text())
 deadline=min(original_deadline,phase_clock['deadline'],__import__('datetime').datetime.fromisoformat(alloc['absolute_cleanup_by']).timestamp() if alloc.get('absolute_cleanup_by') else original_deadline)
 cpus=list(map(int,a.cpus.split(',')));assert len(cpus)==16;os.sched_setaffinity(0,cpus);out=ROOT/a.host;out.mkdir(exist_ok=False);locks=[];child=None;started=time.time();code=1;before=resource.getrusage(resource.RUSAGE_CHILDREN)
 def state(kind):write(out/'status.json',{'run_id':ROOT.name,'node':a.host,'state':kind,'time':time.time(),'started_at':started,'original_deadline':original_deadline,'phase_deadline':deadline,'supervisor_pid':os.getpid(),'child_pid':child.pid if child else None,'resources':{'cpus':cpus,'gpus':list(range(8)),'ram_gib':768}})
 def interrupted(*_):raise SystemExit(143)
 signal.signal(signal.SIGTERM,interrupted);signal.signal(signal.SIGINT,interrupted)
 try:
  base=Path('/tmp')/f'cluster-resource-executor-{os.getuid()}';base.mkdir(mode=0o700,exist_ok=True);assert not base.is_symlink() and base.stat().st_uid==os.getuid() and not base.stat().st_mode&0o077
  with (base/'allocation.lock').open('a+') as gate:
   fcntl.flock(gate,fcntl.LOCK_EX);gpus=subprocess.check_output(['nvidia-smi','--query-gpu=index,uuid,memory.used','--format=csv,noheader,nounits'],text=True).strip().splitlines();assert len(gpus)==8
   names=[f'cpu-{i}' for i in cpus]
   for row in gpus:
    _,uuid,used=[x.strip() for x in row.split(',')];assert int(used)<20,row;names.append(uuid)
   for name in names:
    f=(base/(name+'.lock')).open('a+');fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(f)
   assert not subprocess.check_output(['nvidia-smi','--query-compute-apps=pid','--format=csv,noheader,nounits'],text=True).strip()
   assert int(next(x.split()[1] for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')))*1024>=768*2**30
   write(out/'lease.json',{'allocation_id':alloc['allocation_id'],'supervisor_pid':os.getpid(),'host':a.host,'cpus':cpus,'gpu_rows':gpus,'start_wall':started,'original_deadline':original_deadline,'phase_deadline':deadline})
  env={**os.environ,'CUDA_VISIBLE_DEVICES':'0,1,2,3,4,5,6,7','OMP_NUM_THREADS':'2','MKL_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'2','NUMEXPR_NUM_THREADS':'2','RAYON_NUM_THREADS':'2','TOKENIZERS_PARALLELISM':'false','HF_HUB_OFFLINE':'1','PYTHONPATH':'/mnt/h100t-30t/users/wzc/streaming-fast-20261117/attempt-a2/deps:'+str(ROOT/'env-overlay')+':'+str(ROOT/'source/src'),'TORCH_NCCL_ASYNC_ERROR_HANDLING':'1','NCCL_DEBUG':'WARN','CUDA_HOME':'/usr/local/cuda-12.8','NATIVE_SAVE_BY':str(deadline-1260)}
  command=['/mnt/h100t-30t/users/wzc/envs/adt-rl/bin/python','-m','torch.distributed.run','--nnodes=4','--nproc_per_node=8','--rdzv_conf=timeout=180',f'--node_rank={a.rank}','--master_addr=h03','--master_port=29923',str(ROOT/'packet/native_entry.py'),str(ROOT/'packet')]
  with (out/'train.log').open('x') as log:
   child=subprocess.Popen(command,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True);write(out/'launch.json',{'pid':child.pid,'supervisor_pid':os.getpid(),'time':time.time(),'argv':command,'deadline':deadline,'save_by':deadline-1260});last_beat=0;last_progress=started;seen_step=0
   while child.poll() is None:
    progress=ROOT/'sft-progress.json'
    if progress.exists():
     step=json.loads(progress.read_text())['step']
     if step>seen_step:seen_step=step;last_progress=time.time()
    if time.time()>deadline-60:raise TimeoutError('original_hard_cleanup_margin')
    if time.time()-last_progress>1200:raise TimeoutError('1200s_no_optimizer_progress')
    if list(ROOT.glob('FAILED-*.json')):raise RuntimeError('peer_failed_stop_own_group')
    if time.time()-last_beat>=15:state('RUNNING');last_beat=time.time()
    time.sleep(2)
   code=child.returncode;assert code==0,'native_child_failed'
 except BaseException as error:
  write(ROOT/f'FAILED-{a.host}.json',{'time':time.time(),'error':repr(error),'supervisor_pid':os.getpid()});raise
 finally:
  stop(child)
  for f in locks:f.close()
  u=resource.getrusage(resource.RUSAGE_CHILDREN);evidence=exit_evidence(execution_started_at=started,exit_code=child.returncode if child else code,cpu_final_seconds=u.ru_utime+u.ru_stime-before.ru_utime-before.ru_stime,cpu_source='RUSAGE_CHILDREN',child_coverage='direct torchrun waited, graceful parent signal preserves worker reaping where possible',release_evidence={'locks_closed':True,'owned_group_alive':_process_group_alive(child.pid) if child else False,'runner_finally':True});write(out/'exit-evidence.json',evidence);state('COMPLETED' if code==0 else 'FAILED')
if __name__=='__main__':main()
