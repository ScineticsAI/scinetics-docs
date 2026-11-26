#!/usr/bin/env python3
"""Group exact UTR strings across three original GSM data files."""
import collections
import datetime as dt
import gzip
import hashlib
import json
import pathlib

RECEIPT = pathlib.Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/rnagenesis-native-v1/receipt.json')
OUT = pathlib.Path('/nas/nas1/shared/wzc-nucleic-source-validation-20261024/rnagenesis-exact-utr-a1')


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda: f.read(4 * 1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    receipt = json.loads(RECEIPT.read_text())
    groups = collections.defaultdict(list)
    per_source = {}
    for gsm, source in receipt['sources'].items():
        path = pathlib.Path(source['output'])
        if sha(path) != source['output_sha256']:
            raise ValueError(f'G1 output SHA changed: {gsm}')
        count = 0
        with gzip.open(path, 'rt') as f:
            for line in f:
                item = json.loads(line)
                count += 1
                if not item['ok']:
                    raise ValueError(f'G1 rejected item: {gsm}:{count}')
                key = (item['utr_sha256'], item['utr_length'])
                groups[key].append(dict(gsm=gsm, row=item['row'], offset=item['offset'],
                                        raw_line_sha256=item['raw_line_sha256'],
                                        source_path=source['path'], source_sha256=source['source_sha256']))
        if count != source['counts']['accepted']:
            raise ValueError(f'G1 source row count changed: {gsm}')
        per_source[gsm] = count
    cross_groups = cross_records = within_source_repeat_groups = 0
    by_gsm_pair = collections.Counter()
    with gzip.open(OUT / 'cross-gsm-groups.jsonl.gz', 'wt', compresslevel=6) as dest:
        for (seq_sha, length), members in groups.items():
            sources = {x['gsm'] for x in members}
            counts = collections.Counter(x['gsm'] for x in members)
            if any(n > 1 for n in counts.values()):
                within_source_repeat_groups += 1
            if len(sources) < 2:
                continue
            cross_groups += 1
            cross_records += len(members)
            for a in sorted(sources):
                for b in sorted(sources):
                    if a < b:
                        by_gsm_pair[a + '|' + b] += 1
            dest.write(json.dumps(dict(relation='exact_utr_sequence_candidate',
                                       sequence_sha256=seq_sha, sequence_length=length,
                                       sources=sorted(sources), members=members,
                                       identity_status='candidate_only_no_measurement_merge'), sort_keys=True) + '\n')
    result = dict(state='COMPLETE', observed_at=dt.datetime.now(dt.timezone.utc).isoformat(),
                  source_records=per_source, distinct_sequence_hashes=len(groups),
                  within_source_repeated_sequence_groups=within_source_repeat_groups,
                  cross_gsm_sequence_groups=cross_groups, cross_gsm_source_records=cross_records,
                  cross_groups_by_gsm_pair=dict(by_gsm_pair), output_sha256=sha(OUT / 'cross-gsm-groups.jsonl.gz'),
                  receipt_sha256=sha(RECEIPT), code_sha256=sha(pathlib.Path(__file__)),
                  boundary='Exact UTR string groups only; sample and assay measures remain source-specific.')
    (OUT / 'summary.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
