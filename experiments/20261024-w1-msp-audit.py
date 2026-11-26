#!/usr/bin/env python3
"""Independent source-span and peak-count audit for W1 MSP records."""

import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1')
OUT = ROOT / 'msp-full-v2'


def digest(path, algorithm='sha256'):
    h = hashlib.new(algorithm)
    with path.open('rb') as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def inspect(raw):
    headers = {}
    peaks = 0
    malformed = 0
    after_count = False
    for line in raw.decode('utf-8', 'replace').splitlines():
        if not after_count and ':' in line:
            key, value = line.split(':', 1)
            key = key.strip().lower()
            headers.setdefault(key, []).append(value.strip())
            if key.replace('_', ' ') == 'num peaks':
                after_count = True
        elif after_count:
            parts = line.split()
            try:
                float(parts[0]); float(parts[1]); peaks += 1
            except (IndexError, ValueError):
                malformed += 1
    declared = next((int(v[0]) for k, v in headers.items() if k.replace('_', ' ') == 'num peaks' and v[0].isdigit()), None)
    return headers, declared, peaks, malformed


def check(name, catalog, out):
    receipt = json.loads((out / (name + '.receipt.json')).read_text())
    src = Path(receipt['source_path'])
    algorithm, expected = catalog[str(src)]['latest_receipt_hash'].split(':', 1)
    if digest(src, algorithm) != expected or digest(src) != receipt['source_sha256']:
        raise AssertionError(f'{name}: source hash mismatch')
    output = Path(receipt['output_path'])
    if digest(output) != receipt['output_sha256']:
        raise AssertionError(f'{name}: output hash mismatch')
    counts = Counter()
    with src.open('rb') as source, gzip.open(output, 'rt', encoding='utf-8') as f:
        last_end = 0
        for ordinal, line in enumerate(f, 1):
            rec = json.loads(line)
            start, end = rec['byte_start'], rec['byte_end']
            if rec['ordinal'] != ordinal or start < last_end or end <= start or end > src.stat().st_size:
                raise AssertionError(f'{name}: invalid span/order at {ordinal}')
            source.seek(last_end)
            if source.read(start - last_end).strip():
                raise AssertionError(f'{name}: unaccounted source bytes at {ordinal}')
            source.seek(start)
            raw = source.read(end - start)
            if hashlib.sha256(raw).hexdigest() != rec['raw_record_sha256']:
                raise AssertionError(f'{name}: raw record hash mismatch at {ordinal}')
            fields, declared, peaks, bad = inspect(raw)
            selected = {k: fields.get(k, []) for k in rec['fields']}
            if selected != rec['fields'] or declared != rec['declared_peaks'] or peaks != rec['parsed_peaks'] or bad != rec['invalid_peaks']:
                raise AssertionError(f'{name}: field/peak mismatch at {ordinal}')
            expected_status = ('candidate' if fields.get('name') and declared is not None and
                               declared == peaks and bad == 0 and '\ufffd' not in raw.decode('utf-8', 'replace')
                               else 'review')
            if rec['status'] != expected_status:
                raise AssertionError(f'{name}: status mismatch at {ordinal}')
            counts[rec['status']] += 1
            last_end = end
        source.seek(last_end)
        if receipt['limit'] == 0 and source.read().strip():
            raise AssertionError(f'{name}: unaccounted source tail')
    if sum(counts.values()) != receipt['records'] or dict(counts) != {k:v for k,v in receipt['counts'].items() if k in ('candidate','review')}:
        raise AssertionError(f'{name}: receipt denominator mismatch')
    return {'source': name, 'records': receipt['records'], 'counts': dict(counts), 'result': 'PASS'}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, default=OUT)
    args = p.parse_args()
    catalog = {r['absolute_path']: r for r in map(json.loads, (ROOT / 'absolute-source-paths.jsonl').open())}
    names = ('massbank-nist','massbank-riken','gnps-all','gnps-library')
    report = [check(name, catalog, args.out) for name in names]
    (args.out / 'independent-audit.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(report, ensure_ascii=False))


if __name__ == '__main__':
    main()
