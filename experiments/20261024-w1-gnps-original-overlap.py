#!/usr/bin/env python3
"""Group exact raw-record SHA overlap between the two audited GNPS MSP views."""
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1')
SOURCE = ROOT / 'msp-full-v2'
OUT = ROOT / 'gnps-original-overlap-v1'


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(8 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def locator(row):
    return [row['ordinal'], row['byte_start'], row['byte_end']]


def main():
    assert all(r['result'] == 'PASS' for r in json.loads((SOURCE / 'independent-audit.json').read_text()))
    OUT.mkdir(exist_ok=True)
    library_path = SOURCE / 'gnps-library.native.jsonl.gz'
    all_path = SOURCE / 'gnps-all.native.jsonl.gz'
    library = defaultdict(list)
    counts = Counter()
    with gzip.open(library_path, 'rt') as source:
        for line in source:
            row = json.loads(line)
            counts['library_rows'] += 1
            library[row['raw_record_sha256']].append(locator(row))
    matched = defaultdict(list)
    with gzip.open(all_path, 'rt') as source:
        for line in source:
            row = json.loads(line)
            counts['all_rows'] += 1
            key = row['raw_record_sha256']
            if key in library:
                matched[key].append(locator(row))
                counts['all_matched_rows'] += 1
    assert counts['library_rows'] == 16100 and counts['all_rows'] == 2090500
    output = OUT / 'overlap-groups.jsonl.gz'
    with gzip.open(output, 'wt') as sink:
        for key in sorted(library):
            lib_rows = library[key]
            all_rows = matched.get(key, ())
            if not all_rows:
                counts['library_unmatched_rows'] += len(lib_rows)
                continue
            counts['matched_hash_groups'] += 1
            counts['library_matched_rows'] += len(lib_rows)
            counts['source_record_candidate_pairs_if_expanded'] += len(lib_rows) * len(all_rows)
            if len(lib_rows) > 1 or len(all_rows) > 1:
                counts['ambiguous_multiplicity_groups'] += 1
            sink.write(json.dumps({'raw_record_sha256': key, 'library_locators': lib_rows,
                                   'all_locators': all_rows}, sort_keys=True) + '\n')
    counts['distinct_library_hashes'] = len(library)
    receipt = {'status': 'PRODUCED_NEEDS_INDEPENDENT_AUDIT', 'rule_version': 'gnps-original-body-sha-overlap-v1',
               'library_path': str(library_path), 'library_sha256': sha(library_path),
               'all_path': str(all_path), 'all_sha256': sha(all_path),
               'output_path': str(output), 'output_sha256': sha(output), 'counts': dict(counts)}
    (OUT / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({'status': receipt['status'], 'counts': receipt['counts']}))


if __name__ == '__main__':
    main()
