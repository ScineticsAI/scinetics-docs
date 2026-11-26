#!/usr/bin/env python3
"""Independently re-read all existing nucleic G1 parts and source snapshot keys."""
import argparse
import concurrent.futures as cf
import datetime as dt
import gzip
import hashlib
import json
import pathlib
import sqlite3

BASE = pathlib.Path('/nas/nas7/AI4AI/experiments/data/20261022_parallel_production/nucleic')
G0_DB = pathlib.Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/nas4-content-hash-v2/file-hashes.sqlite')
ROOT = pathlib.Path('/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1')


def audit_part(task):
    directory, spec = task
    path = directory / spec['name']
    sha = hashlib.sha256()
    with path.open('rb') as src:
        for block in iter(lambda: src.read(4 * 1024 * 1024), b''):
            sha.update(block)
    rows = 0
    first = last = None
    with gzip.open(path, 'rb') as src:
        for line in src:
            rows += 1
            if first is None:
                first = json.loads(line)
            last = json.loads(line) if rows == spec['rows'] else last
    return dict(path=str(path), rows=rows, expected_rows=spec['rows'],
                bytes=path.stat().st_size, expected_bytes=spec['bytes'],
                sha256=sha.hexdigest(), expected_sha256=spec['sha256'],
                first=first, last=last,
                pass_checks=(rows == spec['rows'] and path.stat().st_size == spec['bytes'] and sha.hexdigest() == spec['sha256']))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--workers', type=int, default=8)
    args = ap.parse_args()
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(f'file:{G0_DB}?mode=ro&immutable=1', uri=True)
    jobs = []
    receipts = []
    for directory in sorted(BASE.iterdir()):
        if not directory.is_dir() or not (directory / 'receipt.json').exists():
            continue
        receipt = json.loads((directory / 'receipt.json').read_text())
        source = pathlib.Path(receipt['source'])
        rel = str(source.relative_to(ROOT))
        g0 = con.execute('SELECT size,state,sha256 FROM files WHERE path=?', (rel,)).fetchone()
        receipts.append(dict(run=directory.name, source=str(source), source_id=receipt['source_id'],
                             source_records=receipt['records'], needs_review=receipt.get('needs_review'),
                             part_count=len(receipt['parts']), source_g0_match=(g0 is not None and
                             g0[0] == receipt['source_bytes'] and g0[1] == 'ok' and
                             g0[2] == receipt['expected_source_sha256'])))
        jobs.extend((directory, p) for p in receipt['parts'])
    ok = 0
    rows = 0
    errors = []
    by_run = {}
    with (out / 'part-audit.jsonl').open('w') as fp, cf.ProcessPoolExecutor(max_workers=args.workers) as pool:
        for result in pool.map(audit_part, jobs, chunksize=2):
            first, last = result.pop('first'), result.pop('last')
            result['first_source_record_id'] = first.get('source_record_id') if first else None
            result['last_source_record_id'] = last.get('source_record_id') if last else None
            result['first_source_snapshot_sha256'] = first.get('source_snapshot_sha256') if first else None
            result['last_source_snapshot_sha256'] = last.get('source_snapshot_sha256') if last else None
            run = pathlib.Path(result['path']).parent.name
            by_run.setdefault(run, {'parts': 0, 'rows': 0, 'failures': 0})
            by_run[run]['parts'] += 1
            by_run[run]['rows'] += result['rows']
            by_run[run]['failures'] += int(not result['pass_checks'])
            ok += int(result['pass_checks'])
            rows += result['rows']
            if not result['pass_checks'] and len(errors) < 20:
                errors.append(result['path'])
            fp.write(json.dumps(result, sort_keys=True) + '\n')
    for rec in receipts:
        cur = by_run.get(rec['run'], {})
        rec['output_accounting_match'] = cur.get('parts') == rec['part_count'] and cur.get('rows') == rec['source_records'] and cur.get('failures') == 0
    summary = dict(completed_at=dt.datetime.now(dt.timezone.utc).isoformat(),
                   sources=len(receipts), parts=len(jobs), parts_pass=ok,
                   output_rows=rows, receipts=receipts, part_errors=errors,
                   status='PASS' if ok == len(jobs) and all(r['source_g0_match'] and r['output_accounting_match'] for r in receipts) else 'FAIL',
                   boundary='Compressed output hashes, gzip EOF and line counts rechecked; source bytes rely on prior G0 SHA, no new semantic entity acceptance.')
    (out / 'summary.json').write_text(json.dumps(summary, indent=2, sort_keys=True) + '\n')
    print(json.dumps({k: v for k, v in summary.items() if k != 'receipts'}, sort_keys=True))


if __name__ == '__main__':
    main()
