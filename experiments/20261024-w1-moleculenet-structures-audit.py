#!/usr/bin/env python3
"""Independently recompute every MoleculeNet RDKit structure annotation."""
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
RDLogger.DisableLog('rdApp.*')


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        while block := f.read(4 << 20):
            h.update(block)
    return h.hexdigest()


def redo(smiles):
    if smiles is None:
        return ('no_smiles_column', '', '', '')
    if not smiles.strip():
        return ('empty_smiles', '', '', '')
    try:
        molecule = Chem.MolFromSmiles(smiles)
        if molecule is None:
            return ('rdkit_parse_failed', '', '', '')
        canonical = Chem.MolToSmiles(molecule, canonical=True, isomericSmiles=True)
        key = inchi.MolToInchiKey(molecule)
        if not key:
            return ('inchikey_failed', canonical, '', '')
        return ('candidate', canonical, key, '')
    except Exception as exc:
        return ('rdkit_exception', '', '', type(exc).__name__)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('name')
    p.add_argument('--limit', type=int, default=0)
    a = p.parse_args()
    assert '/' not in a.name and a.name.endswith('.native.jsonl.gz')
    input_name = a.name.removesuffix('.native.jsonl.gz')
    g1_audit = json.loads((G1 / 'independent-audit.json').read_text())
    assert any(x['file'] == input_name and x['result'] == 'PASS' for x in g1_audit['results'])
    folder = OUT / ('pilot100' if a.limit else 'full')
    receipt = json.loads((folder / (a.name + '.receipt.json')).read_text())
    source = Path(receipt['g1_path'])
    dest = Path(receipt['output_path'])
    assert digest(source) == receipt['g1_sha256']
    assert digest(dest) == receipt['output_sha256']
    assert receipt['rdkit_version'] == rdBase.rdkitVersion
    counts = Counter()
    with gzip.open(source, 'rt') as original, gzip.open(dest, 'rt') as produced:
        for i, line in enumerate(original, 1):
            raw = json.loads(line)
            out_line = produced.readline()
            assert out_line, f'missing output {a.name}:{i}'
            got = json.loads(out_line)
            expected_status, expected_smiles, expected_key, expected_detail = redo(raw.get('smiles_literal'))
            assert got['g1_row_sha256'] == hashlib.sha256(line.encode()).hexdigest()
            assert got['source_path'] == raw['source_path']
            assert got['source_sha256'] == raw['source_sha256']
            assert got['ordinal'] == raw['ordinal']
            assert got['smiles_literal'] == raw.get('smiles_literal')
            assert (got['status'], got['canonical_isomeric_smiles'], got['computed_inchikey'], got['detail']) == (
                expected_status, expected_smiles, expected_key, expected_detail), (a.name, i)
            counts['rows'] += 1
            counts[expected_status] += 1
            if a.limit and i == a.limit:
                break
        assert not produced.readline(), 'extra output records'
    assert dict(counts) == receipt['counts'], (dict(counts), receipt['counts'])
    verdict = {'status': 'PASS', 'name': a.name, 'limit': a.limit, 'counts': dict(counts),
               'g1_sha256': receipt['g1_sha256'], 'output_sha256': receipt['output_sha256'],
               'rdkit_version': rdBase.rdkitVersion}
    (folder / (a.name + '.independent-audit.json')).write_text(json.dumps(verdict, indent=2) + '\n')
    print(json.dumps(verdict))


if __name__ == '__main__':
    main()
