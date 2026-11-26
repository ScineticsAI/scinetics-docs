#!/usr/bin/env python3
"""Resume frozen SPICE bytes in disjoint HTTP ranges, then verify whole MD5."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import threading
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

URL = 'https://zenodo.org/records/10975225/files/SPICE-2.0.1.hdf5?download=1'
ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/spice-recovered-v1')
PARTS = ROOT / 'segments32'
TARGET = ROOT / 'SPICE-2.0.1.hdf5'
TEMP = ROOT / 'SPICE-2.0.1.hdf5.complete.tmp'
SIZE = 37479271148
EXPECTED_MD5 = 'bfba2224b6540e1390a579569b475510'
N = 32
LENGTH = (SIZE + N - 1) // N
lock = threading.Lock()


def segment_bounds(index):
    start = index * LENGTH
    end = min(SIZE, (index + 1) * LENGTH) - 1
    return start, end


def one(index):
    start, end = segment_bounds(index)
    part = PARTS / f'seg{index:02d}'
    expected = end - start + 1
    for attempt in range(1, 501):
        existing = part.stat().st_size if part.exists() else 0
        if existing == expected:
            return {'segment': index, 'bytes': existing, 'attempts': attempt - 1}
        if existing > expected:
            raise RuntimeError(f'segment {index}: oversized {existing}>{expected}')
        requested_start = start + existing
        request = Request(URL, headers={'Range': f'bytes={requested_start}-{end}', 'Accept-Encoding': 'identity'})
        try:
            with urlopen(request, timeout=120) as response:
                content_range = response.headers.get('Content-Range', '')
                wanted = f'bytes {requested_start}-{end}/{SIZE}'
                if response.status != 206 or content_range != wanted:
                    raise RuntimeError(f'segment {index}: HTTP {response.status} Content-Range {content_range!r}, wanted {wanted!r}')
                with part.open('ab') as out:
                    while block := response.read(1024 * 1024):
                        if out.tell() + len(block) > expected:
                            raise RuntimeError(f'segment {index}: response overflow')
                        out.write(block)
        except (HTTPError, URLError, TimeoutError, ConnectionError, OSError) as exc:
            with lock:
                print(json.dumps({'segment': index, 'attempt': attempt, 'bytes': part.stat().st_size if part.exists() else 0,
                                  'error': type(exc).__name__ + ': ' + str(exc)[:160]}), flush=True)
            time.sleep(min(120, 10 + attempt))
        else:
            with lock:
                print(json.dumps({'segment': index, 'attempt': attempt, 'bytes': part.stat().st_size}), flush=True)
    raise RuntimeError(f'segment {index}: 500 attempts exhausted')


def main():
    PARTS.mkdir(parents=True, exist_ok=True)
    # Reuse only our own previously downloaded prefix; whole-file MD5 remains the acceptance gate.
    if TARGET.exists() and not (PARTS / 'seg00').exists():
        with TARGET.open('rb') as old, (PARTS / 'seg00').open('wb') as first:
            remaining = segment_bounds(0)[1] + 1
            while remaining:
                block = old.read(min(8 * 1024 * 1024, remaining))
                if not block:
                    break
                first.write(block)
                remaining -= len(block)
    with ThreadPoolExecutor(max_workers=N) as pool:
        futures = [pool.submit(one, index) for index in range(N)]
        for future in as_completed(futures):
            print(json.dumps(future.result()), flush=True)
    checksum = hashlib.md5()
    with TEMP.open('wb') as complete:
        for index in range(N):
            start, end = segment_bounds(index)
            part = PARTS / f'seg{index:02d}'
            if part.stat().st_size != end - start + 1:
                raise RuntimeError(f'segment {index}: wrong final size')
            with part.open('rb') as source:
                while block := source.read(8 * 1024 * 1024):
                    checksum.update(block)
                    complete.write(block)
    if TEMP.stat().st_size != SIZE or checksum.hexdigest() != EXPECTED_MD5:
        failure = {'actual_bytes': TEMP.stat().st_size, 'actual_md5': checksum.hexdigest(),
                   'expected_bytes': SIZE, 'expected_md5': EXPECTED_MD5}
        (ROOT / 'FAILED-CHECKSUM.json').write_text(json.dumps(failure, indent=2) + '\n')
        raise RuntimeError(f'whole-file SPICE mismatch: {failure}')
    TEMP.replace(TARGET)
    receipt = {'result': 'PASS_G0_CONTENT', 'url': URL, 'path': str(TARGET), 'size': SIZE,
               'md5': checksum.hexdigest(), 'ranges': N,
               'checked_at': datetime.now(timezone.utc).isoformat()}
    (ROOT / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt), flush=True)


if __name__ == '__main__':
    main()
