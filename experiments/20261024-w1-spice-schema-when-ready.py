#!/usr/bin/env python3
"""Inspect verified SPICE HDF5 root schema after isolated G0 recovery."""

from datetime import datetime, timezone
import itertools
import json
from pathlib import Path
import time

import h5py

ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/spice-recovered-v1')
RECEIPT = ROOT / 'receipt.json'


def plain(value):
    if isinstance(value, bytes):
        return value.decode('utf-8', 'replace')
    if hasattr(value, 'tolist'):
        value = value.tolist()
    if isinstance(value, (list, tuple)):
        return [plain(item) for item in value[:20]]
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return str(value)


def inspect(node, depth=0):
    item = {'kind': type(node).__name__, 'attrs': {key: plain(value) for key, value in node.attrs.items()}}
    if isinstance(node, h5py.Dataset):
        item['shape'] = list(node.shape)
        item['dtype'] = str(node.dtype)
        item['compression'] = node.compression
    elif isinstance(node, h5py.Group):
        item['child_count'] = len(node)
        if depth < 2:
            item['first_children'] = {key: inspect(node[key], depth + 1) for key in itertools.islice(node.keys(), 10)}
    return item


for _ in range(24 * 60):
    if RECEIPT.exists():
        rec = json.loads(RECEIPT.read_text())
        if rec.get('result') == 'PASS_G0_CONTENT' and rec.get('size') == 37479271148:
            path = Path(rec['path'])
            if not h5py.is_hdf5(path):
                raise SystemExit('verified SPICE bytes are not readable HDF5')
            with h5py.File(path, 'r') as source:
                report = {'result': 'PASS_SCHEMA_PREFLIGHT', 'source_path': str(path),
                          'g0_receipt': str(RECEIPT), 'root': inspect(source),
                          'checked_at': datetime.now(timezone.utc).isoformat(),
                          'boundary': 'Root and bounded child schema only; not full dataset G1.'}
            (ROOT / 'schema-preflight.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
            print(json.dumps({'result': report['result'], 'root_children': report['root']['child_count']}), flush=True)
            break
    time.sleep(60)
else:
    raise SystemExit('SPICE verified G0 object not ready after 24 hours')
