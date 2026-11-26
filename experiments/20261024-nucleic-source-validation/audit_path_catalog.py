#!/usr/bin/env python3
"""Reconcile 16-source current-path probe against frozen all-raw NAS4 G0."""
import collections
import datetime as dt
import json
import pathlib
import sqlite3

ROOT = pathlib.Path('/nas/nas1/shared/wzc-nucleic-source-validation-20261024/attempt01')
DB = pathlib.Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/nas4-content-hash-v2/file-hashes.sqlite')
EXCLUDED = 'raw/HUMAN_DNA_RNA_README.md'


def main():
    con = sqlite3.connect(f'file:{DB}?mode=ro&immutable=1', uri=True)
    frozen = {p: (n, t, state, sha) for p, n, t, state, sha in con.execute('SELECT path,size,mtime_ns,state,sha256 FROM files')}
    seen = {}
    issues = collections.Counter()
    views = collections.defaultdict(lambda: collections.Counter())
    inode = collections.defaultdict(list)
    with (ROOT / 'paths.jsonl').open() as f:
        for line in f:
            row = json.loads(line)
            path = row['relative_path']
            if path in seen:
                issues['duplicate_catalog_path'] += 1
            seen[path] = row
            expected = frozen.get(path)
            if expected is None:
                issues['catalog_path_not_frozen'] += 1
            elif (row['frozen_bytes'], row['frozen_mtime_ns'], row['frozen_hash_state'], row['frozen_sha256']) != expected:
                issues['frozen_field_mismatch'] += 1
            if not row.get('stat_matches_frozen'):
                issues['current_stat_mismatch'] += 1
            if row.get('read_probe') != 'ok':
                issues['current_read_failure'] += 1
            views[row['dataset']][row['view']] += 1
            inode[(row.get('current_dev'), row.get('current_inode'))].append(path)
    expected_paths = set(frozen) - {EXCLUDED}
    actual_paths = set(seen)
    issues['missing_dataset_paths'] = len(expected_paths - actual_paths)
    issues['extra_dataset_paths'] = len(actual_paths - expected_paths)
    if EXCLUDED not in frozen:
        issues['delivery_readme_not_frozen'] += 1
    if len(views) != 16:
        issues['source_count_not_16'] += 1
    hardlink_groups = [v for v in inode.values() if len(v) > 1]
    report = dict(state='PASS' if not any(issues.values()) else 'FAIL',
                  observed_at=dt.datetime.now(dt.timezone.utc).isoformat(),
                  frozen_all_raw_paths=len(frozen), dataset_paths=len(seen),
                  excluded_delivery_readme=EXCLUDED, independent_source_count=len(views),
                  views_by_source={k: dict(v) for k, v in sorted(views.items())},
                  duplicate_inode_groups=len(hardlink_groups),
                  duplicate_inode_path_count=sum(map(len, hardlink_groups)),
                  issue_counts=dict(issues),
                  missing_examples=sorted(expected_paths - actual_paths)[:20],
                  extra_examples=sorted(actual_paths - expected_paths)[:20],
                  boundary='Frozen local SHA-256 checked via prior NAS4 G0 receipt; current probe verifies stat and one-byte readability, not a fresh full content hash.')
    (ROOT / 'independent-audit.json').write_text(json.dumps(report, indent=2, ensure_ascii=False, sort_keys=True) + '\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'views_by_source'}, ensure_ascii=False, sort_keys=True))
    if report['state'] != 'PASS':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
