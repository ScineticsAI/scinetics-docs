#!/usr/bin/env python3
"""planted-string test of licreg_t907.names_nc_sa_nd: every variant must hit, the negatives must not; plus the verdicts of the current registry."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import licreg_t907 as L
pos = ['non commercial use only', 'non-commercial', 'noncommercial', 'Non Commercial', 'NON-COMMERCIAL research', 'share alike', 'share-alike', 'sharealike', 'Share Alike 4.0',
       'no derivatives', 'No Derivatives allowed', 'no derivs', 'No-Derivs', 'no derivative works', 'noderivs', 'CC BY-NC', 'CC-BY-NC-SA 4.0', 'CC BY-ND', 'licence: NC', 'SA', 'terms (ND)', 'by NC.', 'non_commercial']
neg = ['CC BY 4.0', 'the 2nd edition and sand', 'CC0', 'Ensembl data without restriction', 'commercial use permitted', 'derivative of nothing', 'unknown', 'NASA', 'SAN', 'snd']
bad = [p for p in pos if not L.names_nc_sa_nd(p)] + [n for n in neg if L.names_nc_sa_nd(n)]
print('positives', len(pos), 'negatives', len(neg), 'wrong:', bad)
reg = L.load_registry(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'item-license-registry.json'))
print(reg)
import tempfile, json
for p in pos:
    t = {'entries': [{'source_id': 'x', 'license_id': 'x', 'strictness': 3, 'recorded_terms': p}]}
    f = tempfile.NamedTemporaryFile('w', suffix='.json', delete=False); json.dump(t, f); f.close()
    assert L.load_registry(f.name)['x'][1] == 'HOLD', p
for n in neg:
    t = {'entries': [{'source_id': 'x', 'license_id': 'x', 'strictness': 3, 'recorded_terms': n}]}
    f = tempfile.NamedTemporaryFile('w', suffix='.json', delete=False); json.dump(t, f); f.close()
    assert L.load_registry(f.name)['x'][1] == 'ALLOW', n
print('load_registry verdicts: all', len(pos), 'positives HOLD, all', len(neg), 'negatives ALLOW')
assert not bad
