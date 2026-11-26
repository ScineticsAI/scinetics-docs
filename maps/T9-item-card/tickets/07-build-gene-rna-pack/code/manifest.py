#!/usr/bin/env python3
"""T9-07 manifest: inputs, code hashes, seed, and every file of the main build with rows and sha256 (control trees listed without hashes). Written last.
usage: manifest.py --out OUT"""
import argparse, glob, hashlib, json, os, time
import pyarrow.parquet as pq
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); a = ap.parse_args(); O = a.out
H = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
HERE = os.path.dirname(os.path.abspath(__file__))
main_dirs = ['items-main', 'facets-main', 'coverage-main', 'coverage-v1', 'coverage-final', 'coverage-final-r2', 'coverage-v1-r2', 'events-main', 'tokens-main', 'stats-main', 'patch', 'items-patch', 'facets-patch', 'stats-patch', 'events-patch', 'protected', 'side']
files = {}
for d in main_dirs:
    for p in sorted(glob.glob('%s/%s/**/*' % (O, d), recursive=True)):
        if os.path.isfile(p) and 'uniprot_x' not in p and not p.endswith('.tmp'):
            rel = os.path.relpath(p, O)
            e = {'bytes': os.path.getsize(p), 'sha256': H(p)}
            if p.endswith('.parquet'):
                e['rows'] = pq.ParquetFile(p).metadata.num_rows
            files[rel] = e
p = O + '/checks.json'
files['checks.json'] = {'bytes': os.path.getsize(p), 'sha256': H(p)}
controls = {d: len(glob.glob('%s/%s/**/*.parquet' % (O, d), recursive=True)) for d in ('items-smoke', 'items-rebuild', 'items-seedctl', 'items-licctl', 'items-postedit')}
code = {os.path.basename(p): H(p) for p in sorted(glob.glob(HERE + '/*.py'))}
reg = os.path.join(os.path.dirname(HERE), 'item-license-registry.json')
man = {'build_id': 't9-07-gene-rna-20261111', 'seed': 20261111, 'written_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
       'inputs': {'l1_catalog': '/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/nas4-supplemental.parquet (v2 units; reader.py falls back to v2)',
                  'l1_units': {'rnacentral': '/nas/nas3/users/wzc/datasets/nas4-supplemental/l1/20261101/input-9648aba423ff66ac', 'silva_ssu': '.../input-599cc951defbabc8', 'silva_lsu': '.../input-21414b5e6a35aa65',
                               'ensembl_gtf': '/nas/nas6/users/wzc/datasets/nas4-supplemental/l1/20261103-night/input-f4301b154031bee98c9a*', 'ensembl_cdna': '.../20261101/input-4e1da794434cd9b1',
                               'ensembl_ncrna': '.../20261101/input-7d9b89c805173172', 'ensembl_dna': '.../20261102-schema-v2-scale/input-f7cbc93039e4ce374f4c*'},
                  'uniprot_l1_v3_units': '/nas/nas3/users/wzc/datasets/_catalog/l1-v3/units.parquet (uniprot-swiss-prot, uniprot-trembl xrefs)',
                  'bridge': '/nas/nas6/users/wzc/datasets/_l2_bridges/20261111-t907-gene-rna (new, additive)',
                  'screen_v1': '/nas/nas3/users/wzc/datasets/three-pools-v1/screen-v1/protected (read only)'},
       'code_sha256': code, 'licence_registry': {'path': reg, 'sha256': H(reg)}, 'files': files, 'control_trees_parquet_file_counts': controls}
tmp = O + '/manifest.json.tmp'; json.dump(man, open(tmp, 'w'), indent=1); os.replace(tmp, O + '/manifest.json')
print(len(files), 'files', controls)
