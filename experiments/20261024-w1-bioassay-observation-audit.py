#!/usr/bin/env python3
"""Independent full replay of BioAssay observation identifiers and source locations."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile

ROOT = Path('/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S29_pubchem_bioassay/CSV')
G1 = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/bioassay-full-v1')
G2 = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/bioassay-observations-v2')
csv.field_size_limit(32 * 1024 * 1024)


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        while chunk := stream.read(8 * 1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def audit_zip(path, out):
    receipt = json.loads((out / (path.name + '.receipt.json')).read_text())
    output = Path(receipt['output_path'])
    if receipt['source_path'] != str(path) or receipt['source_size'] != path.stat().st_size:
        raise AssertionError(f'{path.name}: source identity mismatch')
    if digest(output) != receipt['output_sha256'] or digest(Path(receipt['g1_receipt_path'])) != receipt['g1_receipt_sha256']:
        raise AssertionError(f'{path.name}: receipt/output SHA mismatch')
    counts = Counter()
    with ZipFile(path) as archive, gzip.open(output, 'rt') as stream:
        for member in archive.infolist():
            if member.is_dir():
                continue
            counts['members'] += 1
            aid_match = re.fullmatch(r'(?:.*/)?(\d+)\.csv\.gz', member.filename)
            aid = aid_match.group(1) if aid_match else None
            with archive.open(member) as packed, gzip.GzipFile(fileobj=packed) as decoded:
                with io.TextIOWrapper(decoded, encoding='utf-8', errors='strict', newline='') as text:
                    reader = csv.reader(text)
                    header = next(reader)
                    index = {name: i for i, name in enumerate(header)}
                    cid_positions = [i for i, name in enumerate(header) if name == 'PUBCHEM_CID']
                    if len(cid_positions) > 1:
                        counts['duplicate_cid_header_members'] += 1
                    for line_number, fields in enumerate(reader, 2):
                        if not fields:
                            counts['blank_rows'] += 1
                            continue
                        if fields[0].startswith('RESULT_'):
                            counts['metadata_rows'] += 1
                            continue
                        projected = stream.readline()
                        if not projected:
                            raise AssertionError(f'{path.name}: missing observation')
                        row = json.loads(projected)
                        expected = {'source_path': str(path), 'member': member.filename,
                                    'csv_row_number': line_number, 'aid_literal': aid,
                                    'result_tag_literal': fields[index['PUBCHEM_RESULT_TAG']],
                                    'sid_literal': fields[index['PUBCHEM_SID']],
                                    'cid_literal': fields[cid_positions[0]],
                                    'additional_cid_literals': [fields[i] for i in cid_positions[1:]],
                                    'cid_column_positions': cid_positions,
                                    'activity_outcome_literal': fields[index['PUBCHEM_ACTIVITY_OUTCOME']] if 'PUBCHEM_ACTIVITY_OUTCOME' in index else '',
                                    'relation': 'assay_observation_explicit_identifiers',
                                    'rule_version': 'w1-bioassay-explicit-observation-v2'}
                        candidate = bool(aid and expected['result_tag_literal'].isdigit() and
                                         expected['sid_literal'].isdigit() and
                                         (not expected['cid_literal'] or expected['cid_literal'].isdigit()) and
                                         len(cid_positions) == 1)
                        expected['status'] = 'candidate' if candidate else 'review'
                        if row != expected:
                            raise AssertionError(f'{path.name}/{member.filename}:{line_number}: fields/location mismatch')
                        counts['observations'] += 1
                        counts[expected['status']] += 1
                        if not expected['cid_literal']:
                            counts['without_cid'] += 1
                        if not candidate:
                            counts['review_identity_fields'] += 1
                        if len(cid_positions) > 1:
                            counts['duplicate_cid_header_observations'] += 1
        if stream.readline():
            raise AssertionError(f'{path.name}: extra output rows')
    if dict(counts) != receipt['counts']:
        raise AssertionError(f'{path.name}: denominator mismatch')
    return {'source': path.name, 'observations': counts['observations'], 'status': 'PASS'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, default=G2)
    parser.add_argument('--zip-name')
    parser.add_argument('--workers', type=int, default=12)
    args = parser.parse_args()
    files = [ROOT / args.zip_name] if args.zip_name else sorted(ROOT.glob('*.zip'))
    if not args.zip_name and len(files) != 2015:
        raise AssertionError('BioAssay raw ZIP scope changed')
    results = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(audit_zip, path, args.out): path for path in files}
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            if len(results) % 50 == 0:
                print(f'G2 BioAssay independent: {len(results)}/{len(files)} ZIPs', flush=True)
    report = {'result': 'PASS', 'zip_files': len(results),
              'observations': sum(x['observations'] for x in results),
              'files': sorted(results, key=lambda x: x['source'])}
    (args.out / 'independent-audit.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'result': report['result'], 'zip_files': report['zip_files'], 'observations': report['observations']}))


if __name__ == '__main__':
    main()
