#!/usr/bin/env python3
"""Supplement MoleculeNet BACE's explicit `mol` SMILES column."""
import argparse
import csv
import gzip
import hashlib
import json
from collections import Counter
from pathlib import Path
from rdkit import Chem, RDLogger, rdBase
from rdkit.Chem import inchi

G1 = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/moleculenet-full-v1/bace.csv.native.jsonl.gz')
OUT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/moleculenet-bace-mol-v1')
RULE = 'w1-moleculenet-bace-explicit-mol-v1'
RDLogger.DisableLog('rdApp.*')


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while chunk := f.read(4 << 20):
            h.update(chunk)
    return h.hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--limit', type=int, default=0)
    a = p.parse_args()
    folder = OUT / ('pilot100' if a.limit else 'full')
    folder.mkdir(parents=True, exist_ok=True)
    with gzip.open(G1, 'rt') as source:
        first = json.loads(source.readline())
    original = Path(first['source_path'])
    with open(original, newline='') as f:
        header = next(csv.reader(f))
    assert header[0] == 'mol'
    counts = Counter()
    dest = folder / 'rows.jsonl.gz'
    with gzip.open(G1, 'rt') as source, gzip.open(dest, 'wt') as output:
        for i, line in enumerate(source, 1):
            row = json.loads(line)
            assert row['smiles_index'] is None and row['smiles_literal'] is None
            smiles = row['raw_values'][0]
            status, canonical, key, detail = 'candidate', '', '', ''
            if not smiles.strip():
                status = 'empty_mol'
            else:
                try:
                    mol = Chem.MolFromSmiles(smiles)
                    if mol is None:
                        status = 'rdkit_parse_failed'
                    else:
                        canonical = Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True)
                        key = inchi.MolToInchiKey(mol)
                        if not key:
                            status = 'inchikey_failed'
                except Exception as e:
                    status, canonical, key, detail = 'rdkit_exception', '', '', type(e).__name__
            record = {'rule_version': RULE, 'rdkit_version': rdBase.rdkitVersion,
                      'g1_row_sha256': hashlib.sha256(line.encode()).hexdigest(),
                      'source_path': row['source_path'], 'source_sha256': row['source_sha256'],
                      'ordinal': row['ordinal'], 'source_smiles_column': 'mol',
                      'source_smiles_column_index': 0, 'smiles_literal': smiles,
                      'status': status, 'canonical_isomeric_smiles': canonical,
                      'computed_inchikey': key, 'detail': detail}
            output.write(json.dumps(record, sort_keys=True, ensure_ascii=False) + '\n')
            counts['rows'] += 1
            counts[status] += 1
            if a.limit and i == a.limit:
                break
    receipt = {'status': 'PRODUCED_NEEDS_INDEPENDENT_AUDIT', 'rule_version': RULE,
               'limit': a.limit, 'source_path': str(original), 'source_sha256': sha(original),
               'g1_path': str(G1), 'g1_sha256': sha(G1), 'output_path': str(dest),
               'output_sha256': sha(dest), 'rdkit_version': rdBase.rdkitVersion,
               'counts': dict(counts)}
    (folder / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    main()
