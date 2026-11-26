#!/usr/bin/env python3
"""T9-04: why do 6.5% of item hashes change under another seed when only 0.6% of items are truncated?
Classify the items of TrEMBL unit input-808a... whose hash differs between seed 20261111 (main build) and 20261112 (control build).
usage: seed_isolate.py MAIN_BUILD CONTROL_DIR OUT_JSON N_SAMPLE"""
import glob, hashlib, json, os, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pyarrow.parquet as pq
import replay
main, ctl, outp, nS = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
diff, tot, trunc_either, diff_trunc = [], 0, 0, 0
for f in sorted(glob.glob(ctl + '/items/B/prot-pack-v1/*.parquet')):
    a = pq.read_table(f, columns=['item_id', 'content_sha256', 'facets_truncated', 'l1_dataset', 'l1_key', 'l1_ordinal']).to_pylist()
    b = {r['item_id']: r for r in pq.read_table(main + '/items/B/prot-pack-v1/' + os.path.basename(f), columns=['item_id', 'content_sha256', 'facets_truncated']).to_pylist()}
    for r in a:
        tot += 1
        m = b[r['item_id']]
        te = bool(r['facets_truncated'] or m['facets_truncated']); trunc_either += te
        if r['content_sha256'] != m['content_sha256']:
            diff.append((r, te))
            diff_trunc += te
nontr = [r for r, te in diff if not te]
rng = random.Random(20261111)
samp = rng.sample(nontr, min(nS, len(nontr)))
cat = {'same_lines_reordered': 0, 'crossref_line_reordered_only': 0, 'other': 0}
ex = []
for r in samp:
    rid = '%s:%012d' % (r['l1_key'], r['l1_ordinal'])
    A = replay.rebuild(rid, r['l1_dataset'], 20261111)[1]; B = replay.rebuild(rid, r['l1_dataset'], 20261112)[1]
    la, lb = A.split('\n'), B.split('\n')
    if sorted(la) == sorted(lb):
        cat['same_lines_reordered'] += 1
    else:
        ca = [re.sub(r'^Cross-references: ', '', l) for l in la if l.startswith('Cross-references:')]
        na = [l for l in la if not l.startswith('Cross-references:')]; nb = [l for l in lb if not l.startswith('Cross-references:')]
        cb = [re.sub(r'^Cross-references: ', '', l) for l in lb if l.startswith('Cross-references:')]
        if na == nb and ca and cb and sorted(ca[0].rstrip('.').split('; ')) == sorted(cb[0].rstrip('.').split('; ')):
            cat['crossref_line_reordered_only'] += 1
        else:
            cat['other'] += 1
            if len(ex) < 3:
                ex.append(r['item_id'])
res = dict(items=tot, hash_differs=len(diff), truncated_in_either_seed=trunc_either, differing_and_truncated=diff_trunc,
           differing_not_truncated=len(nontr), sample_n=len(samp), categories_in_sample=cat, other_examples=ex)
json.dump(res, open(outp, 'w'), indent=1); print(json.dumps(res))
