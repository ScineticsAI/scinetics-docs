#!/usr/bin/env python3
"""T9-17: manifest.json of the output directory: code hashes, inputs (explicit L1 paths and catalog), recipe constants, file counts/bytes per tree, sha256 of every file of the final trees (items-rb, members-rb, links-rb, ledger-rb, items-main, coverage-t917).  usage: manifest17.py OUT"""
import glob, hashlib, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import c17, rnalib17 as RL
out = sys.argv[1]
def h(p):
    m = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 24), b''): m.update(b)
    return m.hexdigest()
code = {os.path.basename(p): h(p) for p in sorted(glob.glob(HERE + '/*.py'))}
trees = {}
for d in sorted(os.listdir(out)):
    p = os.path.join(out, d)
    if os.path.isdir(p):
        n = b = 0
        for r, _, fs in os.walk(p):
            for f in fs: n += 1; b += os.path.getsize(os.path.join(r, f))
        trees[d] = {'files': n, 'bytes': b}
files = {}
for t in ('items-f', 'members-f', 'links-f', 'ledger-f', 'events-f', 'items-frb', 'items-gf', 'items-gfrb', 'facets-gf', 'coverage-t917', 'patch'):
    for p in sorted(glob.glob('%s/%s/**/*.parquet' % (out, t), recursive=True)): files[os.path.relpath(p, out)] = h(p)
man = {'build_id': 't9-17-gene-rna-merge-20261112', 'seed': c17.SEED, 'written_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'licence_use': 'internal non-commercial research only (tags CLEAN_ALLOW per record source: item-license-registry.t917.json)',
       'FINAL_SET': {'rna-pack v2': {'items': 'items-f/rna-pack-v2', 'members': 'members-f', 'links': 'links-f', 'ledger': 'ledger-f', 'events': 'events-f', 'tokens': 'tokens-f', 'stats': 'stats-f', 'same_seed_rebuild': 'frb (items-frb, members-frb, ...)'},
                     'gene-pack v3': {'items': 'items-gf/B/gene-pack-v3', 'facets': 'facets-gf', 'events': 'events-gf', 'stats': 'stats-gf', 'same_seed_rebuild': 'gfrb', 'patch_lists': 'patch/gene_v3_changed.parquet, patch/gene_v3_deductions.parquet'},
                     'rfam-family v1': {'items': 'items-f/rfam-family-v1', 'same_seed_rebuild': 'frb'}, 'ledger': 'coverage-t917 (built from ledger-f)'},
       'SUPERSEDED_INTERIM_NOT_FINAL': {'rna-pack v2 cap 32 (tag main)': 'items-main', 'rna-pack v2 cap 256 (tag cap256)': 'items-cap256', 'rna-pack v2 cap 2048 first build (tag cap2048; recipe hash of rnalib17.py before the taxonomy edit)': 'items-cap2048',
                                        'rna-pack v2 cap 2048 rebuild without SILVA taxonomy in member lines (tag rb)': 'items-rb', 'rna-pack v2 cap 8192 buckets 0-31 except 10 (tag cap8192, sensitivity)': 'items-cap8192',
                                        'gene-pack v3 built on links-cap2048 / links-rb (tags main, rb)': 'items-main/B/gene-pack-v3, items-rb/B/gene-pack-v3', 'rfam-family with 0 nt lengths (tags main, rb)': 'items-main/rfam-family-v1, items-rb/rfam-family-v1',
                                        'note': 'kept for the user to review and delete; not deleted by this ticket'},
       'recipes': {'rna-pack v2': 'rnalib17.py + rna_pass2.py', 'rfam-family v1': 'rnalib17.py + build_rfam.py', 'gene-pack v3': 'genelib3.py + build_gene3.py (generated from T9-07 build_gene.py by mk_build_gene3.py)'},
       'recipe_constants': {'REP_CAP': RL.REP_CAP, 'SUB_FRAC': RL.SUB_FRAC, 'LEN_FRAC': RL.LEN_FRAC, 'HEAD_K': RL.HEAD_K, 'MEMBER_LIST_CAP': RL.MEMBER_LIST_CAP, 'LINK_CAP': RL.LINK_CAP, 'FAM_CAP': RL.FAM_CAP},
       'inputs': {'rnacentral_unit': c17.B1 + 'input-9648aba423ff66ac', 'silva_ssu_unit': c17.B1 + 'input-599cc951defbabc8', 'silva_lsu_unit': c17.B1 + 'input-21414b5e6a35aa65', 'ensembl_cdna_unit': c17.B1 + 'input-4e1da794434cd9b1',
                  'ensembl_ncrna_unit': c17.B1 + 'input-7d9b89c805173172', 'rfam_region_unit': c17.RFAM_REG, 'rfam_cm_unit': c17.RFAM_CM, 'uniprot_xrefs_catalog_used': c17.UNITS_V3 + ' (explicit path; /nas/nas3/.../_catalog/l1-v3 symlink target at run time: ' + os.path.realpath(os.path.dirname(c17.UNITS_V3)) + ')',
                  'uniprot_record_reader': '/nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3/reader.py (gene_bridge2.py, default catalog resolution at run time)', 'v2_units_read_directly': 'record layout v2 parquet parts, no catalog', 't907_pack': c17.OUT07, 'protected_registry': c17.OUT07 + '/protected/'},
       'bridge_dir': c17.BR, 'trees': trees, 'code_sha256': code, 'file_sha256': files}
json.dump(man, open(out + '/manifest.json', 'w'), indent=1); print(len(files), 'files hashed')
