#!/usr/bin/env python3
"""Independently validate the archive member audit's complete output ledger."""
import argparse
import hashlib
import json
from pathlib import Path

LEGACY = Path('/nas/nas5/jiaxianyan/RSI-BioMatrix-unpacked/control-v1/members/67671e22fef4a65d19e135ea.jsonl')


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(8 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def main(outdir):
    report = json.loads((outdir / 'summary.json').read_text())
    ledger = {}
    for line in LEGACY.open():
        item = json.loads(line)
        if item['path'] in ledger:
            raise ValueError('legacy duplicate key')
        ledger[item['path']] = item
    issues = []
    seen = set()
    path = outdir / 'members.jsonl'
    n = 0
    total_bytes = 0
    for line in path.open():
        row = json.loads(line)
        n += 1
        key = row['legacy_ledger_path']
        if key in seen:
            issues.append(f'duplicate output row {key}')
        seen.add(key)
        old = ledger.get(key)
        if old is None:
            issues.append(f'unknown ledger key {key}')
        elif (row['tar_content_sha256'], row['output_content_sha256'], row['legacy_ledger_sha256']) != (old.get('sha256'),) * 3:
            issues.append(f'content SHA mismatch {key}')
        if old and row['tar_bytes'] != old['signature'][0]:
            issues.append(f'bytes mismatch {key}')
        if row['tar_bytes'] != row['output_bytes_read'] or row['status'] != 'PASS':
            issues.append(f'failed output row {key}')
        if not str(row['output_path']).endswith('/' + key):
            # Absolute target root omits the first `pubchemqc` segment in key.
            expected_suffix = '/' + key[len('pubchemqc/'):]
            if not str(row['output_path']).endswith(expected_suffix):
                issues.append(f'target path mismatch {key}')
        total_bytes += row['tar_bytes']
    if seen != set(ledger):
        issues.append(f'ledger coverage {len(seen)}/{len(ledger)}')
    if sha(path) != report['members_jsonl_sha256']:
        issues.append('JSONL SHA mismatch')
    if n != report['member_counts']['regular'] or n != report['output_files'] or total_bytes != report['member_counts']['regular_bytes']:
        issues.append('summary denominator mismatch')
    if not report['xz_stream_eof'] or report['status'] != 'PASS':
        issues.append('production summary incomplete')
    result = {'status': 'PASS' if not issues else 'FAIL', 'verified_rows': n,
              'verified_bytes': total_bytes, 'legacy_rows': len(ledger), 'members_jsonl_sha256': sha(path),
              'issues': issues[:100]}
    (outdir / 'independent-finalizer.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
    if issues:
        raise SystemExit(1)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    main(args.out)
