#!/usr/bin/env python3
"""Independent row-by-row audit of the first W1 rule projections."""

import csv
import gzip
import hashlib
import json
from itertools import zip_longest
from pathlib import Path

ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1')
OUT = ROOT / 'native-v1'


def digest(path, algorithm='sha256'):
    h = hashlib.new(algorithm)
    with path.open('rb') as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def source_records(source, path):
    if source == 'rhea':
        with path.open(newline='') as f:
            for line in f:
                parts = line.rstrip('\r\n').split('\t')
                yield parts
    else:
        with path.open(newline='') as f:
            yield from csv.DictReader(f)


def check(source, path_catalog):
    receipt = json.loads((OUT / f'{source}.receipt.json').read_text())
    src = Path(receipt['source_path'])
    catalog = path_catalog[str(src)]
    catalog_hash = catalog['latest_receipt_hash']
    algorithm, expected = catalog_hash.split(':', 1)
    if expected != digest(src, algorithm) or receipt['source_sha256'] != digest(src):
        raise AssertionError(f'{source}: source digest differs from W1 G0')
    output = OUT / f'{source}.native.jsonl.gz'
    if receipt['output_sha256'] != digest(output):
        raise AssertionError(f'{source}: output digest mismatch')
    counts = {'candidate': 0, 'review': 0}
    with gzip.open(output, 'rt', encoding='utf-8') as f:
        records = (json.loads(line) for line in f)
        for ordinal, pair in enumerate(zip_longest(source_records(source, src), records), 1):
            raw, rec = pair
            if raw is None or rec is None:
                raise AssertionError(f'{source}: output/source row count differs at {ordinal}')
            if rec['ordinal'] != ordinal or rec['source_sha256'] != receipt['source_sha256'] or rec['source_path'] != str(src):
                raise AssertionError(f'{source}: source locator mismatch at {ordinal}')
            if source == 'rhea':
                rid, reaction = raw
                left, right = reaction.split('>>')
                expect = [(side, pos, token) for side, text in (('left', left), ('right', right))
                          for pos, token in enumerate(text.split('.'), 1)]
                actual = [(x['side'], x['position'], x['smiles_literal']) for x in rec['participants']]
                if rec['rhea_id'] != rid or rec['reaction_smiles'] != reaction or actual != expect:
                    raise AssertionError(f'rhea: native value or participant mismatch at {ordinal}')
            elif rec['raw_fields'] != raw or rec['source_id'] != raw['ID']:
                raise AssertionError(f'aqsol: native field mismatch at {ordinal}')
            counts[rec['status']] += 1
    if counts != receipt['counts'] or sum(counts.values()) != receipt['source_records']:
        raise AssertionError(f'{source}: receipt accounting differs')
    return {'source': source, 'counts': counts, 'source_sha256': receipt['source_sha256'],
            'output_sha256': receipt['output_sha256'], 'result': 'PASS'}


def main():
    catalog = {r['absolute_path']: r for r in map(json.loads, (ROOT / 'absolute-source-paths.jsonl').open())}
    result = [check(source, catalog) for source in ('rhea', 'aqsol')]
    (OUT / 'independent-audit.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
