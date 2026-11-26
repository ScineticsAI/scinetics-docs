"""Run inside the bounded service: actual business process owns inherited CPU flock FDs."""
import fcntl,json,os,socket,sys,time
from pathlib import Path
cfg=json.loads(Path(sys.argv[1]).read_text());assert cfg['approved'] and cfg['node']==socket.gethostname() and time.time()<cfg['deadline_epoch']
base=Path('/tmp')/f'cluster-resource-executor-{os.getuid()}'
assert base.is_dir() and not base.is_symlink() and base.stat().st_uid==os.getuid()
files=[]
for cpu in cfg['cpu_affinity']+cfg.get('cpu_withheld_siblings',[]):
 f=(base/f'cpu-{cpu}.lock').open('a+');fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);os.set_inheritable(f.fileno(),True);files.append(f)
os.sched_setaffinity(0,cfg['cpu_affinity'])
(Path(cfg['receipt_dir'])/'business-lock-owner.json').write_text(json.dumps({'pid':os.getpid(),'cpus':cfg['cpu_affinity'],'time':time.time(),'lock_lifetime':'inherited across exec, released only when business process exits'}))
os.execvpe(cfg['argv'][0],cfg['argv'],os.environ)
