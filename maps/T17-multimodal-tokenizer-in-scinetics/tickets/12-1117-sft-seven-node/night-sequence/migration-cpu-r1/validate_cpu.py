"""Independent indexing checks of native converted state; sampled values, all shapes/steps."""
import bisect,math,json
from pathlib import Path
import torch

def validate(source,target,world=48):
 source,target=Path(source),Path(target)
 optim=[torch.load(source/f'bf16_zero_pp_rank_{r}_mp_rank_00_optim_states.pt',map_location='cpu',mmap=True,weights_only=False)['optimizer_state_dict'] for r in range(56)]
 models=[torch.load(source/f'zero_pp_rank_{r}_mp_rank_00_model_states.pt',map_location='cpu',mmap=True,weights_only=False) for r in range(56)]
 shapes=models[0]['param_shapes'];checks=0
 for rank in range(world):
  out=torch.load(target/f'bf16_zero_pp_rank_{rank}_mp_rank_00_optim_states.pt',map_location='cpu',mmap=True,weights_only=False)['optimizer_state_dict']
  assert out['partition_count']==world
  assert out['optimizer_state_dict']['param_groups']==optim[0]['optimizer_state_dict']['param_groups']
  for g,group in enumerate(shapes):
   sizes=[math.prod(v) for v in group.values()];newwidth=[math.ceil(n/world) for n in sizes];oldwidth=[math.ceil(n/56) for n in sizes]
   newend=[];oldstart=[];a=b=0
   for x,y in zip(newwidth,oldwidth):a+=x;newend.append(a);oldstart.append(b);b+=y
   assert float(out['optimizer_state_dict']['state'][g]['step'])==104
   for key in ['fp32','exp_avg','exp_avg_sq']:
    values=out['fp32_flat_groups'][g] if key=='fp32' else out['optimizer_state_dict']['state'][g][key]
    sources=[o['fp32_flat_groups'][g] if key=='fp32' else o['optimizer_state_dict']['state'][g][key] for o in optim]
    assert values.numel()==a
    positions=list(range(min(64,a)))+list(range(max(64,a-64),a));expected=[]
    for pos in positions:
     i=bisect.bisect_right(newend,pos);start=0 if i==0 else newend[i-1]
     global_pos=rank*newwidth[i]+pos-start
     if global_pos>=sizes[i]:expected.append(0.)
     else:
      oldrank,local=divmod(global_pos,oldwidth[i]);expected.append(float(sources[oldrank][oldstart[i]+local]))
    assert torch.equal(values[positions],torch.tensor(expected,dtype=values.dtype)),(rank,g,key)
    checks+=len(positions)
  m=torch.load(target/f'zero_pp_rank_{rank}_mp_rank_00_model_states.pt',map_location='cpu',mmap=True,weights_only=False)
  assert m['dp_world_size']==world and m['global_steps']==104 and m['global_samples']==23296
  assert m['param_shapes']==shapes and m['lr_scheduler']==models[0]['lr_scheduler']
  for name,size in m['frozen_param_shapes'].items():
   n=math.prod(size);nw=math.ceil(n/world);ow=math.ceil(n/56);v=m['frozen_param_fragments'][name];assert v.numel()==nw
   positions=list(range(min(4,nw)))+list(range(max(4,nw-4),nw))
   expected=[]
   for pos in positions:
    global_pos=rank*nw+pos
    oldrank,local=divmod(global_pos,ow)
    expected.append(float(models[oldrank]['frozen_param_fragments'][name][local]) if global_pos<n else 0.)
   assert torch.equal(v[positions],torch.tensor(expected,dtype=v.dtype)),(rank,name)
   checks+=len(positions)
  del out,m,values,sources
 receipt={'passed':True,'world':world,'adam_steps':104,'parameter_group_metadata':'all48 equal tosource','tensor_value_samples_compared':checks,'scope':'allpartition shapes/state metadata; independent first/last64samples pertrainablegroup/state and first/last4per frozenparam; not fulltensor equality and not nativeGPU restore'}
 (target/'cpu-validation.json').write_text(json.dumps(receipt,indent=2)+'\n');return receipt
