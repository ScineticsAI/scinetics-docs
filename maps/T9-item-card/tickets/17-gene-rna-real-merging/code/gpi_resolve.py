#!/usr/bin/env python3
"""T9-17 (e): do the GPI objects resolve to UniProt L1 records (T9-10 accession maps)?  Every 8th GPI part (n = parts used is printed), all rows of those parts.
usage: gpi_resolve.py RESULT.json"""
import glob, json, os, sys, collections
T10 = '/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/10-protein-bridge-facets/code'
sys.path.insert(0, T10)
import numpy as np, pyarrow.parquet as pq
import extlib as X
su = pq.read_table('/nas/nas6/users/wzc/datasets/training-items-v1/t9-10-prot-facets-20261111/src_units.parquet').to_pylist()
u = [r for r in su if r['rule'].startswith('out:gpi')][0]['output']
fs = sorted(glob.glob(u + '/records/part-*.parquet'))[::8]
M = X.Maps(); C = collections.Counter(); names = {X.R_PRIM: 'primary', X.R_SEC: 'secondary', X.R_NOTFOUND: 'not_found', X.R_AMBIG: 'ambiguous', X.R_ISO: 'isoform', X.R_NOID: 'no_id'}
for f in fs:
    t = pq.read_table(f, columns=['payload']).column('payload').to_pylist()
    ids = [p['fields']['field_2'] for p in t if not p['fields']['field_1'].startswith('!') and p['source_field_count'] >= 9]
    rule, _, _ = M.resolve(ids)
    for k, c in zip(*np.unique(rule, return_counts=True)): C[names[int(k)]] += int(c)
o = {'parts_used': len(fs), 'rows': sum(C.values()), 'resolution': dict(C)}
json.dump(o, open(sys.argv[1], 'w'), indent=1); print(o)
