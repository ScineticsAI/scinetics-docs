#!/usr/bin/env python3
"""Independently rebuild and compare every exact native GNPS/ChEBI key edge."""
import argparse
import gzip
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1')
PATTERN = re.compile(r'[A-Z]{14}-[A-Z]{10}-[A-Z]\Z')


def digest(path):
    result = hashlib.sha256()
    with open(path, 'rb') as stream:
        while True:
            data = stream.read(4 * 1024 * 1024)
            if not data:
                return result.hexdigest()
            result.update(data)


def key_of(fields, name):
    values = fields.get(name, [])
    if len(values) != 1:
        return None
    value = values[0].strip()
    return value if PATTERN.fullmatch(value) else None


def audit(label):
    directory = ROOT / f'gnps-chebi-key-v1/{label}'
    receipt = json.loads((directory / 'receipt.json').read_text())
    assert receipt['status'] == 'PRODUCED_NEEDS_INDEPENDENT_AUDIT'
    assert digest(Path(receipt['chebi_path'])) == receipt['chebi_sha256']
    assert digest(Path(receipt['edge_path'])) == receipt['edge_sha256']
    for path, expected in zip(receipt['gnps_paths'], receipt['gnps_sha256'], strict=True):
        assert digest(Path(path)) == expected
    assert json.loads((ROOT / 'chebi-full-v1/independent-audit.json').read_text())['views']['chebi.sdf.gz']['result'] == 'PASS'
    assert all(item['result'] == 'PASS' for item in json.loads((ROOT / 'msp-full-v2/independent-audit.json').read_text()))
    by_key = defaultdict(list)
    counts = Counter()
    with gzip.open(receipt['chebi_path'], 'rt') as source:
        for line in source:
            item = json.loads(line)
            counts['chebi_rows'] += 1
            value = key_of(item['fields'], 'INCHIKEY') if item['status'] == 'candidate' else None
            if value is None:
                counts['chebi_invalid_or_missing_key_rows'] += 1
            else:
                counts['chebi_valid_key_rows'] += 1
                by_key[value].append((item['source_id'], item['ordinal'], item['raw_record_sha256']))
    assert counts['chebi_rows'] == 199794
    with gzip.open(receipt['edge_path'], 'rt') as actual:
        for path in receipt['gnps_paths']:
            name = Path(path).name.removesuffix('.native.jsonl.gz')
            with gzip.open(path, 'rt') as source:
                for line in source:
                    item = json.loads(line)
                    if receipt['limit_per_gnps_source'] and counts[f'{name}_rows'] >= receipt['limit_per_gnps_source']:
                        break
                    counts[f'{name}_rows'] += 1
                    value = key_of(item['fields'], 'inchikey') if item['status'] == 'candidate' else None
                    if value is None:
                        counts[f'{name}_invalid_or_missing_key'] += 1
                        continue
                    counts[f'{name}_valid_key'] += 1
                    candidates = by_key.get(value, ())
                    if candidates:
                        counts[f'{name}_matched_records'] += 1
                    for chebi_id, chebi_ordinal, chebi_sha in candidates:
                        got = json.loads(next(actual))
                        want = {'rule_version': receipt['rule_version'], 'relation': 'native_inchikey_exact_candidate',
                                'inchikey': value, 'gnps_source': name,
                                'gnps_source_path': item['source_path'], 'gnps_source_sha256': item['source_sha256'],
                                'gnps_ordinal': item['ordinal'], 'gnps_byte_start': item['byte_start'],
                                'gnps_byte_end': item['byte_end'], 'gnps_record_sha256': item['raw_record_sha256'],
                                'chebi_id': chebi_id, 'chebi_ordinal': chebi_ordinal,
                                'chebi_record_sha256': chebi_sha}
                        assert got == want, (name, item['ordinal'], got, want)
                        counts['candidate_edges'] += 1
        assert next(actual, None) is None, 'unreconciled extra edges'
    assert dict(counts) == receipt['counts'], (dict(counts), receipt['counts'])
    result = {'status': 'PASS', 'counts': dict(counts), 'rule_version': receipt['rule_version'],
              'edge_sha256': receipt['edge_sha256'], 'source': 'independent G1 re-projection and edge comparison'}
    (directory / 'independent-audit.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('label', choices=['pilot', 'full'])
    audit(parser.parse_args().label)
