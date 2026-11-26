"""Compile and exercise CPUAdam before loading any 27B GPU weights."""
import fcntl
import json
import os
from pathlib import Path
import resource
import time

started = time.time()
locks=[]
lockdir=Path('/tmp')/f'cluster-resource-executor-{os.getuid()}'
lockdir.mkdir(mode=0o700,exist_ok=True)
if os.environ.get('CPU_PROBE_OWN_LOCKS')=='1':
    os.sched_setaffinity(0,[*range(8),*range(64,72)])
    for cpu in [*range(8),*range(64,72)]:
        handle=(lockdir/f'cpu-{cpu}.lock').open('a+');fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(handle)
    Path(__file__).parent.parent.joinpath('cpu-probe-pid.json').write_text(json.dumps({'pid':os.getpid(),'time':time.time(),'cpu_locks':16}))
os.environ['CUDA_VISIBLE_DEVICES'] = ''
os.environ['TORCH_EXTENSIONS_DIR'] = f'/tmp/scinetics-{os.getuid()}/t17-14-r3/extensions'
Path(os.environ['TORCH_EXTENSIONS_DIR']).mkdir(parents=True, exist_ok=True)
import torch
from deepspeed.ops.adam import DeepSpeedCPUAdam

parameter = torch.nn.Parameter(torch.ones(1024))
optimizer = DeepSpeedCPUAdam([parameter],lr=1e-5)
parameter.grad = torch.ones_like(parameter)
optimizer.step()
assert torch.isfinite(parameter).all() and (parameter < 1).all()
u = resource.getrusage(resource.RUSAGE_SELF)
children = resource.getrusage(resource.RUSAGE_CHILDREN)
result={'state':'CPU_ADAM_STEP_PASS','wall_seconds':time.time()-started,'cpu_seconds':u.ru_utime+u.ru_stime+children.ru_utime+children.ru_stime,'compiler_cpu_seconds':children.ru_utime+children.ru_stime,'parameter_mean':float(parameter.detach().mean()),'torch':torch.__version__,'cuda_home':os.environ['CUDA_HOME'],'time':time.time()}
Path(__file__).parent.parent.joinpath('cpu-optimizer-probe.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result),flush=True)

for lock in locks:lock.close()
