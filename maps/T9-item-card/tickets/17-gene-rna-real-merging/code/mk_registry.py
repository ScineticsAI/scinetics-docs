#!/usr/bin/env python3
"""T9-17: item-layer licence registry of this ticket (../item-license-registry.t917.json).  Strings are read from the T9-13 retag table and the T9-13 evidence copies, not typed.
Rule (user decision 2026-11-12, map Decisions so far): CLEAN_ALLOW where permissive terms were found, else INTERNAL_RESEARCH_USER_APPROVED; never HOLD for licence reasons."""
import json, os, re, datetime
H = os.path.dirname(os.path.abspath(__file__))
T13 = H + '/../../13-licence-verification'
rt = json.load(open('/nas/nas6/users/wzc/datasets/training-items-v1/t9-07-gene-rna-20261111/license_retag_t913/pack_retag.json'))['sources']
by = {}
for key, src in (('ensembl', 'G01'), ('rnacentral', 'G02'), ('silva', 'G03'), ('uniprot', 'P01')):
    e = rt[src]
    by[key] = {'tag': e['tag_class'], 'license_string': e['license_string'], 'evidence': e['evidence'], 'source_row': 'pack_retag.json:' + src}
raw = open(T13 + '/evidence/rfam_copying.raw', errors='replace').read()
m = re.search(r'Rfam is freely available under the Creative Commons Zero \("CC0"\)\s*licence\.', raw)
assert m, 'Rfam licence sentence not found in the saved copy'
st = os.stat(T13 + '/evidence/rfam_copying.raw')
by['rfam'] = {'tag': 'CLEAN_ALLOW', 'license_string': re.sub(r'\s+', ' ', m.group(0)),
              'evidence': 'https://ftp.ebi.ac.uk/pub/databases/Rfam/CURRENT/COPYING (saved copy 13-licence-verification/evidence/rfam_copying.raw, file time %s UTC; URL from 13-licence-verification/code/urls6.txt)'
                          % datetime.datetime.utcfromtimestamp(st.st_mtime).strftime('%Y-%m-%dT%H:%M:%SZ'),
              'source_row': 'not a row of the T9-13 table; evidence file only'}
reg = {'ticket': 'T9-17', 'licence_use': 'internal non-commercial research only', 'by_source': by,
       'note': 'Item-layer registry only; R6 and the T1-19 registry are not edited. No source here is HOLD. HGNC and NCBI Gene identifiers are used as identifiers only (no HGNC/NCBI text enters a body).'}
json.dump(reg, open(H + '/../item-license-registry.t917.json', 'w'), indent=1); print(json.dumps({k: v['tag'] for k, v in by.items()}))
