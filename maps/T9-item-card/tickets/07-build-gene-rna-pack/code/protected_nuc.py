#!/usr/bin/env python3
"""T9-07: protected nucleotide registry for exact sequence screens.
 - DeepSTARR Val/Test (nas4-supplemental Sequences_Val.fa / Sequences_Test.fa, both copies of the file where present) read from L1 here;
 - BEACON/GUE sequences = screen-v1 protected/seq_sha256.json (read-only, built by pool_mvp_v1.screen_v1 from the benchmark cases).
Hash = sha256 of the sequence with whitespace removed, upper-cased, U->T (screen_v1.norm_seq).  Output: OUT/protected/nuc_sha256.json
{"deepstarr_valtest": {hex: label}, "beacon_gue": {hex: label}} + counts in registry_info.json.   usage: protected_nuc.py OUT"""
import glob, hashlib, json, os, re, sys
import pyarrow.parquet as pq
CAT = '/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/nas4-supplemental.parquet'
SV1 = '/nas/nas3/users/wzc/datasets/three-pools-v1/screen-v1/protected/seq_sha256.json'
norm = lambda s: re.sub(r'\s+', '', s).upper().replace('U', 'T')
H = lambda s: hashlib.sha256(s.encode()).hexdigest()
out = sys.argv[1]; os.makedirs(out + '/protected', exist_ok=True)
rows = pq.read_table(CAT, columns=['key', 'source_uri', 'output', 'records']).to_pylist()
sel = [r for r in rows if r['source_uri'].endswith(('Sequences_Val.fa', 'Sequences_Test.fa'))]
ds, n_records, per_file = {}, 0, []
for r in sel:
    n = 0
    for f in sorted(glob.glob(r['output'] + '/records/part-*.parquet')):
        t = pq.read_table(f, columns=['record_id', 'payload'])
        for rid, p in zip(t.column('record_id').to_pylist(), t.column('payload').to_pylist()):
            if rid.split(':')[0] == r['key'] and p.get('sequence'):
                ds[H(norm(p['sequence']))] = 'deepstarr:' + os.path.basename(r['source_uri']) + ':' + rid.split(':')[-1]; n += 1
    per_file.append((r['source_uri'].split('xdc-cpt-v1/')[-1], r['records'], n)); n_records += n
bg = json.load(open(SV1))
json.dump({'deepstarr_valtest': ds, 'beacon_gue': bg}, open(out + '/protected/nuc_sha256.json.tmp', 'w'))
os.replace(out + '/protected/nuc_sha256.json.tmp', out + '/protected/nuc_sha256.json')
json.dump({'deepstarr_files': per_file, 'deepstarr_records_read': n_records, 'deepstarr_distinct_sha': len(ds), 'beacon_gue_distinct_sha': len(bg),
           'reviewer_list_for_comparison': '81,756 distinct deepstarr_valtest hashes in _review-t9-03/protected_hashes.json (not used as input)'},
          open(out + '/protected/registry_info.json', 'w'), indent=1)
print(per_file, len(ds), len(bg))
