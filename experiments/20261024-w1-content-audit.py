#!/usr/bin/env python3
"""Resumable independent G0 rehash for present non-protein W1 source files."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone
from zipfile import ZipFile, BadZipFile

NONPROTEIN = {'S12','S14','S20','S22','S24','S25','S27','S28','S29','S30','S37'}


def audit(rec, out_dir):
    rel = rec['relative_path']
    key = hashlib.sha256(rel.encode()).hexdigest()
    target = out_dir / 'parts' / (key + '.json')
    previous = None
    if target.exists():
        try:
            previous = json.loads(target.read_text())
        except (OSError, ValueError):
            pass
    src = Path(rec['absolute_path'])
    stat = src.stat()
    expect = rec['latest_receipt_hash']
    alg, hexdigest = expect.split(':', 1)
    if previous and previous.get('result') == 'PASS' and previous.get('source_size') == stat.st_size and previous.get('source_mtime_ns') == stat.st_mtime_ns and previous.get('expected_hash') == expect:
        return previous
    if alg not in ('sha256', 'md5'):
        raise ValueError(f'unsupported digest: {alg}')
    h = hashlib.new(alg)
    with src.open('rb') as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b''):
            h.update(block)
    zip_directory = None
    if src.suffix.lower() == '.zip':
        try:
            with ZipFile(src) as z:
                zip_directory = {'ok': True, 'member_count': len(z.infolist())}
        except (BadZipFile, OSError) as e:
            zip_directory = {'ok': False, 'error': type(e).__name__}
    result = ('PASS' if h.hexdigest().lower() == hexdigest.lower() and (zip_directory is None or zip_directory['ok']) else 'FAIL')
    item = {'source_id': rec['source_id'], 'relative_path': rel, 'absolute_path': str(src),
            'source_size': stat.st_size, 'source_mtime_ns': stat.st_mtime_ns,
            'expected_hash': expect, 'observed_hash': f'{alg}:{h.hexdigest()}',
            'zip_directory': zip_directory, 'result': result,
            'audited_at': datetime.now(timezone.utc).isoformat()}
    tmp = target.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(item, ensure_ascii=False, sort_keys=True) + '\n')
    tmp.replace(target)
    return item


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--path-audit', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--workers', type=int, default=8)
    args = p.parse_args()
    args.out.joinpath('parts').mkdir(parents=True, exist_ok=True)
    records = [json.loads(line) for line in args.path_audit.open()]
    selected = [r for r in records if r['source_id'] in NONPROTEIN and r['path_and_receipt_ok']]
    incomplete = [r for r in records if r['source_id'] in NONPROTEIN and not r['path_and_receipt_ok']]
    aggregate = {'selected': len(selected), 'blocked': len(incomplete), 'pass': 0, 'fail': 0, 'exceptions': []}
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        pending = {pool.submit(audit, r, args.out): r for r in selected}
        for future in as_completed(pending):
            rec = pending[future]
            try:
                result = future.result()
                aggregate['pass' if result['result'] == 'PASS' else 'fail'] += 1
            except Exception as exc:
                aggregate['exceptions'].append({'relative_path': rec['relative_path'], 'error': repr(exc)})
    aggregate['completed_at'] = datetime.now(timezone.utc).isoformat()
    aggregate['boundary'] = 'Full digest versus existing download receipt and ZIP central directory; no G1 parse.'
    aggregate['all_selected_pass'] = aggregate['pass'] == len(selected) and aggregate['fail'] == 0 and not aggregate['exceptions']
    (args.out / 'summary.json').write_text(json.dumps(aggregate, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(aggregate, ensure_ascii=False))


if __name__ == '__main__':
    main()
