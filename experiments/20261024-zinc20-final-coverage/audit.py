#!/usr/bin/env python3
"""Read-only union and output-hash audit of the frozen ZINC20 source scopes."""

from __future__ import annotations

import concurrent.futures
import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


BASE2 = Path('/nas/nas7/AI4AI/experiments/data/20261023_zinc20_2d_rules')
OLD2 = Path('/nas/nas6/AI4AI/experiments/data/20261023_zinc20_2d_rules')
NEW2 = Path('/nas/nas1/shared/wzc-zinc20-2d-nas1-20261023-a1')
BASE3 = Path('/nas/nas7/AI4AI/experiments/data/20261023_zinc20_3d_rules')
NEW3 = Path('/nas/nas1/shared/wzc-zinc20-3d-nas1-migration-20261023-a1')


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(4 * 1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def records(path: Path):
    with path.open(encoding='utf-8') as source:
        for line in source:
            if line.strip():
                yield json.loads(line)


def check_output(job):
    path, expected_sha, expected_bytes = job
    try:
        if not path.is_file():
            return str(path), 'missing'
        if expected_bytes is not None and path.stat().st_size != expected_bytes:
            return str(path), 'size_mismatch'
        if sha256(path) != expected_sha:
            return str(path), 'sha_mismatch'
        return None
    except Exception as exc:
        return str(path), f'{type(exc).__name__}: {exc}'


def audit_2d():
    manifest_path = BASE2 / 'source-manifest.json'
    manifest = json.loads(manifest_path.read_text())
    expected = {item['relative_path']: item for item in manifest['files']}
    assert len(expected) == manifest['file_count'] == 8550
    roots = [
        (OLD2 / 'production-checkpoint02', ''),
        (OLD2 / 'production-shard00-20261023-a1', ''),
        (OLD2 / 'production-shard01-20261023-a1', ''),
        (NEW2 / 'production-shard00-a1', ''),
        (NEW2 / 'production-shard01-a1', ''),
    ]
    seen = {}
    jobs = []
    state_counts = Counter()
    totals = Counter()
    receipts = []
    errors = []
    for root, suffix in roots:
        receipt_path = root / 'receipt.jsonl'
        receipts.append({'path': str(receipt_path), 'sha256': sha256(receipt_path)})
        for rec in records(receipt_path):
            state_counts[rec['state']] += 1
            if rec['state'] != 'closed':
                continue
            rel = rec['file']
            if rel in seen:
                errors.append(f'duplicate_closed:{rel}')
                continue
            seen[rel] = str(receipt_path)
            item = expected.get(rel)
            if item is None:
                errors.append(f'foreign_source:{rel}')
                continue
            if not (rec['bytes_read'] == rec['expected_bytes'] == item['size_bytes']):
                errors.append(f'source_bytes:{rel}')
            if not (rec['input_sha256'] == rec['expected_acquisition_sha256'] == item['expected_acquisition_sha256']):
                errors.append(f'source_sha:{rel}')
            if not (rec['sha256_match'] and rec['source_stable_by_stat'] and rec['accounting_ok']):
                errors.append(f'source_flags:{rel}')
            if rec['rows'] != rec['accepted'] + rec['needs_review']:
                errors.append(f'row_accounting:{rel}')
            for key in ('rows', 'accepted', 'needs_review', 'bytes_read'):
                totals[key] += rec[key]
            name = item['name']
            folder = root / item['tranche'] / Path(name).suffix[1:]
            mark = f'.{suffix}' if suffix else ''
            for kind, key in [('accepted', 'accepted_output_sha256'), ('review', 'review_output_sha256')]:
                jobs.append((folder / f'{name}.{kind}{mark}.jsonl.gz', rec[key], None))
    missing = sorted(set(expected) - set(seen))
    return {
        'source_manifest': str(manifest_path), 'source_manifest_sha256': sha256(manifest_path),
        'source_files_expected': len(expected), 'closed_unique': len(seen),
        'missing_sources': missing[:100], 'missing_count': len(missing),
        'receipt_states': dict(state_counts), 'totals': dict(totals),
        'receipt_files': receipts, 'errors': errors[:100], 'error_count': len(errors),
    }, jobs


def audit_3d():
    manifest_path = BASE3 / 'archive-manifest.jsonl'
    expected = {item['relative_path']: item for item in records(manifest_path)}
    assert len(expected) == 49799
    roots = [
        BASE3 / 'production-full-attempt01-shard0',
        BASE3 / 'production-full-attempt01-shard1',
        NEW3 / 'production-attempt01-shard0',
        NEW3 / 'production-attempt01-shard1',
    ]
    seen = {}
    jobs = []
    totals = Counter()
    state_counts = Counter()
    receipts = []
    errors = []
    for root in roots:
        receipt_path = root / 'file-receipts.jsonl'
        receipts.append({'path': str(receipt_path), 'sha256': sha256(receipt_path)})
        for rec in records(receipt_path):
            state_counts[rec['state']] += 1
            if rec['state'] != 'closed':
                continue
            rel = rec['relative_path']
            if rel in seen:
                errors.append(f'duplicate_closed:{rel}')
                continue
            seen[rel] = str(receipt_path)
            item = expected.get(rel)
            if item is None:
                errors.append(f'foreign_source:{rel}')
                continue
            if rec['compressed_bytes'] != item['size_bytes']:
                errors.append(f'source_bytes:{rel}')
            if rec['records'] != rec['accepted'] + rec['rejected']:
                errors.append(f'row_accounting:{rel}')
            if not isinstance(rec.get('compressed_sha256'), str) or len(rec['compressed_sha256']) != 64:
                errors.append(f'source_sha_missing:{rel}')
            for key in ('records', 'accepted', 'rejected', 'compressed_bytes'):
                totals[key] += rec[key]
            for path_key, hash_key, size_key in [
                ('index_path', 'index_sha256', 'index_bytes'),
                ('review_path', 'review_sha256', 'review_bytes'),
            ]:
                jobs.append((Path(rec[path_key]), rec[hash_key], rec[size_key]))
    missing = sorted(set(expected) - set(seen))
    return {
        'source_manifest': str(manifest_path), 'source_manifest_sha256': sha256(manifest_path),
        'source_files_expected': len(expected), 'closed_unique': len(seen),
        'missing_sources': missing[:100], 'missing_count': len(missing),
        'receipt_states': dict(state_counts), 'totals': dict(totals),
        'receipt_files': receipts, 'errors': errors[:100], 'error_count': len(errors),
    }, jobs


def main():
    result = {'schema': 'zinc20-final-coverage-audit-v1', 'started_at_utc': datetime.now(timezone.utc).isoformat()}
    for name, run in [('zinc20_2d', audit_2d), ('zinc20_3d', audit_3d)]:
        section, jobs = run()
        failures = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
            for issue in pool.map(check_output, jobs):
                if issue is not None:
                    failures.append(issue)
        section['output_files_checked'] = len(jobs)
        section['output_sha_failures'] = len(failures)
        section['output_sha_failure_samples'] = failures[:100]
        section['pass'] = section['missing_count'] == section['error_count'] == section['output_sha_failures'] == 0
        result[name] = section
        print(json.dumps({'scope': name, 'closed': section['closed_unique'], 'outputs_checked': len(jobs), 'pass': section['pass']}, ensure_ascii=False), flush=True)
    result['ended_at_utc'] = datetime.now(timezone.utc).isoformat()
    result['pass'] = result['zinc20_2d']['pass'] and result['zinc20_3d']['pass']
    target = Path(__file__).with_name('report.json')
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'report': str(target), 'pass': result['pass']}, ensure_ascii=False), flush=True)
    if not result['pass']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
