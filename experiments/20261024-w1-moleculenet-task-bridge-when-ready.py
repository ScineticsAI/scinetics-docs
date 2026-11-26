#!/usr/bin/env python3
"""Start cross-task key candidate bridge only after all per-task audits pass."""
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1')
STRUCT = ROOT / 'moleculenet-structures-v1/full'
BACE = ROOT / 'moleculenet-bace-mol-v1/full/independent-audit.json'


def ready():
    files = list(STRUCT.glob('*.independent-audit.json')) if STRUCT.exists() else []
    if len(files) != 15 or not BACE.exists():
        return False
    if json.loads(BACE.read_text()).get('status') != 'PASS':
        raise RuntimeError('BACE supplemental audit failed')
    for path in files:
        if json.loads(path.read_text()).get('status') != 'PASS':
            raise RuntimeError(f'MoleculeNet structure audit failed: {path}')
    return True


def main():
    while not ready():
        time.sleep(60)
    for name in ('20261024-w1-moleculenet-task-bridge.py',
                 '20261024-w1-moleculenet-task-bridge-audit.py'):
        subprocess.run([sys.executable, str(HERE / name)], check=True)


if __name__ == '__main__':
    main()
