#!/usr/bin/env python3
"""Independent all-row source membership check for cross-GSM UTR groups."""
import collections
import gzip
import hashlib
import json
import pathlib

OUT = pathlib.Path('/nas/nas1/shared/wzc-nucleic-source-validation-20261024/rnagenesis-exact-utr-a1')
G1 = pathlib.Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/rnagenesis-native-v1')
GSMS = ('GSM3130435', 'GSM3130443', 'GSM4084997')


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda: f.read(4 * 1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()


def main():
    summary = json.loads((OUT / 'summary.json').read_text())
    source = {}
    counts = {}
    for gsm in GSMS:
        n = 0
        with gzip.open(G1 / (gsm + '.jsonl.gz'), 'rt') as f:
            for line in f:
                x = json.loads(line)
                source[(gsm, x['row'], x['offset'])] = (x['utr_sha256'], x['utr_length'], x['raw_line_sha256'])
                n += 1
        counts[gsm] = n
    issues = collections.Counter()
    groups = records = 0
    pairs = collections.Counter()
    with gzip.open(OUT / 'cross-gsm-groups.jsonl.gz', 'rt') as f:
        for line in f:
            item = json.loads(line)
            groups += 1
            seen = set()
            for member in item['members']:
                records += 1
                gsm = member['gsm']
                seen.add(gsm)
                actual = source.get((gsm, member['row'], member['offset']))
                if actual != (item['sequence_sha256'], item['sequence_length'], member['raw_line_sha256']):
                    issues['source_member_or_hash_mismatch'] += 1
            if len(seen) < 2:
                issues['not_cross_gsm'] += 1
            ss = sorted(seen)
            for i,a in enumerate(ss):
                for b in ss[i+1:]:
                    pairs[a+'|'+b] += 1
    if groups != summary['cross_gsm_sequence_groups'] or records != summary['cross_gsm_source_records'] or counts != summary['source_records'] or dict(pairs) != summary['cross_groups_by_gsm_pair'] or sha(OUT / 'cross-gsm-groups.jsonl.gz') != summary['output_sha256']:
        issues['aggregate_or_sha'] += 1
    result = dict(state='PASS' if not issues else 'FAIL', source_rows=counts,
                  cross_groups=groups, source_members=records, issues=dict(issues),
                  boundary='All G1 source locators and sequence/row hashes checked; assay measurement equivalence not accepted.')
    (OUT / 'independent-audit.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print(json.dumps(result, sort_keys=True))
    if issues:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
