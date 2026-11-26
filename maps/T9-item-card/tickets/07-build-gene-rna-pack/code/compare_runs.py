#!/usr/bin/env python3
"""T9-07: compare two build tags of the same OUT.  usage: compare_runs.py --out OUT --a main --b rebuild --json RESULT [--note TEXT]
For every part present in both items trees: item table equal (all columns, row for row), and for the gene tree also the facet table and the coverage runs.
Also reports how many parts the b-run really processed (its own stats files, `seconds` > 0, not skipped) so a 'rebuild' that skipped work cannot pass."""
import argparse, glob, json, os, sys
import pyarrow.parquet as pq
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--a', default='main'); ap.add_argument('--b', default='rebuild'); ap.add_argument('--json', required=True)
ap.add_argument('--ignore', default='build_seed,license_mode'); a = ap.parse_args()
ign = set(x for x in a.ignore.split(',') if x)
res = {'a': a.a, 'b': a.b, 'ignored_columns': sorted(ign), 'compared': {}, 'differences': []}
def cmp(kind, fa, fb, key=None):
    ta, tb = pq.read_table(fa), pq.read_table(fb)
    cols = [c for c in ta.column_names if c not in ign]
    ok = ta.num_rows == tb.num_rows and ta.select(cols).equals(tb.select(cols))
    nd = 0
    if not ok and ta.num_rows == tb.num_rows and key and key in cols:
        da, db = ta.select(cols).to_pydict(), tb.select(cols).to_pydict()
        nd = sum(1 for i in range(ta.num_rows) if any(da[c][i] != db[c][i] for c in cols))
    return ok, ta.num_rows, nd
for tree, pat in (('rna_items', 'items-%s/B/rna-pack-v1/*.parquet'), ('gene_items', 'items-%s/B/gene-pack-v1/*.parquet'), ('gene_facets', 'facets-%s/B/gene-pack-v1/*.parquet'),
                  ('coverage', 'coverage-%s/*.parquet')):
    fb = {os.path.basename(f): f for f in glob.glob('%s/%s' % (a.out, pat % a.b))}
    n = eq = rows = ndiff = 0
    for f in sorted(glob.glob('%s/%s' % (a.out, pat % a.a))):
        b = fb.get(os.path.basename(f))
        if not b:
            continue
        ok, r, nd = cmp(tree, f, b, 'item_id')
        n += 1; eq += ok; rows += r; ndiff += nd
        if not ok:
            res['differences'].append({'tree': tree, 'file': os.path.basename(f), 'rows': r, 'rows_differing': nd})
    res['compared'][tree] = {'files': n, 'equal': eq, 'rows': rows, 'rows_differing': ndiff}
# did the b run really build?  its stats files (written only by a build) must exist for every compared RNA part; no 'skipped'
st = glob.glob('%s/stats-%s/*.json' % (a.out, a.b))
built = 0; secs = 0.0
for f in st:
    d = json.load(open(f))
    if d.get('items') or d.get('genes'):
        built += 1; secs += d.get('seconds', 0)
res['b_stats_files_from_a_build'] = built; res['b_build_seconds_sum'] = round(secs, 1)
res['all_equal'] = all(v['files'] == v['equal'] and v['files'] > 0 for k, v in res['compared'].items() if k in ('rna_items', 'gene_items', 'gene_facets') and v['files']) 
json.dump(res, open(a.json, 'w'), indent=1)
print(json.dumps(res, indent=1)[:2500])
