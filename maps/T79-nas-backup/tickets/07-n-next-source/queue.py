#!/usr/bin/env python3
"""Sequential, resumable transfer of DATA-confirmed frozen T55 r5 N sources."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
SOURCES = Path('/nas/nas8/users/wzc/docs/scratch/desk/stop-20261122/t55-frozen-backup-sources.json')
TRANSFER = HERE.parent / '06-n-stream-first' / 'transfer.py'
STATE = HERE / 'queue-status.json'


def record(**fields):
    old = json.loads(STATE.read_text()) if STATE.exists() else {}
    old.update(fields, updated_at=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
    temp = STATE.with_suffix('.tmp')
    temp.write_text(json.dumps(old, ensure_ascii=False, indent=2) + '\n')
    os.replace(temp, STATE)


def main():
    sources = json.loads(SOURCES.read_text())
    if [row['shard'] for row in sources] != list(range(2, 27)):
        raise RuntimeError('DATA source list is not exactly shards 02..26')
    record(status='RUNNING', run_id='t79-r5-shards02-26-stream-r1', pid=os.getpid(),
           total=len(sources), completed=0, current=None,
           source_list=str(SOURCES), started_at=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
    for row in sources:
        shard = row['shard']
        receipt = HERE / 'runs' / f'shard{shard:02d}'
        receipt.mkdir(parents=True, exist_ok=True)
        prior = receipt / 'status.json'
        if prior.exists() and json.loads(prior.read_text()).get('status') == 'COMPLETE':
            record(completed=shard-1, current=None)
            continue
        if '.partial' in row['source'] or not row['source'].startswith('/nas/nas3/users/wzc/datasets/'):
            raise RuntimeError(f'unsafe source for shard{shard:02d}')
        record(current=shard, current_source=row['source'])
        command = [sys.executable, str(TRANSFER), row['source'], str(receipt), row['version'],
                   f't79-r5-shard{shard:02d}-r1']
        with (receipt / 'driver.log').open('wb') as log:
            result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, timeout=7200)
        if result.returncode:
            record(status='FAILED', failed_shard=shard, exit_code=result.returncode)
            raise RuntimeError(f'shard{shard:02d} failed; see its status and driver.log')
        record(completed=shard-1, current=None)
    record(status='COMPLETE', completed=len(sources), current=None,
           finished_at=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        record(status='FAILED', error=str(exc))
        raise
