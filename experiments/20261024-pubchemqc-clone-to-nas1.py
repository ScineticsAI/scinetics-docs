#!/usr/bin/env python3
"""Copy the clean PG12 pilot clone into isolated NAS1 space with per-file hashes."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

SRC = Path('/nas/nas7/AI4AI/experiments/data/20261023_pubchemqc_pg12_snapshot/clone-attempt01/pgdata')
ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/pubchemqc-pg12-full-v1')
DST = ROOT / 'pgdata'
PG_CONTROL = Path('/nas/nas7/AI4AI/experiments/data/20261023_pubchemqc_pg12_snapshot/tooling/pg12.22-user/bin/pg_controldata')
FLOOR = 2 * 1024**4  # leave 2 TiB on NAS1 while other workloads run


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def inventory(root):
    rows = []
    for path in root.rglob('*'):
        if path.is_symlink():
            raise RuntimeError(f'symlink in PGDATA: {path}')
        if path.is_file():
            stat = path.stat()
            rows.append((str(path.relative_to(root)), stat.st_size, stat.st_mtime_ns))
        elif not path.is_dir():
            raise RuntimeError(f'unsupported filesystem node: {path}')
    return sorted(rows)


def require_clean(root):
    if (root / 'PG_VERSION').read_text().strip() != '12':
        raise RuntimeError('not a PostgreSQL 12 clone')
    if (root / 'postmaster.pid').exists():
        raise RuntimeError('source clone has postmaster.pid')
    control = subprocess.check_output([str(PG_CONTROL), str(root)], text=True)
    if 'Database cluster state:               shut down' not in control:
        raise RuntimeError('source clone is not cleanly shut down')


def one(row):
    rel, expected_size, expected_mtime = row
    source = SRC / rel
    destination = DST / rel
    destination.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    tmp = destination.with_name(destination.name + '.partial')
    h = hashlib.sha256()
    with source.open('rb') as reader, tmp.open('wb') as writer:
        while block := reader.read(8 * 1024 * 1024):
            h.update(block)
            writer.write(block)
        writer.flush()
        os.fsync(writer.fileno())
    tmp.chmod(0o600)
    os.replace(tmp, destination)
    after = source.stat()
    if after.st_size != expected_size or after.st_mtime_ns != expected_mtime:
        raise RuntimeError(f'source changed during copy: {rel}')
    actual = destination.stat().st_size
    dest_sha = digest(destination)
    if actual != expected_size or dest_sha != h.hexdigest():
        raise RuntimeError(f'copy hash/size mismatch: {rel}')
    return {'relative_path': rel, 'size': actual, 'source_sha256': h.hexdigest(),
            'destination_sha256': dest_sha, 'source_mtime_ns': expected_mtime,
            'destination_path': str(destination)}


def main():
    started = time.time()
    require_clean(SRC)
    rows = inventory(SRC)
    expected_bytes = sum(row[1] for row in rows)
    if shutil.disk_usage('/nas/nas1').free - expected_bytes < FLOOR:
        raise RuntimeError('NAS1 free space would breach 2 TiB floor')
    ROOT.mkdir(parents=True, exist_ok=True)
    if DST.exists() and any(DST.iterdir()):
        raise RuntimeError('destination already populated; do not mix clone attempts')
    DST.mkdir(mode=0o700, exist_ok=True)
    completed = []
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = [pool.submit(one, row) for row in rows]
        for future in as_completed(futures):
            item = future.result()
            completed.append(item)
            if len(completed) % 100 == 0:
                print(json.dumps({'completed': len(completed), 'total': len(rows)}), flush=True)
    if inventory(SRC) != rows:
        raise RuntimeError('source clone metadata changed')
    if sorted((row[0], row[1]) for row in rows) != sorted((row[0], row[1]) for row in inventory(DST)):
        raise RuntimeError('destination path/size set differs')
    require_clean(SRC)
    require_clean(DST)
    output = ROOT / 'copy-files.jsonl'
    with output.open('w') as handle:
        for item in sorted(completed, key=lambda x: x['relative_path']):
            handle.write(json.dumps(item) + '\n')
    result = {'status': 'PASS_COPY', 'source': str(SRC), 'destination': str(DST),
              'files': len(rows), 'bytes': expected_bytes, 'file_receipts': str(output),
              'file_receipts_sha256': digest(output), 'seconds': round(time.time() - started, 2),
              'checked_at': datetime.now(timezone.utc).isoformat(),
              'boundary': 'Isolated PGDATA copy only; database record G1 not yet parsed.'}
    (ROOT / 'copy-summary.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
