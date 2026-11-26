#!/usr/bin/env python3
"""Independent full native readback of PubChem BioAssay nested archives."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
import gzip
import io
import json
from pathlib import Path
from zipfile import ZipFile

ROOT = Path('/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S29_pubchem_bioassay/CSV')
OUT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/bioassay-full-v1')
csv.field_size_limit(32 * 1024 * 1024)


def check_member(archive, info, claimed):
    counts = Counter()
    with archive.open(info) as packed:
        with gzip.GzipFile(fileobj=packed) as decoded:
            with io.TextIOWrapper(decoded, encoding='utf-8', errors='strict', newline='') as text:
                rows = csv.reader(text)
                header = next(rows, None)
                if not header:
                    counts['missing_header'] += 1
                else:
                    for row in rows:
                        if not row:
                            counts['blank_rows'] += 1
                        elif len(row) != len(header):
                            counts['width_mismatch'] += 1
                            if row[0].startswith('RESULT_'):
                                counts['metadata_rows'] += 1
                            else:
                                counts['observation_rows'] += 1
                        elif row[0].startswith('RESULT_'):
                            counts['metadata_rows'] += 1
                        else:
                            counts['observation_rows'] += 1
                            if not row[0].isdigit():
                                counts['noninteger_result_tag'] += 1
                            if len(row) > 1 and row[1]:
                                counts['with_sid'] += 1
                            if len(row) > 2 and row[2]:
                                counts['with_cid'] += 1
        remainder = packed.read()
        if remainder:
            counts['trailing_bytes_after_gzip'] += len(remainder)
    if claimed['member'] != info.filename or claimed['zip_crc32'] != info.CRC or claimed['member_gzip_bytes'] != info.file_size:
        raise AssertionError(f'{info.filename}: ZIP member identity mismatch')
    if claimed['header'] != header or claimed['counts'] != dict(counts) or claimed['status'] != 'PASS':
        raise AssertionError(f'{info.filename}: native rows or fields mismatch')
    return counts


def check_zip(path, out):
    receipt = json.loads((out / (path.name + '.receipt.json')).read_text())
    if receipt['source_path'] != str(path) or receipt['source_size'] != path.stat().st_size or receipt['status'] != 'COMPLETE' or receipt['member_limit'] != 0:
        raise AssertionError(f'{path.name}: source/receipt mismatch')
    receipts = Path(receipt['member_receipts'])
    totals = Counter()
    with ZipFile(path) as archive, receipts.open() as stream:
        members = (info for info in archive.infolist() if not info.is_dir())
        for info in members:
            line = stream.readline()
            if not line:
                raise AssertionError(f'{path.name}: missing member receipt')
            totals.update(check_member(archive, info, json.loads(line)))
            totals['members'] += 1
        if stream.readline():
            raise AssertionError(f'{path.name}: extra member receipt')
    if totals['members'] != receipt['zip_members'] or dict(totals) != receipt['counts']:
        raise AssertionError(f'{path.name}: total mismatch')
    return {'file': path.name, 'members': totals['members'], 'observations': totals['observation_rows'], 'status': 'PASS'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, default=OUT)
    parser.add_argument('--workers', type=int, default=12)
    args = parser.parse_args()
    files = sorted(ROOT.glob('*.zip'))
    if len(files) != 2015:
        raise AssertionError(f'expected 2015 ZIPs, found {len(files)}')
    results = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(check_zip, file, args.out): file for file in files}
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            if len(results) % 50 == 0:
                print(f'independent BioAssay audit: {len(results)}/{len(files)} ZIPs', flush=True)
    totals = Counter()
    for result in results:
        totals['members'] += result['members']
        totals['observations'] += result['observations']
    report = {'result': 'PASS', 'zip_files': len(results), 'totals': dict(totals), 'files': sorted(results, key=lambda x: x['file'])}
    (args.out / 'independent-audit.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'result': report['result'], 'zip_files': report['zip_files'], 'totals': report['totals']}))


if __name__ == '__main__':
    main()
