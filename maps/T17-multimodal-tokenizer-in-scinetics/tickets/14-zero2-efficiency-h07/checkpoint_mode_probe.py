"""Exercise the exact HF checkpoint layer's eval and train branches on CPU."""
import fcntl
import json
import os
from pathlib import Path
import resource
import time

start=time.time()
os.environ['CUDA_VISIBLE_DEVICES']=''
os.sched_setaffinity(0,[*range(8),*range(64,72)])
lockdir=Path('/tmp')/f'cluster-resource-executor-{os.getuid()}'
locks=[]
for cpu in [*range(8),*range(64,72)]:
    handle=(lockdir/f'cpu-{cpu}.lock').open('a+')
    fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
    locks.append(handle)
root=Path(__file__).parent.parent
(root/'mode-probe-pid.json').write_text(json.dumps({'pid':os.getpid(),'time':time.time(),'cpu_locks':16}))
import torch
from torch.utils.checkpoint import checkpoint
from transformers.modeling_layers import GradientCheckpointingLayer


class TinyLayer(GradientCheckpointingLayer):
    def forward(self, value):
        return value.square()


layer=TinyLayer()
layer.gradient_checkpointing=True
calls=[]
def measured_checkpoint(function,*args,**kwargs):
    calls.append('actual_nonreentrant_checkpoint')
    return checkpoint(function,*args,use_reentrant=False,**kwargs)
layer._gradient_checkpointing_func=measured_checkpoint
value=torch.tensor([1.,2.],requires_grad=True)
layer.eval()
layer(value).sum().backward()
assert calls==[],calls
negative=value.grad.clone()
value.grad=None
layer.train()
layer(value).sum().backward()
assert len(calls)==1 and torch.equal(value.grad,negative),calls
u=resource.getrusage(resource.RUSAGE_SELF)
result={'state':'PASS','negative_control':'eval + enabled GC invoked zero checkpoint calls','positive_control':'train + enabled GC invoked actual torch nonreentrant checkpoint once','gradient_equal':True,'checkpoint_calls_train':len(calls),'wall_seconds':time.time()-start,'cpu_seconds':u.ru_utime+u.ru_stime,'time':time.time(),'torch':torch.__version__}
(root/'checkpoint-mode-probe.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result),flush=True)
for handle in locks:handle.close()
