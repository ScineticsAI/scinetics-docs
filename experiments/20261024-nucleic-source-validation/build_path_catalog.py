#!/usr/bin/env python3
"""Reconcile frozen NAS4 hashes with current paths; no source content is changed."""
import argparse
import collections
import datetime as dt
import json
import os
import pathlib
import sqlite3

ROOT = pathlib.Path('/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1')
DB = pathlib.Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/nas4-content-hash-v2/file-hashes.sqlite')
DIRECT = {
    'ensembl-116-human-grch38': 'Ensembl 116 human GRCh38',
    'rfam-15.1': 'Rfam 15.1',
    'jaspar-2026-core': 'JASPAR 2026 CORE',
    'rnacentral-27.0': 'RNAcentral 27.0 active',
    'silva-138.1': 'SILVA 138.1',
    'encode-screen-registry-v4-grch38': 'ENCODE SCREEN V4 GRCh38',
    'fantom5-2019-12-20-human-hg19': 'FANTOM5 human hg19',
    'epdnew-human': 'EPDnew human release 006',
    'deepstarr-zenodo-5502060': 'DeepSTARR Zenodo 5502060',
    'azimuth': 'Azimuth git 84eb013',
}
DELIVERY = {
    'ensembl-116-homo-sapiens-grch38-dna': DIRECT['ensembl-116-human-grch38'],
    'ensembl-116-homo-sapiens-grch38-rna': DIRECT['ensembl-116-human-grch38'],
    'encode-screen-registry-v4-grch38': DIRECT['encode-screen-registry-v4-grch38'],
    'fantom5-2019-12-20-human-hg19': DIRECT['fantom5-2019-12-20-human-hg19'],
    'epdnew-human-rel-006': DIRECT['epdnew-human'],
    'deepstarr-ena-human-hct116': 'ENA DeepSTARR PRJNA762359 human',
    'change-seq-prjna625995': 'Change-seq PRJNA625995',
    'expression-atlas-human': 'Expression Atlas human',
}


def classify(path):
    parts = pathlib.PurePosixPath(path).parts
    if len(parts) < 3 or parts[0] != 'raw':
        return None, None
    if parts[1] in DIRECT:
        return DIRECT[parts[1]], 'independent_source_dir'
    if parts[1] in ('human-dna', 'human-rna') and len(parts) >= 4:
        if parts[2] == 'rnagenesis-utr-human' and len(parts) >= 5:
            for gsm in ('GSM3130435', 'GSM3130443', 'GSM4084997'):
                if gsm.lower() in parts[3].lower() or gsm.lower() in parts[-1].lower():
                    return 'RNAGenesis UTR ' + gsm, 'delivery_view'
        return DELIVERY.get(parts[2]), 'delivery_view'
    return None, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--probe-read', action='store_true', help='open one byte from each source object')
    args = ap.parse_args()
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(f'file:{DB}?mode=ro&immutable=1', uri=True)
    sums = collections.defaultdict(lambda: collections.Counter())
    issues = collections.Counter()
    examples = collections.defaultdict(list)
    total = 0
    with (out / 'paths.jsonl').open('w') as fp:
        for path, size, mtime_ns, state, sha in con.execute('SELECT path,size,mtime_ns,state,sha256 FROM files ORDER BY path'):
            dataset, view = classify(path)
            if dataset is None:
                issues['unclassified'] += 1
                if len(examples['unclassified']) < 20:
                    examples['unclassified'].append(path)
                continue
            total += 1
            full = ROOT / path
            record = dict(dataset=dataset, view=view, storage_domain='H100_NAS4', version=dataset,
                          absolute_path=str(full), relative_path=path, frozen_bytes=size,
                          frozen_mtime_ns=mtime_ns, frozen_sha256=sha, frozen_hash_state=state)
            try:
                st = full.stat()
                record['current_bytes'] = st.st_size
                record['current_mtime_ns'] = st.st_mtime_ns
                record['current_dev'] = st.st_dev
                record['current_inode'] = st.st_ino
                record['stat_matches_frozen'] = st.st_size == size and st.st_mtime_ns == mtime_ns
                if not record['stat_matches_frozen']:
                    issues['stat_changed'] += 1
                if args.probe_read:
                    with full.open('rb') as src:
                        src.read(1)
                    record['read_probe'] = 'ok'
                else:
                    record['read_probe'] = 'not_attempted'
            except OSError as exc:
                record['read_probe'] = type(exc).__name__
                record['read_error'] = str(exc)
                issues['unreadable_or_missing'] += 1
                if len(examples['unreadable_or_missing']) < 20:
                    examples['unreadable_or_missing'].append(str(full))
            sums[dataset]['paths'] += 1
            sums[dataset]['bytes'] += size
            sums[dataset][view] += 1
            if state != 'ok' or not sha:
                issues['hash_receipt_missing'] += 1
            fp.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + '\n')
    result = dict(observed_at=dt.datetime.now(dt.timezone.utc).isoformat(), root=str(ROOT),
                  frozen_db=str(DB), total_classified_paths=total,
                  datasets={k: dict(v) for k, v in sorted(sums.items())},
                  issues=dict(issues), issue_examples=dict(examples),
                  interpretation='Current stat/read probe is not a fresh content SHA; frozen SHA is the prior G0 receipt.')
    (out / 'summary.json').write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + '\n')
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == '__main__':
    main()
