#!/usr/bin/env python3
"""T9-07 checks: invariants over the item tables + roll-up of every control result into OUT/checks.json.
usage: checks.py --out OUT --results RESULTS_DIR [--tag main]
Invariants computed here (full scans unless marked sample): unique item_id per recipe (RNAcentral by 40-bit integer of the URS hex, SILVA and genes by string set),
item_id/logical_id/exposure_group patterns, recipe_code_sha256 equals the sha256 of the genelib.py file as it is now, licence verdict and strictest-id rule,
facets_kept <= caps and kept <= total (gene), split recomputed (all genes, sample of RNA), n_bytes == n_chars for RNA (ASCII).
Roll-up: ledger summaries, patch summary, replay / rebuild / control JSONs found in RESULTS_DIR."""
import argparse, collections, glob, hashlib, json, os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
import genelib as GL

ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--results', required=True); ap.add_argument('--tag', default='main'); a = ap.parse_args()
O, T = a.out, a.tag
res = {'tag': T, 'checks': {}}
# ---------------------------------------------------------------- RNA invariants
fs = sorted(glob.glob('%s/items-%s/B/rna-pack-v1/*.parquet' % (O, T)))
ints = []; silva_ids = set(); n_rows = 0; bad = collections.Counter(); split_chk = collections.Counter(); spl = collections.Counter()
file_sha = GL.SELF_SHA256
for f in fs:
    t = pq.read_table(f)
    n_rows += t.num_rows
    ids = t.column('item_id').to_pylist(); av = t.column('anchor_value').to_pylist(); ns = t.column('anchor_ns').to_pylist()
    if os.path.basename(f).startswith('rnacentral'):
        ints.append(np.array([int(x[-10:], 16) for x in ids], dtype=np.int64))
        bad['rnac_id_not_URS_hex10'] += sum(1 for x in ids if not (x.startswith('B:rnacentral:URS') and len(x) == len('B:rnacentral:URS') + 10))
    else:
        for x in ids:
            if x in silva_ids:
                bad['silva_dup'] += 1
            silva_ids.add(x)
    bad['item_id_pattern'] += sum(1 for i, v, n in zip(ids, av, ns) if i != 'B:%s:%s' % (n, v))
    bad['logical_id_ne_item_id'] += t.num_rows - pc.sum(pc.cast(pc.equal(t['logical_id'], t['item_id']), pa.int64())).as_py()
    bad['exposure_group_pattern'] += sum(1 for e, v, n in zip(t.column('exposure_group').to_pylist(), av, ns) if e != 'ent:%s:%s' % (n, v))
    bad['recipe_code_sha_ne_file'] += t.num_rows - pc.sum(pc.cast(pc.equal(t['recipe_code_sha256'], file_sha), pa.int64())).as_py()
    bad['verdict_not_allow'] += t.num_rows - pc.sum(pc.cast(pc.equal(t['license_verdict'], 'ALLOW'), pa.int64())).as_py()
    bad['n_bytes_ne_n_chars'] += t.num_rows - pc.sum(pc.cast(pc.equal(t['n_bytes'], t['n_chars']), pa.int64())).as_py()
    bad['license_id_not_registered'] += sum(1 for l in t.column('license_id').to_pylist() if not l.startswith('PERMITTED_INTERNAL_NONCOMMERCIAL:'))
    sp = t.column('split').to_pylist()
    for s in sp:
        spl[s] += 1
    for i in range(0, t.num_rows, 40):               # sample every 40th row
        split_chk['n'] += 1
        split_chk['mismatch'] += GL.split_of(ns[i], av[i]) != sp[i]
al = np.concatenate(ints) if ints else np.zeros(0, np.int64)
res['checks']['rna_items'] = {'files': len(fs), 'rows': n_rows, 'rnacentral_rows': int(len(al)), 'rnacentral_distinct_ids_40bit': int(len(np.unique(al))),
                              'silva_rows': len(silva_ids), 'violations': dict(bad), 'split_counts': dict(spl), 'split_recompute_sample': dict(split_chk),
                              'recipe_code_sha256_expected': file_sha}
# ---------------------------------------------------------------- gene invariants
g = pq.read_table('%s/items-%s/B/gene-pack-v1/part-0.parquet' % (O, T)).to_pylist()
gb = collections.Counter(); ids = set()
for r in g:
    ids.add(r['item_id'])
    gb['item_id_pattern'] += r['item_id'] != 'B:ensembl_gene:' + r['anchor_value']
    gb['logical_ne'] += r['logical_id'] != r['item_id']
    gb['exposure'] += r['exposure_group'] != 'ent:ensembl_gene:' + r['anchor_value']
    gb['recipe_sha'] += r['recipe_code_sha256'] != file_sha
    gb['split'] += GL.split_of('ensembl_gene', r['anchor_value']) != r['split']
    tot, kept = json.loads(r['facets_total_by_kind']), json.loads(r['facets_kept_by_kind'])
    gb['kept_gt_cap'] += any(kept.get(k, 0) > GL.CAPS_GENE[k] for k in kept)
    gb['kept_gt_total'] += any(kept.get(k, 0) > tot.get(k, 0) for k in kept)
    gb['n_facets_ne_sum'] += sum(kept.values()) != r['n_facets']
    gb['truncflag'] += (any(tot[k] > kept.get(k, 0) for k in tot)) != r['facets_truncated']
    lic = sorted(r['license_ids'])
    gb['licence_not_strictest'] += not (r['license_id'] == 'ensembl-data-terms' or (r['license_id'] == 'cc-by-4.0' and lic == ['cc-by-4.0']))
    gb['verdict'] += r['license_verdict'] != 'ALLOW'
res['checks']['gene_items'] = {'rows': len(g), 'distinct': len(ids), 'violations': dict(gb), 'split_counts': dict(collections.Counter(r['split'] for r in g)),
                               'truncated_items': sum(1 for r in g if r['facets_truncated'])}
# ---------------------------------------------------------------- roll-up
def J(p):
    return json.load(open(p)) if os.path.exists(p) else None
res['ledger_final'] = {k: v for k, v in (J(O + '/coverage-final/summary.json') or {}).items() if k != 'by_group_disposition_reason'}
res['ledger_final_r2'] = {k: v for k, v in (J(O + '/coverage-final-r2/summary.json') or {}).items() if k != 'by_group_disposition_reason'}
res['ledger_final_r2_by_group'] = (J(O + '/coverage-final-r2/summary.json') or {}).get('by_group_disposition_reason')
res['ledger_v1'] = {k: v for k, v in (J(O + '/coverage-v1/summary.json') or {}).items() if k != 'by_group_disposition_reason'}
res['ledger_final_by_group'] = (J(O + '/coverage-final/summary.json') or {}).get('by_group_disposition_reason')
res['patch'] = J(O + '/patch/summary.json')
res['patch_gene_stats'] = J(O + '/stats-patch/gene.json')
for f in sorted(glob.glob(a.results + '/*.json')):
    res.setdefault('results', {})[os.path.basename(f)] = J(f)
res['protected_registry'] = J(O + '/protected/registry_info.json')
# channels that never fired
ch = collections.Counter()
for f in glob.glob('%s/stats-%s/*.json' % (O, T)):
    d = J(f)
    for k, v in d.items():
        if ':' in k and isinstance(v, int) and not k.startswith('excl'):
            ch[k.split(':')[0]] += v
res['screen_channel_counts_main'] = dict(ch)
json.dump(res, open(O + '/checks.json', 'w'), indent=1, default=str)
json.dump(res, open(a.results + '/checks.json', 'w'), indent=1, default=str)
print(json.dumps({k: v for k, v in res.items() if k in ('checks',)}, indent=1))
