"""Explicit allocation + bounded cgroup; verify service exit, not just systemd-run client exit."""
import argparse,json,os,socket,subprocess,time
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--allocation',required=True);a=p.parse_args();cfg=json.loads(Path(a.allocation).read_text())
assert cfg['approved'] is True and cfg['task']=='T17-12-real-cpu-reshard' and cfg['node']==socket.gethostname()
start=time.time();deadline=min(start+cfg['max_runtime_seconds'],cfg['deadline_epoch']);assert deadline-start>30
assert not Path(cfg['target']).exists() and not Path(cfg['target']+'.partial').exists()
unit='t17-cpu-'+cfg['allocation_id'].lower()+'.service';logdir=Path(cfg['receipt_dir']);logdir.mkdir(parents=True,exist_ok=False)
cmd=['systemd-run','--user','--wait','--pipe','--collect','--unit',unit,'--property=KillMode=control-group','--property=TimeoutStopSec=5',f'--property=RuntimeMaxSec={int(deadline-time.time()-15)}',f'--property=MemoryMax={cfg["ram_gib"]}G','--property=MemorySwapMax=0',f'--property=AllowedCPUs={",".join(map(str,cfg["cpu_affinity"]))}','--setenv=CUDA_VISIBLE_DEVICES=','--setenv=OMP_NUM_THREADS=1','--setenv=MKL_NUM_THREADS=1','--setenv=OPENBLAS_NUM_THREADS=1','python3',str(Path(__file__).with_name('cpu_locked_exec.py')),str(Path(a.allocation).resolve())]
# Actual service exec process, not this client/supervisor, owns CPU locks.
def call(args):
 try:return subprocess.run(args,timeout=2,capture_output=True,text=True)
 except subprocess.TimeoutExpired:return None
known_group=None
def inspect():
 global known_group
 v=call(['systemctl','--user','show',unit,'--property=LoadState,ActiveState,ControlGroup,MainPID'])
 fields=dict(line.split('=',1) for line in v.stdout.splitlines() if '=' in line) if v else {}
 if fields.get('ControlGroup'):known_group=fields['ControlGroup']
 pids=[]
 if known_group:
  folder=Path('/sys/fs/cgroup')/known_group.lstrip('/')
  if folder.exists():
   for f in folder.rglob('cgroup.procs'):
    try:pids.extend(int(x) for x in f.read_text().split())
    except FileNotFoundError:pass
 terminal=fields.get('ActiveState') in ('inactive','failed') or fields.get('LoadState')=='not-found'
 # If collected before first observation, completed systemd-run --wait is the additional exit evidence.
 verified=terminal and not pids and (known_group is not None or child.poll() is not None)
 return {'unit':fields,'cgroup':known_group,'cgroup_pids':pids,'verified':verified}
with (logdir/'stdout').open('x') as out,(logdir/'stderr').open('x') as err:
 child=subprocess.Popen(cmd,stdout=out,stderr=err)
 (logdir/'started.json').write_text(json.dumps({'pid':child.pid,'supervisor_pid':os.getpid(),'start':start,'deadline':deadline,'argv':cmd}))
 rc=124
 try:
  while child.poll() is None and time.time()<deadline-10:
   inspect();time.sleep(1)
  if child.poll() is not None:rc=child.returncode
 finally:
  stop=call(['systemctl','--user','stop',unit]);result=inspect()
  if not result['verified']:
   call(['systemctl','--user','kill','--kill-whom=all','--signal=KILL',unit])
   while time.time()<deadline-2:
    result=inspect()
    if result['verified']:break
    time.sleep(.2)
  if child.poll() is None:child.kill();child.wait()
  # Killing the wait-client never counts as proof. Business flocks remain with actual exec PID if alive.
  (logdir/'exit.json').write_text(json.dumps({'rc':rc,'finished':time.time(),'deadline':deadline,'cleanup':result,'allocation_state':'released' if result['verified'] else 'cleanup_unverified_do_not_reallocate','locks_owned_by_business_exec':True,'stop_rc':stop.returncode if stop else None},indent=2))
raise SystemExit(rc if result['verified'] else 125)
