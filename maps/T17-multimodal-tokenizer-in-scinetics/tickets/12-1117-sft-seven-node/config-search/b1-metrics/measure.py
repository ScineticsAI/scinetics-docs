"""B-only Trainer measurements; no data, loss, optimizer or migration changes."""
import json
import time
from pathlib import Path


def aggregate(rank_values):
    """CPU-checkable definition: [input, shifted targets, seconds, allocated, reserved]."""
    tokens = sum(v[0] for v in rank_values)
    targets = sum(v[1] for v in rank_values)
    seconds = max(v[2] for v in rank_values)
    assert seconds > 0
    return dict(input_tokens=tokens, shifted_supervised_tokens=targets,
                seconds=seconds, input_tokens_per_second=tokens / seconds,
                supervised_tokens_per_second=targets / seconds,
                peak_allocated_bytes=max(v[3] for v in rank_values),
                peak_reserved_bytes=max(v[4] for v in rank_values))


def install(workflow, config, warmup=2):
    import torch
    from transformers import TrainerCallback
    from scinetics.train.callbacks import window_metrics
    original = workflow.CustomSeq2SeqTrainer
    counter = {'input': 0, 'targets': 0, 'completed': 0}
    output = Path(config['run_root']) / 'b1-metrics.jsonl'

    class Measurement(TrainerCallback):
        def on_step_begin(self, args, state, control, **kwargs):
            # Current migration contract is micro4/GA1 only.
            assert args.gradient_accumulation_steps == 1
            assert args.per_device_train_batch_size == 4 and args.world_size == 48
            counter['input'] = counter['targets'] = 0
            torch.cuda.synchronize(args.device)
            torch.cuda.reset_peak_memory_stats(args.device)
            counter['start'] = time.perf_counter()

        def on_step_end(self, args, state, control, **kwargs):
            torch.cuda.synchronize(args.device)
            elapsed = time.perf_counter() - counter['start']
            device = args.device
            counts = torch.tensor([counter['input'], counter['targets']], device=device, dtype=torch.float64)
            resources = torch.tensor([elapsed, torch.cuda.max_memory_allocated(device),
                                      torch.cuda.max_memory_reserved(device)], device=device, dtype=torch.float64)
            assert torch.distributed.is_initialized()
            torch.distributed.all_reduce(counts, op=torch.distributed.ReduceOp.SUM)
            torch.distributed.all_reduce(resources, op=torch.distributed.ReduceOp.MAX)
            tokens, targets = counts.tolist()
            seconds, allocated, reserved = resources.tolist()
            # Reuse the existing pure health metric calculation; pass shifted targets explicitly.
            metrics = window_metrics([0, tokens, targets, tokens, 0, 0], seconds, 1, None, None, 0, None)
            counter['completed'] += 1
            if torch.distributed.get_rank() == 0:
                with output.open('a') as stream:
                    stream.write(json.dumps({'optimizer_step': state.global_step,
                        'window_step': counter['completed'], 'measured': counter['completed'] > warmup,
                        'input_tokens': int(tokens), 'shifted_supervised_tokens': int(targets),
                        'seconds': seconds, 'input_tokens_per_second': metrics['perf/input_tokens_per_second'],
                        'supervised_tokens_per_second': metrics['perf/supervised_tokens_per_second'],
                        'peak_allocated_bytes': int(allocated), 'peak_reserved_bytes': int(reserved)}) + '\n')

    class MeasuredTrainer(original):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.add_callback(Measurement())

        def training_step(self, model, inputs, *args, **kwargs):
            counter['input'] += int(inputs['attention_mask'].sum().item())
            counter['targets'] += int(inputs['labels'][..., 1:].ne(-100).sum().item())
            return super().training_step(model, inputs, *args, **kwargs)

    workflow.CustomSeq2SeqTrainer = MeasuredTrainer
