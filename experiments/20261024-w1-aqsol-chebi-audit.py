#!/usr/bin/env python3
"""Independently replay every exact AqSolDB–ChEBI candidate edge."""

from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import re

ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1')
OUT = ROOT / 'aqsol-chebi-exact-v1'
KEY = re.compile(r'^[A-Z]{14}-[A-Z]{10}-[A-Z]$')


def checksum(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        while part := stream.read(8 * 1024 * 1024):
            h.update(part)
    return h.hexdigest()


def records(path):
    with gzip.open(path, 'rt') as stream:
        for line in stream:
            yield json.loads(line)


def main():
    receipt = json.loads((OUT / 'receipt.json').read_text())
    aq = Path(receipt['aqsol_input'])
    ch = Path(receipt['chebi_input'])
    edge = Path(receipt['edge_output'])
    unmatched = Path(receipt['unmatched_output'])
    expected_hashes = ((aq, receipt['aqsol_sha256']), (ch, receipt['chebi_sha256']),
                       (edge, receipt['edge_sha256']), (unmatched, receipt['unmatched_sha256']))
    if any(checksum(path) != expected for path, expected in expected_hashes):
        raise AssertionError('source or output SHA mismatch')
    native = json.loads((ROOT / 'native-v1/independent-audit.json').read_text())
    chebi_audit = json.loads((ROOT / 'chebi-full-v1/independent-audit.json').read_text())
    if not any(x['source'] == 'aqsol' and x['result'] == 'PASS' for x in native) or chebi_audit['views']['chebi.sdf.gz']['result'] != 'PASS':
        raise AssertionError('input G1 independent audit missing')
    by_key = defaultdict(list)
    ch_counts = Counter()
    for item in records(ch):
        ch_counts['rows'] += 1
        values = set(item['fields'].get('INCHIKEY', []))
        if not values:
            ch_counts['no_key'] += 1
        for key in values:
            if KEY.fullmatch(key):
                by_key[key].append(item)
                ch_counts['valid_key_values'] += 1
            else:
                ch_counts['invalid_key_values'] += 1
    if dict(ch_counts) != receipt['chebi_counts']:
        raise AssertionError('ChEBI key denominator mismatch')
    counts = Counter()
    with gzip.open(edge, 'rt') as edges, gzip.open(unmatched, 'rt') as misses:
        for obs in records(aq):
            counts['aqsol_rows'] += 1
            key = obs['raw_fields'].get('InChIKey', '')
            hits = by_key.get(key, ()) if KEY.fullmatch(key) else ()
            if not KEY.fullmatch(key):
                reason = 'missing_key' if not key else 'invalid_key'
                counts[reason] += 1
            elif not hits:
                reason = 'no_exact_hit'
                counts[reason] += 1
            else:
                counts['matched_observations'] += 1
                if len(hits) > 1:
                    counts['multi_hit_observations'] += 1
                for hit in hits:
                    line = edges.readline()
                    if not line:
                        raise AssertionError('missing candidate edge')
                    actual = json.loads(line)
                    wanted = {'aqsol_id': obs['raw_fields']['ID'], 'aqsol_ordinal': obs['ordinal'],
                              'aqsol_source_path': obs['source_path'], 'inchikey_literal': key,
                              'chebi_id': hit['source_id'], 'chebi_ordinal': hit['ordinal'],
                              'chebi_source_path': hit['source_path'],
                              'chebi_uncompressed_start': hit['uncompressed_start'],
                              'chebi_uncompressed_end': hit['uncompressed_end'],
                              'relation': 'exact_inchikey_candidate', 'rule_version': 'w1-aqsol-chebi-exact-v1'}
                    if actual != wanted:
                        raise AssertionError(f'candidate edge mismatch at AqSolDB {obs["ordinal"]}')
                    counts['candidate_edges'] += 1
            if not hits:
                line = misses.readline()
                if not line or json.loads(line) != {'aqsol_id': obs['raw_fields']['ID'], 'aqsol_ordinal': obs['ordinal'],
                                                    'inchikey_literal': key, 'reason': reason}:
                    raise AssertionError(f'unmatched ledger mismatch at AqSolDB {obs["ordinal"]}')
        if edges.readline() or misses.readline():
            raise AssertionError('extra output rows')
    if dict(counts) != receipt['counts'] or counts['aqsol_rows'] != 9982:
        raise AssertionError('AqSolDB denominator mismatch')
    report = {'result': 'PASS', 'counts': dict(counts), 'chebi_counts': dict(ch_counts),
              'input_and_output_sha256_checked': True,
              'input_g1_independent_audits_checked': True}
    (OUT / 'independent-audit.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report))


if __name__ == '__main__':
    main()
