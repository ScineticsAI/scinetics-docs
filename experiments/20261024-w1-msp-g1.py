#!/usr/bin/env python3
"""Native MSP spectrum boundaries and source-located candidate metadata."""

import argparse
from collections import Counter
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path

FILES = {
    'massbank-nist': Path('/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S22_massbank/2026.03/MassBank_NISTformat.msp'),
    'massbank-riken': Path('/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S22_massbank/2026.03/MassBank_RIKENformat.msp'),
    'gnps-all': Path('/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S24_gnps/20261019/ALL_GNPS.msp'),
    'gnps-library': Path('/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S24_gnps/20261019/GNPS-LIBRARY.msp'),
}
VERSION = 'w1-msp-native-v1'


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def records(src):
    with src.open('rb') as f:
        start = f.tell()
        raw = bytearray()
        ordinal = 0
        while line := f.readline():
            if not line.strip():
                if raw:
                    ordinal += 1
                    yield ordinal, start, f.tell() - len(line), bytes(raw)
                    raw.clear()
                start = f.tell()
            else:
                if not raw:
                    start = f.tell() - len(line)
                raw.extend(line)
        if raw:
            yield ordinal + 1, start, f.tell(), bytes(raw)


def parse(raw):
    fields = {}
    declared = None
    peaks = 0
    invalid_peaks = 0
    in_peaks = False
    replacement = False
    for line in raw.decode('utf-8', errors='replace').splitlines():
        if '\ufffd' in line:
            replacement = True
        if not in_peaks and ':' in line:
            key, value = line.split(':', 1)
            fields.setdefault(key.strip().lower(), []).append(value.strip())
            if key.strip().lower().replace('_', ' ') == 'num peaks':
                in_peaks = True
                try:
                    declared = int(value.strip())
                except ValueError:
                    declared = None
        elif in_peaks:
            tokens = line.split()
            if len(tokens) < 2:
                invalid_peaks += 1
                continue
            try:
                float(tokens[0]); float(tokens[1])
                peaks += 1
            except ValueError:
                invalid_peaks += 1
    chosen = {k: fields.get(k, []) for k in ('name', 'db#', 'inchikey', 'inchi', 'smiles', 'splash', 'num peaks')}
    has_name = bool(chosen['name'])
    status = 'candidate' if has_name and declared is not None and declared == peaks and invalid_peaks == 0 and not replacement else 'review'
    return chosen, declared, peaks, invalid_peaks, replacement, status


def main():
    p = argparse.ArgumentParser()
    p.add_argument('source', choices=FILES)
    p.add_argument('--out', required=True, type=Path)
    p.add_argument('--limit', type=int, default=0)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    src = FILES[args.source]
    source_sha = digest(src)
    dest = args.out / (args.source + '.native.jsonl.gz')
    counts = Counter()
    with gzip.open(dest, 'wt', encoding='utf-8') as f:
        for ordinal, start, end, raw in records(src):
            fields, declared, peaks, invalid, replacement, status = parse(raw)
            counts[status] += 1
            if declared != peaks:
                counts['peak_count_mismatch'] += 1
            if invalid:
                counts['invalid_peak_records'] += 1
            if replacement:
                counts['utf8_replacement_records'] += 1
            item = {'source_path': str(src), 'source_sha256': source_sha,
                    'ordinal': ordinal, 'byte_start': start, 'byte_end': end,
                    'raw_record_sha256': hashlib.sha256(raw).hexdigest(),
                    'fields': fields, 'declared_peaks': declared, 'parsed_peaks': peaks,
                    'invalid_peaks': invalid, 'utf8_replacement': replacement,
                    'status': status, 'rule_version': VERSION}
            f.write(json.dumps(item, ensure_ascii=False, sort_keys=True) + '\n')
            if args.limit and ordinal >= args.limit:
                break
    receipt = {'source': args.source, 'source_path': str(src), 'source_sha256': source_sha,
               'source_size': src.stat().st_size, 'output_path': str(dest),
               'output_sha256': digest(dest), 'counts': dict(counts),
               'records': counts['candidate'] + counts['review'], 'limit': args.limit,
               'completed_at': datetime.now(timezone.utc).isoformat(), 'rule_version': VERSION}
    (args.out / (args.source + '.receipt.json')).write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'source': args.source, 'records': receipt['records'], 'counts': receipt['counts']}))


if __name__ == '__main__':
    main()
