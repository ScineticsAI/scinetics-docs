"""Assemble independent HF/ZeRO target; original remains untouched. CPU conversion only."""
import argparse,json,os,shutil,time
from pathlib import Path
from reshard import convert
from cursor import check_consumed_prefix
p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--target',required=True);p.add_argument('--run',required=True);p.add_argument('--allocation',required=True);a=p.parse_args()
s,t=Path(a.source),Path(a.target);alloc=json.loads(Path(a.allocation).read_text())
assert alloc['task']=='T17-12-real-cpu-reshard' and alloc['approved'] is True and alloc['target']==str(t)
assert time.time()<alloc['deadline_epoch'];assert not t.exists()
final=t;t=Path(str(t)+'.partial');assert not t.exists(),'partial output requires explicit reconciliation'
# Validate the intended cursor before touching a large tensor. Fail closed if original sampler differs.
cursor=check_consumed_prefix(a.run,25705482)
t.mkdir(parents=True)
(t/'migration-cursor.json').write_text(json.dumps(cursor,indent=2)+'\n')
convert(s/'global_step104',t/'global_step104',48)
from validate_cpu import validate
validate(s/'global_step104',t/'global_step104',48)
# Immutable model assets may be shared as links; small training state is copied independently.
for f in s.iterdir():
    if not f.is_file() or f.name.startswith(('probe-rank-','rng_state')):continue
    if f.suffix=='.safetensors':os.symlink(str(f.resolve()),t/f.name)
    else:shutil.copy2(f,t/f.name)
# Small exact moments samples for the allocated GPU restoration gate, no model scan.
import torch
for rank in range(48):
    item=torch.load(t/'global_step104'/f'bf16_zero_pp_rank_{rank}_mp_rank_00_optim_states.pt',map_location='cpu',mmap=True,weights_only=False)
    states=item['optimizer_state_dict']['optimizer_state_dict']['state']
    samples=[{k:({'shape':list(v.shape),'sample':v.flatten()[:64].tolist()} if torch.is_tensor(v) else v) for k,v in values.items()} for values in states.values()]
    masters=[{'shape':list(v.shape),'sample':v.flatten()[:64].tolist()} for v in item['optimizer_state_dict']['fp32_flat_groups']]
    model=torch.load(t/'global_step104'/f'zero_pp_rank_{rank}_mp_rank_00_model_states.pt',map_location='cpu',mmap=True,weights_only=False)
    frozen={name:{'shape':list(v.shape),'sample':v.flatten()[:64].tolist()} for name,v in model.get('frozen_param_fragments',{}).items()}
    (t/f'optimizer-expectation-rank-{rank}.json').write_text(json.dumps({'optimizer_samples':samples,'fp32_master_samples':masters,'frozen_samples':frozen}))
    del model
    del item,states
# Explicit new-rank -> old-rank RNG mapping; old full56 states remain at source.
for rank in range(48):shutil.copy2(s/f'rng_state_{rank}.pth',t/f'rng_state_{rank}.pth')
(t/'rng-mapping.json').write_text(json.dumps({'policy':'new global rank r restores old global rank r for0<=r<48; not topology-invariant stochastic trajectory','mapping':{str(i):i for i in range(48)},'original_all56_preserved_at':str(s)},indent=2)+'\n')
(t/'PREPARED_CPU_ONLY.json').write_text(json.dumps({'checkpoint':str(final),'global_step':104,'consumed_positions':23296,'world_size':48,'global_batch':192,'optimizer_reset':False,'gpu_verified':False},indent=2)+'\n')

# External Trainer scheduler copied unchanged; ensure readback before publication.
assert torch.load(s/'scheduler.pt',map_location='cpu',weights_only=False)==torch.load(t/'scheduler.pt',map_location='cpu',weights_only=False)
# Publish only a complete CPU candidate; never label it GPU-validated.
os.rename(t,final)
