#!/usr/bin/env python3
"""T9-07 size / compression statistics (counts and timings from the build outputs).
usage: size_stats.py --out OUT --tag main --json RESULT
 - items, bytes, chars per recipe (builder stats files, exact counts);
 - gene tokens: exact (tokenizer.json of the Qwen3.5-27B replica, every gene body);
 - RNA tokens: 0.1% deterministic sample (content_sha256[:8] mod 1000 == 0): n, tokens per byte (ratio estimator) and its standard error; total = ESTIMATE;
 - L1 side: catalog records, on-disk bytes of the L1 records directories of the same units, sequence characters read by the builder;
 - timings: records per second per process from the builders' per-part `seconds`."""
import argparse, collections, glob, json, math, os
import pyarrow.parquet as pq
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--tag', default='main'); ap.add_argument('--json', required=True); a = ap.parse_args()
O, T = a.out, a.tag
per = collections.defaultdict(collections.Counter)
for f in glob.glob('%s/stats-%s/*.json' % (O, T)):
    d = json.load(open(f))
    if 'part' in d:
        ds = d['part'].split('__')[0]
        for k, v in d.items():
            if isinstance(v, (int, float)):
                per[ds][k] += v
        per[ds]['parts'] += 1
res = {'builder_counts': {k: dict(v) for k, v in per.items()}}
# tokens sample for RNA
tot_b = tot_t = 0; xs = []; n = 0
for f in sorted(glob.glob('%s/tokens-%s/*.parquet' % (O, T))):
    tk = pq.read_table(f)
    if not tk.num_rows or os.path.basename(f).startswith('gene'):
        continue
    ids = dict(zip(tk.column('item_id').to_pylist(), tk.column('n_tokens').to_pylist()))
    it = pq.read_table('%s/items-%s/B/rna-pack-v1/%s' % (O, T, os.path.basename(f)), columns=['item_id', 'n_bytes']).to_pylist()
    for r in it:
        if r['item_id'] in ids:
            xs.append((ids[r['item_id']], r['n_bytes']))
n = len(xs); sb = sum(b for t, b in xs); st = sum(t for t, b in xs); R = st / sb
var = sum((t - R * b) ** 2 for t, b in xs) / (n - 1) / n / ((sb / n) ** 2)
res['rna_token_sample'] = {'n': n, 'tokens_per_byte': R, 'se': math.sqrt(var), 'sample_rule': 'content_sha256[:8] mod 1000 == 0 (deterministic 0.1%)'}
tb = sum(v['bytes'] for k, v in per.items() if k != 'gene')
res['rna_bytes_total'] = tb; res['rna_tokens_estimate'] = tb * R; res['rna_tokens_estimate_se'] = tb * math.sqrt(var)
# L1 on-disk bytes
B1 = '/nas/nas3/users/wzc/datasets/nas4-supplemental/l1/20261101/'
units = {'rnacentral': B1 + 'input-9648aba423ff66ac', 'silva-ssu': B1 + 'input-599cc951defbabc8', 'silva-lsu': B1 + 'input-21414b5e6a35aa65'}
l1 = {}
for k, u in units.items():
    l1[k] = sum(os.path.getsize(f) for f in glob.glob(u + '/records/*.parquet'))
res['l1_records_dir_bytes'] = l1
# timings
tm = {}
for ds, v in per.items():
    if v.get('seconds') and v.get('records'):
        tm[ds] = {'records': v['records'], 'process_seconds_sum': round(v['seconds'], 1), 'records_per_process_second': round(v['records'] / v['seconds'], 1), 'parts': v['parts']}
res['timings'] = tm
json.dump(res, open(a.json, 'w'), indent=1)
print(json.dumps(res, indent=1)[:3000])
