#!/usr/bin/env python3
"""Run GNPS→ChEBI evidence annotation after both consistency audits pass."""
import json
from pathlib import Path
import subprocess
import time

ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1')
DOCS = Path('/nas/nas8/users/wzc/docs/experiments')
for _ in range(12 * 60):
    reports = [ROOT / f'gnps-key-consistency-v1/full/{name}/independent-audit.json'
               for name in ('gnps-all', 'gnps-library')]
    if all(p.exists() and json.loads(p.read_text()).get('status') == 'PASS' for p in reports):
        break
    time.sleep(60)
else:
    raise SystemExit('GNPS full source consistency audits not PASS within 12 hours')
python = '/nas/nas8/users/wzc/envs/scinetics-data/bin/python'
subprocess.run([python, str(DOCS / '20261024-w1-gnps-chebi-evidence.py')], check=True)
subprocess.run([python, str(DOCS / '20261024-w1-gnps-chebi-evidence-audit.py')], check=True)
