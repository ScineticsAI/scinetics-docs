#!/usr/bin/env python3
"""Native CSV preservation for the W1 MoleculeNet source bundle."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path('/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S27_moleculenet/deepchem-2020-07')
VERSION = 'w1-moleculenet-csv-v1'


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def read_file(path):
    return gzip.open(path, 'rt', encoding='utf-8', errors='replace', newline='') if path.suffix == '.gz' else path.open('r', encoding='utf-8', errors='replace', newline='')


def one(path, out, limit):
    source_sha = digest(path)
    dest = out / (path.name + '.native.jsonl.gz')
    counts = Counter()
    csv.field_size_limit(32 * 1024 * 1024)
    with read_file(path) as source, gzip.open(dest, 'wt', encoding='utf-8') as target:
        reader = csv.reader(source)
        headers = next(reader, [])
        if not headers:
            raise ValueError(f'{path.name}: missing header')
        smiles_positions = [i for i, name in enumerate(headers) if name == 'smiles']
        smiles_index = smiles_positions[0] if len(smiles_positions) == 1 else None
        ordinal = 0
        for values in reader:
            if not values:
                counts['blank_rows'] += 1
                continue
            ordinal += 1
            bad_width = len(values) != len(headers)
            smiles = values[smiles_index] if smiles_index is not None and len(values) > smiles_index else None
            status = 'review' if bad_width or (smiles_index is not None and not smiles) else 'candidate'
            counts[status] += 1
            if smiles_index is not None and not smiles:
                counts['empty_smiles'] += 1
            if bad_width:
                counts['bad_width'] += 1
            item = {'source_path': str(path), 'source_sha256': source_sha,
                    'task_file': path.name, 'ordinal': ordinal,
                    'physical_end_line': reader.line_num, 'raw_values': values,
                    'smiles_index': smiles_index, 'smiles_literal': smiles,
                    'status': status, 'rule_version': VERSION}
            target.write(json.dumps(item, ensure_ascii=False, sort_keys=True) + '\n')
            if limit and ordinal >= limit:
                break
    receipt = {'source_path': str(path), 'source_sha256': source_sha,
               'source_size': path.stat().st_size, 'output_path': str(dest),
               'output_sha256': digest(dest), 'headers': headers,
               'duplicate_header_names': sorted({name for name in headers if headers.count(name) > 1}),
               'counts': dict(counts), 'records': counts['candidate'] + counts['review'],
               'limit': limit, 'completed_at': datetime.now(timezone.utc).isoformat(),
               'rule_version': VERSION}
    (out / (path.name + '.receipt.json')).write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n')
    return {'file': path.name, 'records': receipt['records'], 'counts': dict(counts)}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--limit', type=int, default=0)
    p.add_argument('--workers', type=int, default=4)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    files = sorted(path for path in ROOT.iterdir() if path.is_file() and (path.suffix == '.csv' or path.name.endswith('.csv.gz')))
    results = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(one, path, args.out, args.limit): path for path in files}
        for future in as_completed(futures):
            results.append(future.result())
    summary = {'files': len(files), 'results': sorted(results, key=lambda x: x['file']), 'limit': args.limit,
               'completed_at': datetime.now(timezone.utc).isoformat()}
    (args.out / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'files': len(files), 'rows': sum(x['records'] for x in results)}))


if __name__ == '__main__':
    main()
