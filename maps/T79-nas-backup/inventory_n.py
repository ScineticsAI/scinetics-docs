#!/usr/bin/env python3
"""Low-priority, bounded top-level size inventory of N /users/wzc only."""
import json
import os
from pathlib import Path
import subprocess
import time

OUT = Path('/nas/nas8/users/wzc/docs/scratch/infra/nas-backup-queue-20261121/inventory.json')


def save(value):
    value['updated_at'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    temp = OUT.with_suffix('.tmp')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
    os.replace(temp, OUT)


def main():
    state = {'status':'RUNNING','pid':os.getpid(),'nodes':{}}
    save(state)
    for number in range(1, 9):
        path = f'/nas/nas{number}/users/wzc'
        state['current'] = path
        save(state)
        try:
            result = subprocess.run(['timeout','--kill-after=2','300','du','-xB1','--max-depth=1',path],
                                    capture_output=True,text=True,timeout=310)
            entries = {}
            for line in result.stdout.splitlines():
                size, name = line.split('\t', 1)
                entries[name] = int(size)
            state['nodes'][f'nas{number}'] = {'returncode':result.returncode,'entries':entries,
                                               'stderr':result.stderr[-160:]}
        except subprocess.TimeoutExpired:
            state['nodes'][f'nas{number}'] = {'status':'TIMEOUT_310S'}
        save(state)
    state.update(status='COMPLETE',current=None)
    save(state)


if __name__=='__main__':
    main()
