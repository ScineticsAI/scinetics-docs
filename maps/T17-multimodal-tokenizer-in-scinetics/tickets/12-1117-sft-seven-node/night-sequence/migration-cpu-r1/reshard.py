"""Candidate native ZeRO3 CPU repartition; must pass independent review before real use."""
import argparse,copy,json,math,shutil,time
from pathlib import Path
import torch

def part(n,w):return (n+w-1)//w

def repartition(pieces,n,old,new,rank):
    """Copy only overlap of valid original parameter intervals; discard old padding."""
    width=part(n,new); out=torch.zeros(width,dtype=pieces[0].dtype)
    lo=rank*width;hi=min(n,lo+width);ow=part(n,old)
    for src in range(lo//ow,min(old,part(hi,ow))):
        left=max(lo,src*ow);right=min(hi,(src+1)*ow)
        if right>left:out[left-lo:right-lo].copy_(pieces[src][left-src*ow:right-src*ow])
    return out

def convert(source,target,world,rank_limit=None):
    source,target=Path(source),Path(target)
    assert not target.exists(),'never overwrite a checkpoint'
    optfiles=sorted(source.glob('*optim_states.pt'),key=lambda x:int(x.name.split('rank_')[1].split('_')[0]))
    modfiles=sorted(source.glob('*model_states.pt'),key=lambda x:int(x.name.split('rank_')[1].split('_')[0]))
    old=len(optfiles);assert len(modfiles)==old
    model0=torch.load(modfiles[0],map_location='cpu',mmap=True,weights_only=False)
    shapes=model0['param_shapes'];assert model0['dp_world_size']==old
    target.mkdir(parents=True)
    for rank in range(world if rank_limit is None else rank_limit):
        # Maps are dropped after each output rank; never materialize the full model.
        inputs=[torch.load(f,map_location='cpu',mmap=True,weights_only=False) for f in optfiles]
        osds=[x['optimizer_state_dict'] for x in inputs];original=osds[0]
        assert all(x['partition_count']==old for x in osds)
        assert len(shapes)==len(original['fp32_flat_groups'])==len(original['optimizer_state_dict']['state'])
        out=dict(inputs[0]);state=dict(original);out['optimizer_state_dict']=state
        state['partition_count']=world;state['fp32_flat_groups']=[]
        adam=copy.deepcopy(original['optimizer_state_dict']['param_groups'])
        state['optimizer_state_dict']={'param_groups':adam,'state':{}}
        ids=[i for g in adam for i in g['params']]
        assert len(ids)==len(shapes),'unsupported ZeRO subgroup layout'
        for group,shape in enumerate(shapes):
            sid=ids[group];srcstates=[x['optimizer_state_dict']['state'][sid] for x in osds]
            assert all(float(s['step'])==float(srcstates[0]['step']) for s in srcstates)
            assert set(srcstates[0])=={'step','exp_avg','exp_avg_sq'},'unsupported optimizer state'
            dest={'step':srcstates[0]['step'].clone() if torch.is_tensor(srcstates[0]['step']) else srcstates[0]['step']}
            for key in ('fp32','exp_avg','exp_avg_sq'):
                arrays=[x['fp32_flat_groups'][group] for x in osds] if key=='fp32' else [x[key] for x in srcstates]
                offset=0;segments=[]
                for name,size in shape.items():
                    n=math.prod(size);length=part(n,old)
                    segments.append(repartition([x[offset:offset+length] for x in arrays],n,old,world,rank));offset+=length
                assert all(x.numel()==offset for x in arrays),'parameter flatten layout mismatch'
                flat=torch.cat(segments)
                if key=='fp32':state['fp32_flat_groups'].append(flat)
                else:dest[key]=flat
            state['optimizer_state_dict']['state'][sid]=dest
        # Keep optimizer hyperparameters and loss scaling; adjust only topology/batch metadata.
        out['ds_config']=copy.deepcopy(out.get('ds_config',{}))
        if isinstance(out['ds_config'],dict):out['ds_config']['train_batch_size']=world*4
        torch.save(out,target/f'bf16_zero_pp_rank_{rank}_mp_rank_00_optim_states.pt')
        del inputs,osds,out,state,srcstates,arrays,segments,flat
        models=[torch.load(f,map_location='cpu',mmap=True,weights_only=False) for f in modfiles]
        m=dict(models[0]);m['dp_world_size']=world
        assert not m.get('shared_params'),'shared parameter layout requires explicit handling'
        m['frozen_param_fragments']={name:repartition([x['frozen_param_fragments'][name] for x in models],math.prod(size),old,world,rank) for name,size in m.get('frozen_param_shapes',{}).items()}
        m['ds_config']=copy.deepcopy(m.get('ds_config',{}))
        if isinstance(m['ds_config'],dict):m['ds_config']['train_batch_size']=world*4
        torch.save(m,target/f'zero_pp_rank_{rank}_mp_rank_00_model_states.pt')
        del models,m
        print(json.dumps({'completed_rank':rank,'world':world,'time':time.time()}),flush=True)
    receipt={'state':'CPU_CONVERTED_NOT_GPU_VALIDATED','source':str(source),'target':str(target),'old_world':old,'new_world':world,'complete_ranks':world if rank_limit is None else rank_limit,'groups':len(shapes),'global_steps':model0['global_steps'],'global_samples_preserved':model0['global_samples']}
    (target/'conversion.json').write_text(json.dumps(receipt,indent=2)+'\n')
    return receipt
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--target',required=True);p.add_argument('--world',type=int,default=48);p.add_argument('--allocation',required=True);a=p.parse_args()
    allocation=json.loads(Path(a.allocation).read_text());assert allocation['task']=='T17-12-real-cpu-reshard' and allocation['approved'] is True
    assert time.time()<allocation['deadline_epoch'];assert allocation['target']==a.target
    convert(a.source,a.target,a.world)
