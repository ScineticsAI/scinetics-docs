#!/usr/bin/env python3
"""Read-only audit of W1 frozen download paths and latest verification receipts."""

import argparse
import csv
import hashlib
import json
import os
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path('/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1')
MANIFEST = Path('/nas/nas8/users/xux/code/data-wrangle/W1-FROZEN-MANIFEST-20261019.csv')
JOBS = ROOT / '_meta/jobs.tsv'
STATUS = ROOT / '_meta/status.tsv'


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def rows(path, delimiter):
    with path.open(newline='') as f:
        return list(csv.DictReader(f, delimiter=delimiter))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', required=True, type=Path)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    manifests = rows(MANIFEST, ',')
    jobs = rows(JOBS, '\t')
    statuses = rows(STATUS, '\t')
    latest = {}
    for item in statuses:
        if item['dest'] not in latest or item['ts'] > latest[item['dest']]['ts']:
            latest[item['dest']] = item
    manifest_roots = defaultdict(set)
    for item in manifests:
        manifest_roots[item['source_id']].add(item['dest_relpath'].split('/')[0])
    present = set()
    by_source = defaultdict(Counter)
    output = args.out / 'absolute-source-paths.jsonl'
    with output.open('w') as f:
        for item in jobs:
            rel = item['dest']
            full = ROOT / rel
            current = latest.get(rel)
            exists = full.is_file()
            size = full.stat().st_size if exists else None
            expected = int(item['expect_bytes']) if item['expect_bytes'].isdigit() else None
            status = current['result'] if current else 'NO_RECEIPT'
            receipt_size = int(current['actual_bytes']) if current and current['actual_bytes'].isdigit() else None
            exact_size = item['size_kind'] == 'exact'
            rec = {
                'source_id': item['sid'], 'relative_path': rel,
                'absolute_path': str(full), 'version_group': rel.split('/')[0],
                'exists': exists, 'readable': os.access(full, os.R_OK) if exists else False,
                'current_size_bytes': size, 'expected_bytes': expected,
                'expected_size_kind': item['size_kind'],
                'exact_size_match': expected == size if expected is not None and exact_size else None,
                'receipt_size_bytes': receipt_size,
                'receipt_size_match': receipt_size == size if receipt_size is not None else None,
                'holdout': item['holdout'], 'latest_receipt_result': status,
                'latest_receipt_hash': current['hash'] if current else None,
                'latest_receipt_at': current['ts'] if current else None,
            }
            rec['path_and_receipt_ok'] = (exists and rec['readable']
                and rec['exact_size_match'] is not False
                and rec['receipt_size_match'] is not False and status == 'OK')
            present.add(rel)
            by_source[(item['sid'], rec['version_group'])]['listed'] += 1
            by_source[(item['sid'], rec['version_group'])]['ok' if rec['path_and_receipt_ok'] else 'not_ok'] += 1
            if item['holdout']:
                by_source[(item['sid'], rec['version_group'])]['holdout'] += 1
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
    extras = []
    for source_roots in manifest_roots.values():
        for source_root in source_roots:
            d = ROOT / source_root
            if not d.exists():
                continue
            for dirpath, _, names in os.walk(d):
                for name in names:
                    rel = str((Path(dirpath) / name).relative_to(ROOT))
                    if rel not in present:
                        extras.append(rel)
    summary = {
        'audited_at': datetime.now(timezone.utc).isoformat(),
        'boundary': 'Current path, stat, readability and latest owner verification receipts; no full-content rehash or G1 parse.',
        'inputs_sha256': {str(p): digest(p) for p in (MANIFEST, JOBS, STATUS)},
        'frozen_manifest_rows': len(manifests), 'jobs': len(jobs),
        'status_attempts': len(statuses), 'path_rows': sum(c['listed'] for c in by_source.values()),
        'sources': [dict(source_id=s, group=g, **c) for (s, g), c in sorted(by_source.items())],
        'unlisted_status_destinations': sorted(set(latest) - present),
        'unlisted_files': extras,
    }
    summary['all_listed_paths_with_ok_receipt'] = all(c['not_ok'] == 0 for c in by_source.values())
    (args.out / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k: summary[k] for k in ('jobs', 'path_rows', 'all_listed_paths_with_ok_receipt')}, ensure_ascii=False))


if __name__ == '__main__':
    main()
