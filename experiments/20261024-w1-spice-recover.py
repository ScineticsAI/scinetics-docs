#!/usr/bin/env python3
"""Resume the frozen SPICE raw object into an isolated destination and verify it."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import time

URL = 'https://zenodo.org/records/10975225/files/SPICE-2.0.1.hdf5?download=1'
ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/spice-recovered-v1')
TARGET = ROOT / 'SPICE-2.0.1.hdf5'
EXPECTED_SIZE = 37479271148
EXPECTED_MD5 = 'bfba2224b6540e1390a579569b475510'


def md5(path):
    h = hashlib.md5()
    with path.open('rb') as stream:
        for part in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            h.update(part)
    return h.hexdigest()


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    for attempt in range(1, 101):
        size = TARGET.stat().st_size if TARGET.exists() else 0
        if size > EXPECTED_SIZE:
            raise RuntimeError(f'local file exceeds frozen size: {size}')
        if size < EXPECTED_SIZE:
            command = ['curl', '--location', '--fail', '--show-error', '--silent',
                       '--retry', '5', '--retry-all-errors', '--retry-delay', '20',
                       '--connect-timeout', '60', '--speed-limit', '10240', '--speed-time', '300',
                       '--continue-at', '-', '--output', str(TARGET), URL]
            result = subprocess.run(command)
            new_size = TARGET.stat().st_size if TARGET.exists() else 0
            print(json.dumps({'attempt': attempt, 'curl_exit': result.returncode, 'bytes': new_size}), flush=True)
            if result.returncode or new_size < EXPECTED_SIZE:
                time.sleep(60)
                continue
            if new_size > EXPECTED_SIZE:
                raise RuntimeError(f'download exceeds frozen size: {new_size}')
        digest = md5(TARGET)
        if digest != EXPECTED_MD5:
            (ROOT / 'FAILED-CHECKSUM.json').write_text(json.dumps({'size': TARGET.stat().st_size,
                                                                    'md5': digest, 'expected_md5': EXPECTED_MD5}, indent=2) + '\n')
            raise RuntimeError(f'frozen MD5 mismatch: {digest}')
        receipt = {'result': 'PASS_G0_CONTENT', 'url': URL, 'path': str(TARGET),
                   'size': EXPECTED_SIZE, 'md5': digest,
                   'checked_at': datetime.now(timezone.utc).isoformat()}
        (ROOT / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
        print(json.dumps(receipt), flush=True)
        return
    raise RuntimeError('SPICE transfer did not complete within 100 attempts')


if __name__ == '__main__':
    main()
