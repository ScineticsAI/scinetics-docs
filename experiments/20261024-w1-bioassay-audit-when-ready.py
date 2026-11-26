#!/usr/bin/env python3
"""Wait for the 2,015 BioAssay G1 receipts and then independently replay them."""

import subprocess
import sys
import time
from pathlib import Path

OUT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/bioassay-full-v1')
SCRIPT = Path('/nas/nas8/users/wzc/docs/experiments/20261024-w1-bioassay-audit.py')

for _ in range(12 * 60):
    if len(list(OUT.glob('*.receipt.json'))) == 2015:
        sys.exit(subprocess.call(['/usr/bin/python3', str(SCRIPT), '--workers', '12']))
    time.sleep(60)
raise SystemExit('BioAssay production receipts not complete after 12 hours')
