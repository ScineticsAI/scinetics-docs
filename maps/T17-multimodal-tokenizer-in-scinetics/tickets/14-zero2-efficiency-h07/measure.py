"""Bounded native-text Qwen27B ZeRO2 engineering screen, launched by node_run."""
import argparse
from contextlib import nullcontext
import json
import math
import os
from pathlib import Path
import sys
import time

ROOT = Path('/mnt/h100t-30t/users/wzc/runs/t17-14-zero2-h07-20261118-r4')
BASE = Path('/mnt/h100t-30t/users/wzc/runs/t17-13-27b-fresh-20261118-b2486')
sys.path[:0] = [str(BASE/'source/src'), str(BASE/'env-overlay'), '/mnt/h100t-30t/users/wzc/streaming-fast-20261117/attempt-a2/deps']


def write(path, value):
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(value, indent=2, allow_nan=False))
    tmp.replace(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('config')
    args = ap.parse_args()
    c = json.loads(Path(args.config).read_text())
    rank = int(os.environ['RANK'])
    out = ROOT/c['name']
    out.mkdir(exist_ok=True)
    os.environ['MAX_JOBS'] = '2'
    os.environ['TRITON_CACHE_DIR'] = str(Path('/tmp')/f'scinetics-{os.getuid()}'/'t17-14-r3'/f'rank-{rank}'/'triton')
    os.environ['TORCHINDUCTOR_CACHE_DIR'] = str(Path('/tmp')/f'scinetics-{os.getuid()}'/'t17-14-r3'/f'rank-{rank}'/'inductor')
    os.environ['TORCH_EXTENSIONS_DIR'] = str(Path('/tmp')/f'scinetics-{os.getuid()}'/'t17-14-r3'/'extensions')
    for key in ('TRITON_CACHE_DIR','TORCHINDUCTOR_CACHE_DIR','TORCH_EXTENSIONS_DIR'):Path(os.environ[key]).mkdir(parents=True,exist_ok=True)
    import torch
    import deepspeed
    import torch.distributed as dist
    from transformers import Qwen3_5ForConditionalGeneration
    from transformers.models.qwen3_5 import modeling_qwen3_5
    from scinetics.model.fp8_native import apply_precision, capture_fp32_buffers, restore_fp32_buffers
    torch.cuda.set_device(int(os.environ['LOCAL_RANK']))
    deepspeed.init_distributed(dist_backend='nccl')
    assert dist.get_world_size() == 8 and c['zero']['zero_optimization']['stage'] == 2
    assert modeling_qwen3_5.is_fast_path_available, 'qwen3_5_fast_path_unavailable'
    torch.manual_seed(42)
    started = time.time()
    def phase(name, **extra):
        write(out/f'phase-rank-{rank}.json', {'rank':rank, 'phase':name, 'time':time.time(), **extra})
    phase('loading')
    if c.get('liger'):
        from liger_kernel.transformers import apply_liger_kernel_to_qwen3_5
        apply_liger_kernel_to_qwen3_5()
    model = Qwen3_5ForConditionalGeneration.from_pretrained(
        c['model'], dtype=torch.bfloat16, attn_implementation='sdpa', local_files_only=True)
    assert model.config.text_config.vocab_size == 248320
    for name, param in model.named_parameters():
        if 'visual' in name:
            param.requires_grad_(False)
    model.config.use_cache = False
    model.config.text_config.use_cache = False
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant':False})
    model.to(torch.cuda.current_device())
    buffers = capture_fp32_buffers(model)
    if c['precision'] == 'fp8':
        meta = apply_precision(model, precision='fp8', scope='large', compile_scope='none')
        compiled = []
        mlps = []
        for name, module in model.named_modules():
            if module.__class__.__name__ == 'Qwen3_5MLP':
                module.compile(fullgraph=True, dynamic=True);compiled.append(name);mlps.append(name)
        for name, module in model.named_modules():
            if module.__class__.__name__ == 'Float8Linear' and not any(name.startswith(parent+'.') for parent in mlps):
                module.compile(fullgraph=True, dynamic=True);compiled.append(name)
        meta.update(compiled_regions=compiled,dynamic_shapes=True,emulate=False)
        write(out/f'fp8-conversion-rank-{rank}.json', meta)
    phase('model_loaded', parameters=sum(p.numel() for p in model.parameters()), trainable=sum(p.numel() for p in model.parameters() if p.requires_grad))
    dist.barrier()
    engine, optimizer, _, _ = deepspeed.initialize(model=model, model_parameters=[p for p in model.parameters() if p.requires_grad], config=c['zero'])
    engine.train()
    checkpoint_layers=[module for module in engine.module.modules() if module.__class__.__name__=='Qwen3_5DecoderLayer']
    assert len(checkpoint_layers)==64 and all(module.training and module.gradient_checkpointing for module in checkpoint_layers), 'activation_checkpointing_not_active'
    restore_fp32_buffers(engine.module, buffers)
    del buffers
    if c.get('restore'):
        path, state = engine.load_checkpoint(str(ROOT/c['restore']/'checkpoint'), tag='step3', load_module_strict=True)
        assert path and state['optimizer_steps'] == 3 and engine.global_steps == 3
        optimizer_steps=sorted({int(value['step']) for value in engine.optimizer.optimizer.state.values() if 'step' in value})
        assert optimizer_steps==[3], optimizer_steps
        phase('restored', checkpoint=path, client_state=state, engine_steps=engine.global_steps, optimizer_state_steps=optimizer_steps)
    else:
        phase('optimizer_ready', engine_steps=engine.global_steps, model_training=engine.module.training, active_checkpoint_layers=len(checkpoint_layers))
    sample = json.loads((ROOT/'packet/sample-encoded.json').read_text())
    rows = sample['rows']
    micro = c['micro']
    ga = c['ga']
    assert micro*ga*8 == 16
    assert c['zero']['train_batch_size'] == 16
    initial_step = 3 if c.get('restore') else 0
    torch.cuda.reset_peak_memory_stats()
    for step in range(initial_step, initial_step+c.get('steps',3)):
        group = rows[(step*16)%64:((step*16)%64)+16]
        length = max(len(r['input_ids']) for r in group)
        denominator = sum(sum(t != -100 for t in r['labels'][1:]) for r in group)
        local = group[rank*micro*ga:(rank+1)*micro*ga]
        dist.barrier()
        torch.cuda.synchronize()
        begin = time.perf_counter()
        loss_numerator = 0.
        counts = [0,0]
        padded_tokens = 0
        for k in range(ga):
            batch = local[k*micro:(k+1)*micro]
            length = ((max(len(r['input_ids']) for r in batch)+15)//16)*16
            ids = torch.tensor([r['input_ids']+[248044]*(length-len(r['input_ids'])) for r in batch], device=torch.cuda.current_device())
            labels = torch.tensor([r['labels']+[-100]*(length-len(r['labels'])) for r in batch], device=torch.cuda.current_device())
            masks = torch.tensor([[1]*len(r['input_ids'])+[0]*(length-len(r['input_ids'])) for r in batch], device=torch.cuda.current_device())
            targets = int((labels[:,1:] != -100).sum())
            profile_fp8 = c['precision']=='fp8' and rank==0 and step==0 and k==0
            profile = torch.profiler.profile(activities=[torch.profiler.ProfilerActivity.CPU,torch.profiler.ProfilerActivity.CUDA]) if profile_fp8 else nullcontext()
            with profile as prof:
                outputs = engine(input_ids=ids, attention_mask=masks, labels=labels, use_cache=False)
                loss = outputs.loss
                assert torch.isfinite(loss), 'nonfinite_loss'
                loss_numerator += float(loss.detach())*targets
                # DS divides each backward by GA; compensate for exact global token weighting.
                engine.backward(loss*(targets*8*ga/denominator))
                engine.step()
            if profile_fp8:
                names = {event.name for event in prof.events()}
                hits = sorted(name for name in names if any(tag in name.lower() for tag in ('scaled_mm','e4m3','e5m2','fp8')))
                write(out/'fp8-kernel-profile-rank0.json', {'fp8_kernel_observed':bool(hits),'names':hits,'time':time.time(),'window':'first micro forward/backward'})
            padded_tokens += ids.numel()
            counts[0] += int(masks.sum())
            counts[1] += targets
            phase('microstep', optimizer_step=step+1, microstep=k+1, input_tokens=counts[0], supervised_tokens=counts[1])
            del outputs, loss, ids, labels, masks
        torch.cuda.synchronize()
        elapsed = time.perf_counter()-begin
        aggregate = torch.tensor([counts[0],counts[1],loss_numerator,padded_tokens], dtype=torch.float64, device=torch.cuda.current_device())
        dist.all_reduce(aggregate)
        peaks = torch.tensor([elapsed,torch.cuda.max_memory_allocated(),torch.cuda.max_memory_reserved()], dtype=torch.float64, device=torch.cuda.current_device())
        dist.all_reduce(peaks, op=dist.ReduceOp.MAX)
        grad = engine.get_global_grad_norm()
        grad = float(grad) if grad is not None else None
        record = {'step':step+1,'engine_steps':engine.global_steps,'seconds':float(peaks[0]),'input_tokens':int(aggregate[0]),'supervised_tokens':int(aggregate[1]),'input_tokens_per_second':float(aggregate[0]/peaks[0]),'supervised_tokens_per_second':float(aggregate[1]/peaks[0]),'loss':float(aggregate[2]/aggregate[1]),'grad_norm':grad,'peak_allocated':int(peaks[1]),'peak_reserved':int(peaks[2]),'rank0_last_micro_sequence_length':length,'padded_tokens':int(aggregate[3]),'time':time.time()}
        assert math.isfinite(record['loss']) and grad is not None and math.isfinite(grad), 'invalid_update'
        if rank == 0:
            with (out/'metrics.jsonl').open('a') as f:
                f.write(json.dumps(record, allow_nan=False)+'\n')
            write(out/'progress.json', {'state':'running','steps':step+1,'time':time.time(), 'last':record})
            print(json.dumps(record), flush=True)
    if c.get('save'):
        phase('saving')
        save_start = time.time()
        engine.save_checkpoint(str(out/'checkpoint'), tag=f'step{step+1}', client_state={'optimizer_steps':step+1,'sample':'original-L3-FineDNA-prefix64','global_batch':16})
        dist.barrier()
        if rank == 0:
            states = list((out/'checkpoint'/f'step{step+1}').glob('*optim_states.pt'))
            assert len(states) == 8, len(states)
            write(out/'saved.json', {'step':step+1,'optimizer_shards':len(states),'seconds':time.time()-save_start,'time':time.time()})
    phase('complete')
    if rank == 0:
        write(out/'complete.json', {'steps':step+1,'restored':bool(c.get('restore')),'wall_seconds':time.time()-started,'time':time.time()})
    dist.destroy_process_group()


if __name__ == '__main__':
    try:
        main()
    except BaseException as error:
        import torch
        config = json.loads(Path(sys.argv[1]).read_text())
        out = ROOT/config['name']
        out.mkdir(exist_ok=True)
        memory = {}
        if torch.cuda.is_initialized():
            memory = {'peak_allocated':torch.cuda.max_memory_allocated(),'peak_reserved':torch.cuda.max_memory_reserved(),'allocated':torch.cuda.memory_allocated(),'reserved':torch.cuda.memory_reserved()}
        write(out/f"failure-rank-{os.environ['RANK']}.json", {'error':repr(error),'time':time.time(),**memory})
        raise
