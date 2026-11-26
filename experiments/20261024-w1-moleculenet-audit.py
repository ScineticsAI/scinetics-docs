#!/usr/bin/env python3
"""Independent positional CSV and output audit for W1 MoleculeNet."""

import csv
import gzip
import hashlib
from itertools import zip_longest
import json
from pathlib import Path

ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1')
OUT = ROOT / 'moleculenet-full-v1'


def digest(path, algorithm):
    h = hashlib.new(algorithm)
    with path.open('rb') as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def source_rows(path):
    op = gzip.open if path.suffix == '.gz' else open
    with op(path, 'rt', encoding='utf-8', errors='replace', newline='') as f:
        reader = csv.reader(f)
        header = next(reader)
        yield header, None
        for row in reader:
            if row:
                yield row, reader.line_num


def main():
    csv.field_size_limit(32 * 1024 * 1024)
    catalog = {r['absolute_path']: r for r in map(json.loads, (ROOT / 'absolute-source-paths.jsonl').open())}
    results = []
    for receipt_path in sorted(OUT.glob('*.receipt.json')):
        receipt = json.loads(receipt_path.read_text())
        src = Path(receipt['source_path'])
        alg, expected = catalog[str(src)]['latest_receipt_hash'].split(':', 1)
        if digest(src, alg) != expected or digest(src, 'sha256') != receipt['source_sha256']:
            raise AssertionError(f'{src.name}: source hash mismatch')
        dest = Path(receipt['output_path'])
        if digest(dest, 'sha256') != receipt['output_sha256']:
            raise AssertionError(f'{src.name}: output hash mismatch')
        with gzip.open(dest, 'rt', encoding='utf-8') as out:
            entries = (json.loads(line) for line in out)
            rows = source_rows(src)
            header, _ = next(rows)
            if header != receipt['headers']:
                raise AssertionError(f'{src.name}: header order mismatch')
            smiles_pos = [i for i, name in enumerate(header) if name == 'smiles']
            smiles_index = smiles_pos[0] if len(smiles_pos) == 1 else None
            n = 0
            for src_pair, rec in zip_longest(rows, entries):
                if src_pair is None or rec is None:
                    raise AssertionError(f'{src.name}: source/output length differs at {n}')
                values, physical_end = src_pair
                n += 1
                if (rec['ordinal'] != n or rec['raw_values'] != values or
                    rec['physical_end_line'] != physical_end or rec['smiles_index'] != smiles_index or
                    rec['smiles_literal'] != (values[smiles_index] if smiles_index is not None and len(values) > smiles_index else None)):
                    raise AssertionError(f'{src.name}: row mismatch at {n}')
            if n != receipt['records']:
                raise AssertionError(f'{src.name}: receipt count mismatch')
        results.append({'file': src.name, 'records': n, 'result': 'PASS', 'duplicate_headers': receipt['duplicate_header_names']})
    report = {'files': len(results), 'records': sum(x['records'] for x in results), 'results': results,
              'boundary': 'Positional raw CSV to G1 fields, hashes and counts; no assay semantic or structure identity acceptance.'}
    (OUT / 'independent-audit.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'files': report['files'], 'records': report['records']}))


if __name__ == '__main__':
    main()
