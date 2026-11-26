#!/usr/bin/env python3
"""Rfam region accession.version to SILVA native header candidate join."""
import argparse
import collections
import datetime as dt
import gzip
import hashlib
import json
import pathlib
import re

RFAM = pathlib.Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/nucleic-native-v2/rfam_regions.jsonl.gz')
RFAM_RECEIPT = RFAM.with_name('rfam_regions.receipt.json')
G1 = pathlib.Path('/nas/nas7/AI4AI/experiments/data/20261022_parallel_production/nucleic')
SILVA_RUNS = ('599cc951defbabc8', '21414b5e6a35aa65')
ACC = re.compile(r'^(.+\.\d+)\.\d+$')


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda: f.read(4 * 1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--limit', type=int, default=0)
    args = ap.parse_args()
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    rfam_receipt = json.loads(RFAM_RECEIPT.read_text())
    if sha(RFAM) != rfam_receipt['output_sha256']:
        raise ValueError('Rfam G1 output changed')
    silva = collections.defaultdict(list)
    silva_bad_header = 0
    silva_rows = 0
    for run in SILVA_RUNS:
        receipt = json.loads((G1 / run / 'receipt.json').read_text())
        for part in receipt['parts']:
            with gzip.open(G1 / run / part['name'], 'rt') as f:
                for line in f:
                    x = json.loads(line)
                    silva_rows += 1
                    m = ACC.match(x['native_id'])
                    if x.get('status') != 'source_parsed' or not m:
                        silva_bad_header += 1
                        continue
                    silva[m[1]].append((x['source_record_id'], run, x['native_id']))
    counts = collections.Counter()
    edge_count = 0
    with gzip.open(RFAM, 'rt') as src, gzip.open(out / 'edges.jsonl.gz', 'wt', compresslevel=6) as dest:
        for line in src:
            x = json.loads(line)
            counts['rfam_rows'] += 1
            accession = x['fields'][1] if len(x.get('fields', [])) > 1 else None
            matches = silva.get(accession, [])
            if not matches:
                counts['unmatched'] += 1
            elif len(matches) == 1:
                counts['one_target'] += 1
            else:
                counts['multiple_targets'] += 1
            for source_record_id, run, native_id in matches:
                edge = dict(relation='exact_native_accession_version_candidate',
                            rfam_family=x['id'], rfam_sequence_accession=accession,
                            rfam_source_path=rfam_receipt['source_path'],
                            rfam_source_sha256=rfam_receipt['source_sha256'],
                            rfam_source_offset=x['offset'], rfam_source_end_line=x['end_line'],
                            silva_source_record_id=source_record_id,
                            silva_source_run=run, silva_native_id=native_id,
                            identity_status='candidate_only_no_region_or_taxon_merge')
                dest.write(json.dumps(edge, sort_keys=True) + '\n')
                edge_count += 1
            if args.limit and counts['rfam_rows'] >= args.limit:
                break
    expected = args.limit or rfam_receipt['counts']['accepted']
    state = 'PILOT' if args.limit else ('COMPLETE' if counts['rfam_rows'] == expected else 'FAIL')
    summary = dict(state=state, observed_at=dt.datetime.now(dt.timezone.utc).isoformat(),
                   rfam_source_records=counts['rfam_rows'], expected_rfam_source_records=expected,
                   rfam_source_sha256=rfam_receipt['source_sha256'], rfam_output_sha256=rfam_receipt['output_sha256'],
                   silva_source_records=silva_rows, silva_unparsed_header=silva_bad_header,
                   silva_distinct_accessions=len(silva), candidate_edges=edge_count,
                   outcomes=dict(counts), output_sha256=sha(out / 'edges.jsonl.gz'),
                   code_sha256=sha(pathlib.Path(__file__)),
                   boundary='Accession.version string join only; no region coordinate, molecule identity or taxon equivalence accepted.')
    (out / 'summary.json').write_text(json.dumps(summary, indent=2, sort_keys=True) + '\n')
    print(json.dumps(summary, sort_keys=True))
    if state == 'FAIL':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
