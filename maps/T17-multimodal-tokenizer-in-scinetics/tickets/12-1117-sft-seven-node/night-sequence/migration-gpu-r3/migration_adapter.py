"""Candidate Trainer adapter; CPU syntax checked, requires allocated48-rank engine validation."""
import json,os,time
from pathlib import Path
from cursor import RemainingPermutation

def install(workflow,recipe,config):
 import torch
 from transformers import TrainerCallback
 checkpoint=Path(recipe['resume_from_checkpoint']);cursor=json.loads((checkpoint/'migration-cursor.json').read_text())
 assert (checkpoint/'PREPARED_CPU_ONLY.json').exists() or (checkpoint/'MIGRATION_GATE_SAVED.json').exists()
 base_step=cursor.get('checkpoint_step',104)
 assert config['world_size']==48 and recipe['per_device_train_batch_size']==4 and recipe['gradient_accumulation_steps']==1
 assert config['binary_resume_probe'] is False,'old56rank sample probes are not valid after repartition'
 assert recipe['ignore_data_skip'] is True,'explicit cursor replaces Trainer step-based skip'
 rank=int(os.environ['RANK']);root=Path(config['run_root']);original=workflow.CustomSeq2SeqTrainer
 class MigratedTrainer(original):
  def _get_train_sampler(self,train_dataset=None):
   dataset=train_dataset if train_dataset is not None else self.train_dataset
   assert len(dataset)==cursor['input_rows']
   return RemainingPermutation(len(dataset),cursor['next_global_position'],cursor['seed'])
  def training_step(self,model,inputs,*args,**kwargs):
   rows=inputs.pop('_row_index').detach().cpu().tolist()
   if self.state.global_step==base_step:
    assert rows==cursor['next_rows48'][rank],'first48rank batch differs from explicit cursor'
   loss=super().training_step(model,inputs,*args,**kwargs)
   record={'rank':rank,'optimizer_step_before':self.state.global_step,'rows':rows,'input_tokens':int(inputs['attention_mask'].sum()),'shift_targets':int((inputs['labels'][...,1:]!=-100).sum()),'time':time.time(),'resume':True}
   with (root/f'actual-consumption-rank-{rank}.jsonl').open('a') as stream:stream.write(json.dumps(record)+'\n')
   return loss
  def __init__(self,*args,**kwargs):
   super().__init__(*args,**kwargs)
   trainer=self
   class RestoreAndCursor(TrainerCallback):
    def on_train_begin(self,args,state,control,optimizer=None,lr_scheduler=None,model=None,**kwargs):
     # Explicit restore before validation; this Trainer also restores again at epoch start.
     trainer._load_rng_state(str(checkpoint))
     expected=json.loads((checkpoint/f'optimizer-expectation-rank-{rank}.json').read_text())
     wrapper=optimizer;masters=None
     while True:
      if hasattr(wrapper,'fp32_partitioned_groups_flat'):masters=wrapper.fp32_partitioned_groups_flat
      if not hasattr(wrapper,'optimizer'):break
      wrapper=wrapper.optimizer
     optimizer=wrapper
     assert masters is not None,'DeepSpeed fp32 master parameters unavailable'
     master_samples=[{'shape':list(v.shape),'sample':v.detach().flatten()[:64].cpu().tolist()} for v in masters]
     assert master_samples==expected['fp32_master_samples'],'fp32 master restore mismatch'
     frozen={}
     for name,v in model.named_parameters():
      name=name.removeprefix('module.')
      if name in expected['frozen_samples']:
       part=v.ds_tensor
       frozen[name]={'shape':list(part.shape),'sample':part.detach().flatten()[:64].cpu().tolist()}
     assert frozen==expected['frozen_samples'],'frozen model restore mismatch'
     actual=[]
     for values in optimizer.state.values():
      actual.append({k:({'shape':list(v.shape),'sample':v.detach().flatten()[:64].cpu().tolist()} if torch.is_tensor(v) else v) for k,v in values.items()})
     assert actual==expected['optimizer_samples'],'newpartition optimizer restore mismatch'
     assert state.global_step==base_step
     scheduler=torch.load(checkpoint/'scheduler.pt',map_location='cpu',weights_only=False)
     assert lr_scheduler.state_dict()==scheduler,'scheduler restore mismatch'
     rng=torch.load(checkpoint/f'rng_state_{rank}.pth',map_location='cpu',weights_only=False)
     assert torch.equal(torch.get_rng_state(),rng['cpu']),'CPU RNG restore mismatch'
     assert all(torch.equal(x,y) for x,y in zip(torch.cuda.get_rng_state_all(),rng['cuda'])),'CUDA RNG restore mismatch'
     (root/f'MIGRATION_RESTORE-step-{base_step}-rank-{rank}.json').write_text(json.dumps({'global_step':state.global_step,'optimizer_samples_equal':True,'scheduler_equal':True,'rng_policy':'newrank r restored oldrank r','cursor':cursor['next_global_position']}))
    def on_step_end(self,args,state,control,**kwargs):
     stop_step=int(os.environ['MIGRATION_STOP_STEP'])
     deadline=float(os.environ['MIGRATION_SAVE_BY_MONOTONIC'])
     flag=torch.tensor(int(state.global_step>=stop_step or time.monotonic()>=deadline),device=torch.cuda.current_device())
     torch.distributed.all_reduce(flag,op=torch.distributed.ReduceOp.MAX)
     if flag.item():control.should_save=True;control.should_training_stop=True
    def on_save(self,args,state,control,optimizer=None,model=None,**kwargs):
     next_cursor={**cursor,'next_global_position':cursor['next_global_position']+(state.global_step-base_step)*192, 'checkpoint_step':state.global_step}
     order=torch.randperm(cursor['input_rows'],generator=torch.Generator().manual_seed(cursor['seed']))
     pos=next_cursor['next_global_position'];next_cursor['next_rows48']=order[pos:pos+192].reshape(48,4).tolist()
     dest=Path(args.output_dir)/f'checkpoint-{state.global_step}'
     wrapper=optimizer;masters=None
     while True:
      if hasattr(wrapper,'fp32_partitioned_groups_flat'):masters=wrapper.fp32_partitioned_groups_flat
      if not hasattr(wrapper,'optimizer'):break
      wrapper=wrapper.optimizer
     optimizer=wrapper
     assert masters is not None
     master_samples=[{'shape':list(v.shape),'sample':v.detach().flatten()[:64].cpu().tolist()} for v in masters]
     frozen={name.removeprefix('module.'):{'shape':list(v.ds_tensor.shape),'sample':v.ds_tensor.detach().flatten()[:64].cpu().tolist()} for name,v in model.named_parameters() if not v.requires_grad and hasattr(v,'ds_tensor')}
     assert all(float(v['step'])==state.global_step for v in optimizer.state.values()),'Adam step did not advance'
     samples=[{k:({'shape':list(v.shape),'sample':v.detach().flatten()[:64].cpu().tolist()} if torch.is_tensor(v) else v) for k,v in vals.items()} for vals in optimizer.state.values()]
     (dest/f'optimizer-expectation-rank-{rank}.json').write_text(json.dumps({'optimizer_samples':samples,'fp32_master_samples':master_samples,'frozen_samples':frozen}))
     (root/f'MIGRATION_SAVED-step-{state.global_step}-rank-{rank}.json').write_text(json.dumps({'step':state.global_step,'checkpoint':str(dest),'adam_step_verified':True}))
     torch.distributed.barrier()
     if rank==0:
      (dest/'migration-cursor.json').write_text(json.dumps(next_cursor))
      (dest/'MIGRATION_GATE_SAVED.json').write_text(json.dumps({'world_size':48,'step':state.global_step}))
   self.add_callback(RestoreAndCursor())
 workflow.CustomSeq2SeqTrainer=MigratedTrainer
