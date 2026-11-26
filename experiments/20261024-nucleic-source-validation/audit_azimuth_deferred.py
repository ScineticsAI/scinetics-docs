#!/usr/bin/env python3
"""Check that mouse and non-transcript Excel rows remain outside human edges."""
import collections
import gzip
import hashlib
import json
import re
from pathlib import Path

ROOT = Path('/nas/nas1/shared/wzc-nucleic-source-validation-20261024/azimuth-ensembl-full-a1')
MOUSE = re.compile(r'ENSMUST[0-9]+(?:\.[0-9]+)?\Z')
HUMAN = re.compile(r'ENST[0-9]+(?:\.[0-9]+)?\Z')


def main():
    summary = json.loads((ROOT / 'summary.json').read_text())
    issues = collections.Counter()
    deferred_ids = set()
    categories = collections.Counter()
    digest = hashlib.sha256()
    with gzip.open(ROOT / 'deferred.jsonl.gz','rb') as stream:
        for line in stream:
            digest.update(line)
            row = json.loads(line)
            source_id = row['source_record_id']
            if source_id in deferred_ids:issues['duplicate_deferred_locator'] += 1
            deferred_ids.add(source_id)
            literal = row['transcript_literal']
            reason = row['reason']
            if MOUSE.fullmatch(literal):
                categories['mouse'] += 1
                if reason != 'mouse_transcript_not_in_human_ensembl_source':issues['bad_mouse_reason'] += 1
            else:
                categories['other'] += 1
                if HUMAN.fullmatch(literal) or reason != 'no_human_or_mouse_transcript_id_in_declared_column':issues['bad_other_reason'] += 1
    if digest.hexdigest() != summary['deferred_uncompressed_sha256']:issues['deferred_sha_mismatch'] += 1
    if categories['mouse'] != summary['counts']['mouse_ensmust_deferred'] or categories['other'] != summary['counts']['non_transcript_or_header_rows']:
        issues['deferred_category_count_mismatch'] += 1
    human_ids = set()
    for filename in ('edges.jsonl.gz','unresolved.jsonl.gz'):
        with gzip.open(ROOT / filename,'rt') as stream:
            for line in stream:
                row = json.loads(line)
                source_id = row['azimuth']['source_record_id'] if 'azimuth' in row else row['source_record_id']
                if source_id in deferred_ids:issues['deferred_row_entered_human_output'] += 1
                human_ids.add(source_id)
    if len(human_ids) != summary['counts']['human_enst_rows_all']:issues['human_source_locator_count_mismatch'] += 1
    report = {'schema':'azimuth-ensembl-deferred-isolation-audit-v1',
              'state':'PASS' if not issues else 'FAIL','deferred_rows':len(deferred_ids),
              'categories':dict(categories),'human_source_rows':len(human_ids),'issues':dict(issues)}
    (ROOT/'deferred-isolation-audit.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps(report,sort_keys=True))
    if issues:raise SystemExit(1)


if __name__=='__main__':main()
