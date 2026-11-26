#!/usr/bin/env python3
"""Freeze only newly admitted W1 nonprotein/crossmodal views; no source bytes read."""
import collections
import hashlib
import json
from pathlib import Path

BASE = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1')
SOURCE = BASE / 'absolute-source-paths.jsonl'
OUT = BASE / 'remaining-discovery-v1'
SELECT = {
    'S07_go': lambda x: '/go-2026-08-05/' in x['absolute_path'],
    'S34_biogrid': lambda x: True,
    'S35_intact': lambda x: True,
    'S36_reactome': lambda x: True,
}

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

def main():
    OUT.mkdir(exist_ok=True)
    rows = []
    for line in SOURCE.open():
        x = json.loads(line)
        g = x['version_group']
        if g in SELECT and SELECT[g](x):
            rows.append(x)
    rows.sort(key=lambda x: x['absolute_path'])
    assert len(rows) == 10
    assert all(x['exists'] and x['readable'] and x['path_and_receipt_ok'] for x in rows)
    manifest = OUT / 'included-absolute-paths.jsonl'
    manifest.write_text(''.join(json.dumps(x, ensure_ascii=False, sort_keys=True) + '\n' for x in rows))
    summary = {
        'scope': 'path/stat/download receipt only; source content G0 and native G1 pending',
        'input_path_manifest': str(SOURCE),
        'input_sha256': sha(SOURCE),
        'included_path_manifest': str(manifest),
        'included_sha256': sha(manifest),
        'included_path_count': len(rows),
        'by_group': {g: {
            'count': sum(x['version_group'] == g for x in rows),
            'total_bytes': sum(x['current_size_bytes'] for x in rows if x['version_group'] == g),
            'paths': [x['absolute_path'] for x in rows if x['version_group'] == g],
            'receipt_hashes': {x['absolute_path']: x['latest_receipt_hash'] for x in rows if x['version_group'] == g},
        } for g in sorted(SELECT)},
    }
    (OUT / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({g: (v['count'], v['total_bytes']) for g, v in summary['by_group'].items()}))

if __name__ == '__main__':
    main()
