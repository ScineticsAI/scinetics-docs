"""Small CPU-only synthetic56→48 proof, not a27B optimizer restoration."""
import collections,json,tempfile,time
from pathlib import Path
import torch
from reshard import convert,part
start=time.time();torch.set_num_threads(1)
shapes=[collections.OrderedDict([('large',torch.Size([127])),('tiny',torch.Size([3]))]),collections.OrderedDict([('norm',torch.Size([59]))])]
expected={k:torch.arange(s.numel(),dtype=torch.float32)+100*g+1 for g,d in enumerate(shapes) for k,s in d.items()}
with tempfile.TemporaryDirectory(prefix='t17-cpu-fixture-') as tmp:
 root=Path(tmp);src=root/'source';src.mkdir()
 for rank in range(56):
  groups=[];states={}
  for g,params in enumerate(shapes):
   pieces=[]
   for name,shape in params.items():
    n=shape.numel();width=part(n,56);pad=torch.zeros(width);v=expected[name][rank*width:(rank+1)*width];pad[:v.numel()]=v;pieces.append(pad)
   t=torch.cat(pieces);groups.append(t);states[g]={'step':torch.tensor(104.),'exp_avg':t*0.01,'exp_avg_sq':t*0.001}
  opts={'optimizer_state_dict':{'partition_count':56,'zero_stage':3,'fp32_flat_groups':groups,'optimizer_state_dict':{'state':states,'param_groups':[{'params':[g],'lr':1e-5,'betas':(.9,.999),'weight_decay':0} for g in range(2)]}},'ds_config':{'train_batch_size':224},'ds_version':'0.17.6'}
  torch.save(opts,src/f'bf16_zero_pp_rank_{rank}_mp_rank_00_optim_states.pt')
  frozen=torch.zeros(1);frozen[0]=rank+1 if rank<5 else 0
  m={'param_shapes':shapes,'dp_world_size':56,'global_steps':104,'global_samples':23296,'lr_scheduler':{'last_epoch':104},'frozen_param_shapes':{'frozen':torch.Size([5])},'frozen_param_fragments':{'frozen':frozen},'shared_params':{},'module':{}}
  torch.save(m,src/f'zero_pp_rank_{rank}_mp_rank_00_model_states.pt')
 result=convert(src,root/'target',48)
 outputs=[torch.load(root/'target'/f'bf16_zero_pp_rank_{r}_mp_rank_00_optim_states.pt',weights_only=False)['optimizer_state_dict'] for r in range(48)]
 count=0
 for g,params in enumerate(shapes):
  offset=0
  for name,size in params.items():
   width=part(size.numel(),48)
   for key,factor in [('fp32',1),('exp_avg',.01),('exp_avg_sq',.001)]:
    tensors=[o['fp32_flat_groups'][g] if key=='fp32' else o['optimizer_state_dict']['state'][g][key] for o in outputs]
    actual=torch.cat([t[offset:offset+width] for t in tensors])[:size.numel()]
    assert torch.equal(actual,expected[name]*factor),(name,key)
    count+=1
   offset+=width
 for rank,o in enumerate(outputs):
  assert all(float(s['step'])==104 for s in o['optimizer_state_dict']['state'].values())
  m=torch.load(root/'target'/f'zero_pp_rank_{rank}_mp_rank_00_model_states.pt',weights_only=False)
  assert m['lr_scheduler']['last_epoch']==104 and m['global_samples']==23296
  assert float(m['frozen_param_fragments']['frozen'][0])==(rank+1 if rank<5 else 0)
 result.update(passed=True,parameter_state_equalities=count,adam_steps_preserved=96,scheduler_states_preserved=48,frozen_fragments_verified=48,seconds=time.time()-start,scope='synthetic CPU fixture; not DeepSpeed engine/GPU or actual27B checkpoint validation')
 from cursor import RemainingPermutation
 n=4099;consumed=224*3
 perm=torch.randperm(n,generator=torch.Generator().manual_seed(42)).tolist()
 tail=list(RemainingPermutation(n,consumed))
 assert tail==perm[consumed:]
 first_new=[tail[rank*4:rank*4+4] for rank in range(48)]
 assert [x for rows in first_new for x in rows]==perm[consumed:consumed+192]
 assert not set(perm[:consumed]).intersection(x for rows in first_new for x in rows)
 result['cursor_fixture']='seed42 prefix672→48x4 continuation exact, no consumed position repeated'
 print('FIXTURE_RESULT='+json.dumps(result))
