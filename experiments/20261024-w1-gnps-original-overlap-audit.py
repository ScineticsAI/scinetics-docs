#!/usr/bin/env python3
"""Independent complete replay of GNPS byte-identical record groups."""
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1')
OUT = ROOT / 'gnps-original-overlap-v1'


def digest(path):
    result = hashlib.sha256()
    with open(path, 'rb') as stream:
        while chunk := stream.read(4 * 1024 * 1024):
            result.update(chunk)
    return result.hexdigest()


def audit():
    r = json.loads((OUT / 'receipt.json').read_text())
    assert r['status'] == 'PRODUCED_NEEDS_INDEPENDENT_AUDIT'
    for stem in ('all', 'library', 'output'):
        assert digest(Path(r[f'{stem}_path'])) == r[f'{stem}_sha256']
    assert all(x['result'] == 'PASS' for x in json.loads((ROOT / 'msp-full-v2/independent-audit.json').read_text()))
    counts = Counter()
    library = defaultdict(list)
    with gzip.open(r['library_path'], 'rt') as stream:
        for line in stream:
            row = json.loads(line)
            counts['library_rows'] += 1
            library[row['raw_record_sha256']].append([row['ordinal'], row['byte_start'], row['byte_end']])
    all_hits = defaultdict(list)
    with gzip.open(r['all_path'], 'rt') as stream:
        for line in stream:
            row = json.loads(line)
            counts['all_rows'] += 1
            fingerprint = row['raw_record_sha256']
            if fingerprint in library:
                counts['all_matched_rows'] += 1
                all_hits[fingerprint].append([row['ordinal'], row['byte_start'], row['byte_end']])
    with gzip.open(r['output_path'], 'rt') as stream:
        for fingerprint in sorted(library):
            left = library[fingerprint]
            right = all_hits.get(fingerprint, ())
            if not right:
                counts['library_unmatched_rows'] += len(left)
                continue
            got = json.loads(next(stream))
            assert got == {'raw_record_sha256': fingerprint, 'library_locators': left, 'all_locators': right}
            counts['matched_hash_groups'] += 1
            counts['library_matched_rows'] += len(left)
            counts['source_record_candidate_pairs_if_expanded'] += len(left) * len(right)
            if len(left) > 1 or len(right) > 1:
                counts['ambiguous_multiplicity_groups'] += 1
        assert next(stream, None) is None
    counts['distinct_library_hashes'] = len(library)
    assert dict(counts) == r['counts'], (dict(counts), r['counts'])
    result = {'status': 'PASS', 'rule_version': r['rule_version'], 'counts': dict(counts),
              'output_sha256': r['output_sha256'], 'scope': 'both full independently audited G1 views'}
    (OUT / 'independent-audit.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    audit()
