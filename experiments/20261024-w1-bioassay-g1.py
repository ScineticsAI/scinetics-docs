#!/usr/bin/env python3
"""Resumable ZIP→gzip→CSV native accounting for W1 PubChem BioAssay."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
from datetime import datetime, timezone
import gzip
import io
import json
from pathlib import Path
from zipfile import ZipFile

ROOT = Path('/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S29_pubchem_bioassay/CSV')
VERSION = 'w1-pubchem-bioassay-native-v1'


def parse_member(archive, info):
    counts = Counter()
    header = None
    with archive.open(info) as raw:
        with gzip.GzipFile(fileobj=raw) as inner:
            with io.TextIOWrapper(inner, encoding='utf-8', errors='strict', newline='') as text:
                reader = csv.reader(text)
                header = next(reader, None)
                if not header:
                    counts['missing_header'] += 1
                else:
                    for row in reader:
                        if not row:
                            counts['blank_rows'] += 1
                            continue
                        if len(row) != len(header):
                            counts['width_mismatch'] += 1
                        if row[0].startswith('RESULT_'):
                            counts['metadata_rows'] += 1
                        else:
                            counts['observation_rows'] += 1
                            if not row[0].isdigit():
                                counts['noninteger_result_tag'] += 1
                            if len(row) > 2 and row[2]:
                                counts['with_cid'] += 1
                            if len(row) > 1 and row[1]:
                                counts['with_sid'] += 1
        trailing = raw.read()
        if trailing:
            counts['trailing_bytes_after_gzip'] += len(trailing)
    return {'member': info.filename, 'zip_crc32': info.CRC, 'member_gzip_bytes': info.file_size,
            'header': header, 'counts': dict(counts)}


def one(path, out, member_limit):
    receipt = out / (path.name + '.receipt.json')
    members_file = out / (path.name + '.members.jsonl')
    if receipt.exists() and member_limit == 0:
        try:
            old = json.loads(receipt.read_text())
            if old.get('status') == 'COMPLETE' and old.get('source_size') == path.stat().st_size and old.get('rule_version') == VERSION:
                return old
        except (OSError, ValueError):
            pass
    totals = Counter()
    with ZipFile(path) as archive, members_file.open('w') as f:
        infos = [i for i in archive.infolist() if not i.is_dir()]
        if member_limit:
            infos = infos[:member_limit]
        for info in infos:
            try:
                entry = parse_member(archive, info)
                totals.update(entry['counts'])
                entry['status'] = 'PASS' if not any(entry['counts'].get(k) for k in ('missing_header', 'width_mismatch', 'noninteger_result_tag', 'trailing_bytes_after_gzip')) else 'REVIEW'
                if entry['status'] == 'REVIEW':
                    totals['review_members'] += 1
            except Exception as exc:
                entry = {'member': info.filename, 'status': 'ERROR', 'error': type(exc).__name__ + ': ' + str(exc)[:200]}
                totals['member_errors'] += 1
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')
            totals['members'] += 1
    result = {'source_path': str(path), 'source_size': path.stat().st_size, 'zip_members': totals['members'],
              'counts': dict(totals), 'member_limit': member_limit,
              'member_receipts': str(members_file), 'rule_version': VERSION,
              'completed_at': datetime.now(timezone.utc).isoformat(),
              'status': ('PILOT' if member_limit else
                         ('COMPLETE' if not totals['member_errors'] and not totals['review_members'] else 'REVIEW'))}
    receipt.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--zip-limit', type=int, default=0)
    p.add_argument('--member-limit', type=int, default=0)
    p.add_argument('--workers', type=int, default=1)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    csv.field_size_limit(32 * 1024 * 1024)
    files = sorted(ROOT.glob('*.zip'))
    if args.zip_limit:
        files = files[:args.zip_limit]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(one, path, args.out, args.member_limit): path for path in files}
        for future in as_completed(futures):
            rec = future.result()
            print(json.dumps({'file': Path(rec['source_path']).name, 'status': rec['status'],
                              'members': rec['zip_members'], 'observations': rec['counts'].get('observation_rows', 0)}, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
