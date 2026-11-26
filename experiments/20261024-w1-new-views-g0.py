#!/usr/bin/env python3
"""Independent resumable G0 for ten admitted W1 views. Read-only source access."""
import hashlib
import json
import tarfile
import zipfile
from pathlib import Path

BASE = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/remaining-discovery-v1')
PATHS = BASE / 'included-absolute-paths.jsonl'
OUT = BASE / 'g0-independent'

def audit(x):
    p = Path(x['absolute_path'])
    result = {'absolute_path': str(p), 'expected_sha256': x['latest_receipt_hash'],
              'expected_bytes': x['current_size_bytes'], 'status': 'failed'}
    h = hashlib.sha256()
    size = 0
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''):
            h.update(b)
            size += len(b)
    result.update(sha256=h.hexdigest(), bytes=size)
    if size != x['current_size_bytes'] or x['latest_receipt_hash'] != 'sha256:' + h.hexdigest():
        result['reason'] = 'size_or_sha_mismatch'
        return result
    if p.suffix == '.zip':
        with zipfile.ZipFile(p) as z:
            members = z.infolist()
            bad = z.testzip()
            result.update(archive_kind='zip', members=len(members), uncompressed_bytes=sum(m.file_size for m in members), archive_error=bad)
            if bad:
                result['reason'] = 'zip_crc_failed'
                return result
    elif p.suffix == '.tgz':
        members = 0
        total = 0
        with tarfile.open(p, 'r:gz') as t:
            for m in t:
                members += 1
                total += m.size
                if m.isfile():
                    f = t.extractfile(m)
                    if f is None:
                        result['reason'] = 'tar_member_unreadable'
                        return result
                    for _ in iter(lambda: f.read(1 << 22), b''):
                        pass
        result.update(archive_kind='tar_gzip', members=members, uncompressed_bytes=total)
    result['status'] = 'pass'
    return result

def main():
    OUT.mkdir(exist_ok=True)
    rows = [json.loads(l) for l in PATHS.open()]
    for x in rows:
        p = Path(x['absolute_path'])
        receipt = OUT / (p.name + '.json')
        if receipt.exists():
            old = json.loads(receipt.read_text())
            if old.get('status') == 'pass' and old.get('expected_sha256') == x['latest_receipt_hash']:
                print('cached', p.name, flush=True)
                continue
        try:
            result = audit(x)
        except Exception as e:
            result = {'absolute_path': str(p), 'status': 'failed', 'reason': type(e).__name__ + ':' + str(e)}
        receipt.write_text(json.dumps(result, sort_keys=True) + '\n')
        print(result['status'], p.name, result.get('reason', ''), flush=True)

if __name__ == '__main__':
    main()
