#!/usr/bin/env python3
"""Durable, read-only progress monitor for non-protein source jobs."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import time

UNITS = [
    'nonprotein-resource-watch.service',
    'w1-nonprotein-content-audit-a1.service',
    'zinc2d-pair-bridge-shard0.service',
    'zinc2d-pair-bridge-shard1.service',
    'pubmed-xml-identifier-bridge.service',
    'pubchem-cid-three-independent-audit.service',
    'chem-missing-hf-raw-independent-audit.service',
    'w1-chebi-g1-0.service',
    'w1-chebi-g1-1.service',
    'w1-chebi-g1-2.service',
    'w1-chebi-g1-3.service',
]
WATCH_PREFIXES = ('nonprotein-', 'w1-', 'zinc2d-', 'pubmed-', 'pubchem-', 'pubchemqc-',
                  'jglaser-', 'fineweb-', 'finefineweb-', 'uspto-',
                  'moltextnet-', 'nucleic-', 'fantom-', 'f1-molnet-')
PROGRESS_DIRS = {
    'w1_content_receipts': '/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/content-audit-a1/parts',
    'nucleic_path_rows': '/nas/nas1/shared/wzc-nucleic-source-validation-20261024/attempt01/paths.jsonl',
    'pubchemqc_archive_member_rows': '/nas/nas1/shared/wzc-pubchemqc-archive-audit-20261024/member-full-a2/members.jsonl',
}
RECEIPT_DIRS = {
    'w1_bioassay_zip_receipts': '/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/bioassay-full-v1',
    'w1_bioassay_g2_observation_receipts': '/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/bioassay-observations-v2',
    'w1_msp_v2_receipts': '/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/msp-full-v2',
}
BYTE_DIRS = {
    'w1_spice_segment_bytes': '/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/spice-recovered-v1/segments32',
}
AUDIT_DIRS = {
    'w1_moleculenet_structure_audits': '/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/moleculenet-structures-v1/full',
}
CID_SMILES_DIR = Path('/nas/nas7/AI4AI/experiments/data/20261023_pubchem_cid_rules/production')
PUBCHEM_2D_AUDIT_DIR = Path('/nas/nas1/shared/wzc-pubchem-2d3d-cid-bridge-20261024/audit-2d-source-v1')
STALL_WATCH = {
    'w1_bioassay_g2_observation_receipts': ('w1-bioassay-observation-g2-v2.service', 2015, 30 * 60),
    'w1_spice_segment_bytes': ('w1-spice-segmented-recovery.service', 37479271148, 30 * 60),
    'pubchemqc_archive_member_rows': ('nonprotein-work-watch.service', 1432, 90 * 60),
    'pubchem_cid_smiles_output_bytes': ('nonprotein-work-watch.service', None, 90 * 60),
    'pubchem_2d_source_audit_pass': ('nonprotein-work-watch.service', 359, 30 * 60),
}


def unit_state(unit):
    proc = subprocess.run(['systemctl', '--user', 'show', unit, '-p', 'ActiveState', '-p', 'SubState', '-p', 'Result', '-p', 'ExecMainStatus', '--no-pager'], capture_output=True, text=True, timeout=10)
    return {'returncode': proc.returncode, **dict(line.split('=', 1) for line in proc.stdout.splitlines() if '=' in line)}


def discover_units():
    proc = subprocess.run(['systemctl', '--user', 'list-units', '--all', '--type=service', '--plain', '--no-legend', '--no-pager'],
                          capture_output=True, text=True, timeout=10)
    names = []
    if proc.returncode == 0:
        for line in proc.stdout.splitlines():
            parts = line.split()
            unit = next((part for part in parts[:2] if part.endswith('.service')), None)
            if unit and unit.startswith(WATCH_PREFIXES):
                names.append(unit)
    return sorted(set(UNITS + names))


def passed_json(path):
    try:
        return json.loads(path.read_text()).get('pass') is True
    except (OSError, ValueError):
        return False


def progress():
    result = {}
    for key, filename in PROGRESS_DIRS.items():
        path = Path(filename)
        if not path.exists():
            result[key] = None
        elif path.is_dir():
            result[key] = sum(1 for item in path.iterdir() if item.is_file() and item.suffix == '.json')
        else:
            # This count is for supervision only; final coverage uses its audited summary.
            with path.open('rb') as f:
                result[key] = sum(block.count(b'\n') for block in iter(lambda: f.read(1024 * 1024), b''))
    for key, dirname in RECEIPT_DIRS.items():
        path = Path(dirname)
        result[key] = sum(1 for _ in path.glob('*.receipt.json')) if path.exists() else 0
    for key, dirname in AUDIT_DIRS.items():
        path = Path(dirname)
        result[key] = sum(1 for _ in path.glob('*.independent-audit.json')) if path.exists() else 0
    for key, dirname in BYTE_DIRS.items():
        path = Path(dirname)
        result[key] = sum(item.stat().st_size for item in path.iterdir() if item.is_file()) if path.exists() else 0
    result['pubchem_cid_smiles_output_bytes'] = max(
        (path.stat().st_size for path in (
            CID_SMILES_DIR / 'CID-SMILES.jsonl.gz.partial',
            CID_SMILES_DIR / 'CID-SMILES.jsonl.gz') if path.exists()), default=0)
    result['pubchem_2d_source_audit_pass'] = sum(
        1 for path in PUBCHEM_2D_AUDIT_DIR.glob('Compound_*.json')
        if passed_json(path)) if PUBCHEM_2D_AUDIT_DIR.exists() else 0
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--interval', type=int, default=60)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    observations = args.out / 'observations.jsonl'
    first_observation = None
    last_observation = None
    observed_seconds = 0
    if observations.exists():
        with observations.open() as f:
            for line in f:
                observed = datetime.fromisoformat(json.loads(line)['utc'])
                if first_observation is None:
                    first_observation = observed
                if last_observation is not None:
                    # Credit only observed one-minute intervals; outages do not count.
                    observed_seconds += max(0, min(90, int((observed - last_observation).total_seconds())))
                last_observation = observed
    last_change = {}
    previous = args.out / 'latest.json'
    if previous.exists():
        try:
            last_change = json.loads(previous.read_text()).get('progress_last_change', {})
        except (OSError, ValueError):
            pass
    while True:
        states = {unit: unit_state(unit) for unit in discover_units()}
        alerts = []
        for unit, state in states.items():
            if state.get('ActiveState') == 'failed' or state.get('Result') not in (None, '', 'success'):
                alerts.append({'unit': unit, 'state': state.get('ActiveState'),
                               'result': state.get('Result'), 'exit': state.get('ExecMainStatus')})
        now = datetime.now(timezone.utc)
        if first_observation is None:
            first_observation = now
        if last_observation is not None:
            observed_seconds += max(0, min(90, int((now - last_observation).total_seconds())))
        last_observation = now
        current_progress = progress()
        for key, (unit, target, timeout) in STALL_WATCH.items():
            value = current_progress[key]
            old = last_change.get(key)
            if old is None or value != old['value']:
                last_change[key] = {'value': value, 'utc': now.isoformat()}
            else:
                complete = ((CID_SMILES_DIR / 'receipt.json').exists()
                            if key == 'pubchem_cid_smiles_output_bytes' else value >= target)
                if states.get(unit, {}).get('ActiveState') != 'active' or complete:
                    continue
                duration = (now - datetime.fromisoformat(old['utc'])).total_seconds()
                if duration >= timeout:
                    alerts.append({'unit': unit, 'state': 'active_but_progress_stalled',
                                   'metric': key, 'value': value, 'unchanged_seconds': int(duration)})
        item = {'utc': now.isoformat(),
                'supervision_start_utc': first_observation.isoformat(),
                'supervision_elapsed_seconds': int((now - first_observation).total_seconds()),
                'supervision_observed_seconds': observed_seconds,
                'ten_hours_observed': observed_seconds >= 36000,
                'units': states, 'progress': current_progress,
                'progress_last_change': last_change, 'alerts': alerts}
        with observations.open('a') as f:
            f.write(json.dumps(item, ensure_ascii=False) + '\n')
        temp = args.out / 'latest.json.tmp'
        temp.write_text(json.dumps(item, ensure_ascii=False, indent=2) + '\n')
        os.replace(temp, args.out / 'latest.json')
        if alerts:
            (args.out / 'unresolved-alerts.json').write_text(json.dumps({'utc': item['utc'], 'alerts': alerts}, ensure_ascii=False, indent=2) + '\n')
        else:
            (args.out / 'unresolved-alerts.json').unlink(missing_ok=True)
        time.sleep(max(30, args.interval))


if __name__ == '__main__':
    main()
