#!/usr/bin/env python3
"""Run BioAssay explicit-identifier production and replay only after G1 PASS."""

import json
from pathlib import Path
import subprocess
import time

G1_AUDIT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/bioassay-full-v1/independent-audit.json')
G2_OUT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/bioassay-observations-v2')
PRODUCE = '/nas/nas8/users/wzc/docs/experiments/20261024-w1-bioassay-observation-bridge.py'
AUDIT = '/nas/nas8/users/wzc/docs/experiments/20261024-w1-bioassay-observation-audit.py'

for _ in range(12 * 60):
    if G1_AUDIT.exists():
        report = json.loads(G1_AUDIT.read_text())
        if report.get('result') == 'PASS' and report.get('zip_files') == 2015:
            break
    time.sleep(60)
else:
    raise SystemExit('BioAssay G1 independent audit not PASS after 12 hours')

subprocess.run(['/usr/bin/python3', PRODUCE, '--workers', '16'], check=True)
if len(list(G2_OUT.glob('*.receipt.json'))) != 2015:
    raise SystemExit('BioAssay G2 production receipts incomplete')
subprocess.run(['/usr/bin/python3', AUDIT, '--workers', '12'], check=True)
