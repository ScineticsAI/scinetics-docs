#!/usr/bin/env python3
"""Run the independent MSP audit after all four production receipts exist."""

import json
import subprocess
import sys
import time
from pathlib import Path

OUT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/msp-full-v2')
NAMES = ('massbank-nist', 'massbank-riken', 'gnps-all', 'gnps-library')
SCRIPT = Path('/nas/nas8/users/wzc/docs/experiments/20261024-w1-msp-audit.py')


def ready():
    for name in NAMES:
        path = OUT / (name + '.receipt.json')
        if not path.exists():
            return False
        receipt = json.loads(path.read_text())
        if receipt.get('limit') != 0 or not Path(receipt['output_path']).exists():
            return False
    return True


for _ in range(12 * 60):
    if ready():
        sys.exit(subprocess.call(['/usr/bin/python3', str(SCRIPT), '--out', str(OUT)]))
    time.sleep(60)
raise SystemExit('MSP production receipts not complete after 12 hours')
