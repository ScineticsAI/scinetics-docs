#!/usr/bin/env python3
"""Source-located AID observation to explicit SID/CID candidate projection."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
from datetime import datetime, timezone
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile

ROOT = Path('/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S29_pubchem_bioassay/CSV')
G1 = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/bioassay-full-v1')
OUT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/bioassay-observations-v2')
VERSION = 'w1-bioassay-explicit-observation-v2'
csv.field_size_limit(32 * 1024 * 1024)


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        while block := stream.read(8 * 1024 * 1024):
            h.update(block)
    return h.hexdigest()


def one(path, out):
    source_receipt = json.loads((G1 / (path.name + '.receipt.json')).read_text())
    if source_receipt['status'] != 'COMPLETE':
        raise RuntimeError(f'{path.name}: G1 source not complete')
    target = out / (path.name + '.observations.jsonl.gz')
    receipt_path = out / (path.name + '.receipt.json')
    if receipt_path.exists():
        old = json.loads(receipt_path.read_text())
        if old.get('rule_version') == VERSION and old.get('source_size') == path.stat().st_size and target.exists() and sha(target) == old['output_sha256']:
            return old
    counts = Counter()
    with ZipFile(path) as archive, gzip.open(target, 'wt', encoding='utf-8', compresslevel=4) as dest:
        for member in archive.infolist():
            if member.is_dir():
                continue
            counts['members'] += 1
            match = re.fullmatch(r'(?:.*/)?(\d+)\.csv\.gz', member.filename)
            aid = match.group(1) if match else None
            with archive.open(member) as packed, gzip.GzipFile(fileobj=packed) as decoded:
                with io.TextIOWrapper(decoded, encoding='utf-8', errors='strict', newline='') as text:
                    reader = csv.reader(text)
                    header = next(reader)
                    columns = {name: index for index, name in enumerate(header)}
                    cid_positions = [index for index, name in enumerate(header) if name == 'PUBCHEM_CID']
                    if len(cid_positions) > 1:
                        counts['duplicate_cid_header_members'] += 1
                    for required in ('PUBCHEM_RESULT_TAG', 'PUBCHEM_SID', 'PUBCHEM_CID'):
                        if required not in columns:
                            raise RuntimeError(f'{path.name}/{member.filename}: missing {required}')
                    for row_number, row in enumerate(reader, 2):
                        if not row:
                            counts['blank_rows'] += 1
                            continue
                        if row[0].startswith('RESULT_'):
                            counts['metadata_rows'] += 1
                            continue
                        tag = row[columns['PUBCHEM_RESULT_TAG']]
                        sid = row[columns['PUBCHEM_SID']]
                        cid = row[cid_positions[0]]
                        additional_cid_literals = [row[index] for index in cid_positions[1:]]
                        outcome = row[columns['PUBCHEM_ACTIVITY_OUTCOME']] if 'PUBCHEM_ACTIVITY_OUTCOME' in columns else ''
                        counts['observations'] += 1
                        status = ('candidate' if aid and tag.isdigit() and sid.isdigit() and
                                  (not cid or cid.isdigit()) and len(cid_positions) == 1 else 'review')
                        counts[status] += 1
                        if not cid:
                            counts['without_cid'] += 1
                        if status == 'review':
                            counts['review_identity_fields'] += 1
                        if len(cid_positions) > 1:
                            counts['duplicate_cid_header_observations'] += 1
                        rec = {'source_path': str(path), 'member': member.filename, 'csv_row_number': row_number,
                               'aid_literal': aid, 'result_tag_literal': tag, 'sid_literal': sid,
                               'cid_literal': cid, 'additional_cid_literals': additional_cid_literals,
                               'cid_column_positions': cid_positions, 'activity_outcome_literal': outcome,
                               'status': status, 'relation': 'assay_observation_explicit_identifiers',
                               'rule_version': VERSION}
                        dest.write(json.dumps(rec, sort_keys=True, ensure_ascii=False) + '\n')
    if counts['observations'] != source_receipt['counts']['observation_rows'] or counts['metadata_rows'] != source_receipt['counts']['metadata_rows'] or counts['members'] != source_receipt['zip_members']:
        raise RuntimeError(f'{path.name}: G1/G2 count disagreement')
    receipt = {'source_path': str(path), 'source_size': path.stat().st_size,
               'g1_receipt_path': str(G1 / (path.name + '.receipt.json')),
               'g1_receipt_sha256': sha(G1 / (path.name + '.receipt.json')),
               'output_path': str(target), 'output_sha256': sha(target), 'counts': dict(counts),
               'rule_version': VERSION, 'completed_at': datetime.now(timezone.utc).isoformat(),
               'status': 'PRODUCTION_PENDING_AUDIT'}
    receipt_path.write_text(json.dumps(receipt, indent=2) + '\n')
    return receipt


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, default=OUT)
    parser.add_argument('--zip-name')
    parser.add_argument('--workers', type=int, default=1)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    files = [ROOT / args.zip_name] if args.zip_name else sorted(ROOT.glob('*.zip'))
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(one, path, args.out): path for path in files}
        for future in as_completed(futures):
            rec = future.result()
            print(json.dumps({'zip': Path(rec['source_path']).name, 'counts': rec['counts']}), flush=True)


if __name__ == '__main__':
    main()
