#!/usr/bin/env python3
"""Re-read BACE G1 and source header; independently recompute `mol` parse."""
import argparse
import csv
import gzip
import hashlib
import json
from collections import Counter
from pathlib import Path
from rdkit import Chem, RDLogger, rdBase
from rdkit.Chem import inchi

OUT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/moleculenet-bace-mol-v1')
RDLogger.DisableLog('rdApp.*')


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(4 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--limit', type=int, default=0)
    a = p.parse_args()
    folder = OUT / ('pilot100' if a.limit else 'full')
    receipt = json.loads((folder / 'receipt.json').read_text())
    original = Path(receipt['source_path'])
    g1 = Path(receipt['g1_path'])
    output = Path(receipt['output_path'])
    assert sha(original) == receipt['source_sha256']
    assert sha(g1) == receipt['g1_sha256']
    assert sha(output) == receipt['output_sha256']
    assert rdBase.rdkitVersion == receipt['rdkit_version']
    with original.open(newline='') as f:
        assert next(csv.reader(f))[0] == 'mol'
    counts = Counter()
    with gzip.open(g1, 'rt') as source, gzip.open(output, 'rt') as target:
        for i, line in enumerate(source, 1):
            obj = json.loads(line)
            row = json.loads(target.readline())
            assert obj['smiles_index'] is None and obj['smiles_literal'] is None
            smiles = obj['raw_values'][0]
            assert row['smiles_literal'] == smiles
            assert row['source_smiles_column'] == 'mol' and row['source_smiles_column_index'] == 0
            assert row['g1_row_sha256'] == hashlib.sha256(line.encode()).hexdigest()
            assert row['source_path'] == str(original) and row['source_sha256'] == obj['source_sha256']
            assert row['ordinal'] == obj['ordinal']
            status, canonical, key, detail = 'candidate', '', '', ''
            if not smiles.strip():
                status = 'empty_mol'
            else:
                try:
                    molecule = Chem.MolFromSmiles(smiles)
                    if molecule is None:
                        status = 'rdkit_parse_failed'
                    else:
                        canonical = Chem.MolToSmiles(molecule, canonical=True, isomericSmiles=True)
                        key = inchi.MolToInchiKey(molecule)
                        if not key:
                            status = 'inchikey_failed'
                except Exception as exc:
                    status, canonical, key, detail = 'rdkit_exception', '', '', type(exc).__name__
            assert (row['status'], row['canonical_isomeric_smiles'], row['computed_inchikey'], row['detail']) == (status, canonical, key, detail), i
            counts['rows'] += 1
            counts[status] += 1
            if a.limit and i == a.limit:
                break
        assert not target.readline()
    assert dict(counts) == receipt['counts']
    result = {'status': 'PASS', 'limit': a.limit, 'counts': dict(counts),
              'source_sha256': receipt['source_sha256'], 'output_sha256': receipt['output_sha256'],
              'rdkit_version': rdBase.rdkitVersion}
    (folder / 'independent-audit.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
