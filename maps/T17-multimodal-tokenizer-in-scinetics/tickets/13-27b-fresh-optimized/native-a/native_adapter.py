"""Native-vocabulary SFT observation, numerical gate and complete timed saves."""
import json,math,os,time
from pathlib import Path

def install(workflow,recipe,config):
 import torch
 from transformers import TrainerCallback
 assert not recipe.get('resume_from_checkpoint')
 assert config['base_checkpoint']=='/mnt/h100t-30t/users/wzc/models/t28-20261114-v3/27b-h100-replica'
 assert config['world_size']==32 and recipe['per_device_train_batch_size']==recipe['gradient_accumulation_steps']==1
 rank=int(os.environ['RANK']);root=Path(config['run_root']);base=workflow.CustomSeq2SeqTrainer
 class Observed(base):
  def training_step(self,model,inputs,*args,**kwargs):
   if self.state.global_step==0:
    model.train();layers=[m for m in model.modules() if m.__class__.__name__=='Qwen3_5DecoderLayer']
    assert len(layers)==64 and all(m.training and m.gradient_checkpointing for m in layers),'native_decoder_training_or_GC_guard'
    (root/f'mode-check-rank-{rank}.json').write_text(json.dumps({'rank':rank,'decoder_layers':len(layers),'all_training':True,'all_gradient_checkpointing':True,'time':time.time()}))
   rows=inputs.pop('_row_index').detach().cpu().tolist();counts=[int(inputs['attention_mask'].sum()),int((inputs['labels'][...,1:]!=-100).sum())];self.actual_counts=counts
   with (root/f'consumption-rank-{rank}.jsonl').open('a') as f:f.write(json.dumps({'step':self.state.global_step+1,'rank':rank,'rows':rows,'input_tokens':counts[0],'shift_targets':counts[1],'padded_length':int(inputs['input_ids'].shape[-1]),'time':time.time()})+'\n')
   return super().training_step(model,inputs,*args,**kwargs)
  def __init__(self,*args,**kwargs):
   super().__init__(*args,**kwargs);trainer=self
   class Gate(TrainerCallback):
    def on_train_begin(self,args,state,control,model=None,**kwargs):
     assert state.global_step==0 and args.world_size==32
     weight=model.get_input_embeddings().weight;assert getattr(weight,'ds_shape',weight.shape)[0]==248320
     self.last_save=time.time();torch.cuda.reset_peak_memory_stats()
    def on_step_begin(self,args,state,control,**kwargs):torch.cuda.synchronize();self.started=time.perf_counter();trainer.actual_counts=[0,0]
    def on_step_end(self,args,state,control,**kwargs):
     torch.cuda.synchronize();elapsed=time.perf_counter()-self.started
     counts=torch.tensor(trainer.actual_counts,dtype=torch.float64,device=torch.cuda.current_device());torch.distributed.all_reduce(counts)
     peaks=torch.tensor([elapsed,torch.cuda.max_memory_allocated(),torch.cuda.max_memory_reserved()],dtype=torch.float64,device=torch.cuda.current_device());torch.distributed.all_reduce(peaks,op=torch.distributed.ReduceOp.MAX)
     if rank==0:
      with (root/'update-metrics.jsonl').open('a') as f:f.write(json.dumps({'step':state.global_step,'seconds':float(peaks[0]),'input_tokens':int(counts[0]),'shift_targets':int(counts[1]),'peak_allocated':int(peaks[1]),'peak_reserved':int(peaks[2]),'time':time.time()})+'\n')
     stop=time.time()>=float(os.environ['NATIVE_SAVE_BY'])
     flag=torch.tensor(int(stop),device=torch.cuda.current_device());torch.distributed.all_reduce(flag,op=torch.distributed.ReduceOp.MAX)
     if flag.item():control.should_save=True;control.should_training_stop=True
     elif state.global_step==2 or time.time()-self.last_save>=10800:control.should_save=True
     if control.should_save:
      st=os.statvfs(root);good=torch.tensor(int(st.f_bavail*st.f_frsize>=512*2**30),device=torch.cuda.current_device());torch.distributed.all_reduce(good,op=torch.distributed.ReduceOp.MIN)
      if not good.item():raise RuntimeError('pre_save_free_below512GiB_preserve_last_complete_checkpoint')
    def on_log(self,args,state,control,logs=None,**kwargs):
     if not logs:return
     for name in ['loss','grad_norm']:
      if name in logs and (not math.isfinite(float(logs[name])) or name=='grad_norm' and float(logs[name])>10000):
       if rank==0:(root/'NUMERICAL_STOP.json').write_text(json.dumps({'step':state.global_step,'logs':logs,'time':time.time(),'criterion':'finite loss/grad and grad<=10000, fixed before native results'}))
       raise RuntimeError('native_numerical_gate_'+name)
    def on_save(self,args,state,control,**kwargs):
     self.last_save=time.time();dest=Path(args.output_dir)/f'checkpoint-{state.global_step}'
     (root/f'saved-step-{state.global_step}-rank-{rank}.json').write_text(json.dumps({'rank':rank,'step':state.global_step,'checkpoint':str(dest),'time':time.time()}));torch.distributed.barrier()
     if rank==0:
      from scinetics.train.sft.workflow import checkpoint_weights_readable
      assert checkpoint_weights_readable(dest),'native_checkpoint_weights_incomplete'
      assert (dest/'trainer_state.json').is_file() and len(list(dest.glob('global_step*/*optim_states.pt')))==32 and len(list(dest.glob('rng_state*.pth')))==32
      (dest/'NATIVE_COMPLETE.json').write_text(json.dumps({'step':state.global_step,'world':32,'native_vocab':248320,'fresh_start':True,'time':time.time()}))
   self.add_callback(Gate())
 workflow.CustomSeq2SeqTrainer=Observed
