import json
from pathlib import Path
from measure import aggregate

# Unequal rank times and token counts distinguish SUM tokens/MAX seconds from common wrong denominators.
r = aggregate([[100, 25, 2, 1000, 2000], [60, 15, 4, 1500, 1800]])
assert r['input_tokens_per_second'] == 40
assert r['supervised_tokens_per_second'] == 10
assert r['peak_allocated_bytes'] == 1500 and r['peak_reserved_bytes'] == 2000
steps = [dict(r, measured=False), dict(r, measured=False), dict(r, measured=True), dict(r, measured=True)]
kept = [x for x in steps if x['measured']]
assert sum(x['input_tokens'] for x in kept) / sum(x['seconds'] for x in kept) == 40
out = {'state': 'CPU_AGGREGATION_MOCK_PASS', 'GPU_executed': False, 'mock_ranks': 2,
       'warmup_excluded_steps': 2, 'measured_mock_steps': 2, 'mock_result': r,
       'limit': 'No Trainer callback, CUDA timing, collectives or GPU throughput executed.'}
Path(__file__).with_name('cpu-mock-result.json').write_text(json.dumps(out, indent=2)+'\n')
print(json.dumps(out))
