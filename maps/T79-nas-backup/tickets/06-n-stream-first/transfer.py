#!/usr/bin/env python3
"""Copy one frozen N directory to the new NAS as a bounded tar.zst stream."""
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import time

HERE = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent
SOURCE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('/nas/nas3/users/wzc/datasets/1121-scinetics-t55-r5-shard01-full-raw-sa-v1')
BASE = '/root/nfsdata/teams/scinetics/datasets/n-pool'
NAME = sys.argv[3] if len(sys.argv) > 3 else SOURCE.name
RUN_ID = sys.argv[4] if len(sys.argv) > 4 else 't79-nas3-shard01-stream-r1'
if not NAME or any(c not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-' for c in NAME + RUN_ID):
    raise ValueError('destination name and run ID must be safe path components')
STAGE = f'{BASE}/.incoming-{NAME}-{RUN_ID}'
FINAL = f'{BASE}/{NAME}'
STATE = HERE / 'status.json'


def record(**fields):
    value = json.loads(STATE.read_text()) if STATE.exists() else {}
    value.update(fields, updated_at=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
    temp = STATE.with_suffix('.tmp')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
    os.replace(temp, STATE)


def remote(command):
    return subprocess.run(['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=8', 'h01', command],
                          capture_output=True, text=True, timeout=60, check=True)


def main():
    HERE.mkdir(parents=True, exist_ok=True)
    if not SOURCE.is_dir() or not (SOURCE / 'manifest.json').is_file():
        raise RuntimeError('frozen source or manifest unavailable')
    if sum(f.stat().st_size for f in SOURCE.rglob('*') if f.is_file()) > 10_000_000_000:
        raise RuntimeError('this stream exceeds the 10 GB pack limit')
    remote(f'sudo -n mkdir -p {shlex.quote(BASE)} && sudo -n test ! -e {shlex.quote(FINAL)} && '
           f'sudo -n test ! -e {shlex.quote(STAGE)} && sudo -n mkdir -m 0700 {shlex.quote(STAGE)}')
    record(status='STREAMING', run_id=RUN_ID, pid=os.getpid(),
           source=str(SOURCE), target=FINAL, stage=STAGE, compressed_bytes_sent=0,
           started_at=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
    with (HERE / 'tar.stderr').open('wb') as tarerr, (HERE / 'zstd.stderr').open('wb') as zerr, \
            (HERE / 'ssh.stderr').open('wb') as ssherr:
        tar = subprocess.Popen(['tar', '-C', str(SOURCE), '-cf', '-', '.'], stdout=subprocess.PIPE, stderr=tarerr)
        zstd = subprocess.Popen(['zstd', '-1', '-c'], stdin=tar.stdout, stdout=subprocess.PIPE, stderr=zerr)
        tar.stdout.close()
        ssh = subprocess.Popen(['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=8', 'h01',
                                f'bash -o pipefail -c "zstd -d -c | sudo -n tar -C {shlex.quote(STAGE)} -xf -"'],
                               stdin=subprocess.PIPE, stderr=ssherr)
        sent = 0
        try:
            while chunk := zstd.stdout.read(1024 * 1024):
                ssh.stdin.write(chunk)
                sent += len(chunk)
                if sent // (64 * 1024 * 1024) != (sent - len(chunk)) // (64 * 1024 * 1024):
                    record(compressed_bytes_sent=sent)
            ssh.stdin.close()
            codes = {'tar': tar.wait(), 'zstd': zstd.wait(), 'ssh': ssh.wait()}
            record(compressed_bytes_sent=sent, process_exit_codes=codes)
            if any(codes.values()):
                raise RuntimeError(f'stream failed: {codes}')
        finally:
            for process in (tar, zstd, ssh):
                if process.poll() is None:
                    process.terminate()
    remote(f'sudo -n test -r {shlex.quote(STAGE + "/manifest.json")} && sudo -n test ! -e {shlex.quote(FINAL)} && '
           f'sudo -n mv -T {shlex.quote(STAGE)} {shlex.quote(FINAL)}')
    record(status='COMPLETE', published_at=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        record(status='FAILED', error=str(exc))
        raise
