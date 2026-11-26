#!/usr/bin/env python3
"""Keep MoleculeNet task rows and annotate RDKit structure parse candidates."""
import argparse
import gzip
import hashlib
import json
from collections import Counter
from pathlib import Path
from rdkit import Chem, RDLogger, rdBase
from rdkit.Chem import inchi

ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1')
G1 = ROOT / 'moleculenet-full-v1'
OUT = ROOT / 'moleculenet-structures-v1'
RULE = 'w1-moleculenet-rdkit-structure-v1'
RDLogger.DisableLog('rdApp.*')


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(8 << 20), b''):
            h.update(b)
    return h.hexdigest()


def classify(smiles):
    if smiles is None:
        return 'no_smiles_column', '', '', ''
    if not smiles.strip():
        return 'empty_smiles', '', '', ''
    try:
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return 'rdkit_parse_failed', '', '', ''
        canonical = Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True)
        key = inchi.MolToInchiKey(mol)
        if not key:
            return 'inchikey_failed', canonical, '', ''
        return 'candidate', canonical, key, ''
    except Exception as e:
        return 'rdkit_exception', '', '', type(e).__name__


def main():
    p = argparse.ArgumentParser()
    p.add_argument('name')
    p.add_argument('--limit', type=int, default=0)
    a = p.parse_args()
    assert '/' not in a.name and a.name.endswith('.native.jsonl.gz')
    assert json.loads((G1 / 'independent-audit.json').read_text())
    source = G1 / a.name
    assert source.is_file()
    destdir = OUT / ('pilot100' if a.limit else 'full')
    destdir.mkdir(parents=True, exist_ok=True)
    dest = destdir / a.name
    counts = Counter()
    with gzip.open(source, 'rt') as source_rows, gzip.open(dest, 'wt', encoding='utf-8') as output:
        for i, line in enumerate(source_rows, 1):
            row = json.loads(line)
            status, canonical, key, detail = classify(row.get('smiles_literal'))
            obj = {'rule_version': RULE, 'rdkit_version': rdBase.rdkitVersion,
                   'g1_path': str(source), 'g1_row_sha256': hashlib.sha256(line.encode()).hexdigest(),
                   'source_path': row['source_path'], 'source_sha256': row['source_sha256'],
                   'ordinal': row['ordinal'], 'smiles_literal': row.get('smiles_literal'),
                   'status': status, 'canonical_isomeric_smiles': canonical,
                   'computed_inchikey': key, 'detail': detail}
            output.write(json.dumps(obj, ensure_ascii=False, sort_keys=True) + '\n')
            counts['rows'] += 1
            counts[status] += 1
            if a.limit and i == a.limit:
                break
    receipt = {'status': 'PRODUCED_NEEDS_INDEPENDENT_AUDIT', 'name': a.name,
               'limit': a.limit, 'rule_version': RULE, 'rdkit_version': rdBase.rdkitVersion,
               'g1_path': str(source), 'g1_sha256': sha(source), 'output_path': str(dest),
               'output_sha256': sha(dest), 'counts': dict(counts)}
    (destdir / (a.name + '.receipt.json')).write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    main()
