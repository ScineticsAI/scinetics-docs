#!/usr/bin/env python3
"""Rebuild and verify every Rhea RDF participant path from audited source views."""
import argparse
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1')
SOURCE = ROOT / 'rhea-rdf-views-v1/rhea.rdf.gz/full/records.jsonl.gz'
XML = ROOT / 'rhea-xml-v1/full/entries.jsonl.gz'
CHEBI = ROOT / 'chebi-full-v1/chebi.sdf.gz.jsonl.gz'
OUT = ROOT / 'rhea-participants-v1'
PRED = '{http://rdf.rhea-db.org/}'


def digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while chunk := f.read(4 << 20):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=0)
    args = ap.parse_args()
    folder = OUT / ('pilot1000' if args.limit else 'full')
    receipt = json.loads((folder / 'receipt.json').read_text())
    assert json.loads((ROOT / 'rhea-rdf-views-v1/rhea.rdf.gz/full/independent-audit.json').read_text())['status'] == 'PASS'
    assert digest(SOURCE) == receipt['rdf_g1_sha256']
    assert digest(XML) == receipt['xml_g1_sha256']
    assert digest(CHEBI) == receipt['chebi_g1_sha256']
    result_path = Path(receipt['output_path'])
    assert digest(result_path) == receipt['output_sha256']

    refs = defaultdict(set)
    with gzip.open(XML, 'rt') as f:
        for line in f:
            record = json.loads(line)
            refs[record['acc']].update(r['dbkey'] for r in record['chebi_reference_candidates'])
    chebi_native_ids = set()
    with gzip.open(CHEBI, 'rt') as f:
        for line in f:
            chebi_native_ids.add(json.loads(line)['source_id'])
    graph = defaultdict(lambda: defaultdict(list))
    source_sha = None
    with gzip.open(SOURCE, 'rt') as f:
        for line in f:
            obj = json.loads(line)
            source_sha = obj['source_sha256']
            for item in obj['direct_resources']:
                predicate = item['predicate']
                if predicate in (PRED + 'side', PRED + 'contains', PRED + 'compound', PRED + 'chebi'):
                    graph[predicate][obj['subject']].append((item['target_uri'], obj['ordinal'], item['position']))

    count = Counter()
    unique_pairs = set()
    with gzip.open(result_path, 'rt') as output:
        for reaction, side_edges in graph[PRED + 'side'].items():
            tail = reaction.removeprefix('http://rdf.rhea-db.org/')
            accession = 'RHEA:' + tail if tail.isdigit() else ''
            for side_target, side_ordinal, side_position in side_edges:
                side = {'subject': reaction, 'predicate': PRED + 'side', 'target_uri': side_target,
                        'rdf_element_ordinal': side_ordinal, 'child_position': side_position}
                count['side_edges'] += 1
                participant_edges = graph[PRED + 'contains'].get(side_target) or [(None, None, None)]
                for participant_target, participant_ordinal, participant_position in participant_edges:
                    participant = ({'subject': side_target, 'predicate': PRED + 'contains', 'target_uri': participant_target,
                                    'rdf_element_ordinal': participant_ordinal, 'child_position': participant_position}
                                   if participant_target else None)
                    compound_edges = graph[PRED + 'compound'].get(participant_target) if participant_target else None
                    for compound_target, compound_ordinal, compound_position in compound_edges or [(None, None, None)]:
                        compound = ({'subject': participant_target, 'predicate': PRED + 'compound', 'target_uri': compound_target,
                                     'rdf_element_ordinal': compound_ordinal, 'child_position': compound_position}
                                    if compound_target else None)
                        chebi_edges = graph[PRED + 'chebi'].get(compound_target) if compound_target else None
                        for chebi_target, chebi_ordinal, chebi_position in chebi_edges or [(None, None, None)]:
                            chebi = ({'subject': compound_target, 'predicate': PRED + 'chebi', 'target_uri': chebi_target,
                                      'rdf_element_ordinal': chebi_ordinal, 'child_position': chebi_position}
                                     if chebi_target else None)
                            chebi_id = 'CHEBI:' + chebi_target.rsplit('CHEBI_', 1)[1] if chebi_target and 'CHEBI_' in chebi_target else ''
                            status = 'candidate' if all((accession, participant, compound, chebi, chebi_id)) else 'review_incomplete_chain'
                            line = output.readline()
                            assert line, f'missing path at {count["paths"] + 1}'
                            row = json.loads(line)
                            expected = {'rdf_source_sha256': source_sha, 'reaction_uri': reaction,
                                        'reaction_accession': accession, 'side': side,
                                        'participant': participant, 'compound': compound, 'chebi': chebi,
                                        'chebi_id': chebi_id, 'chebi_present_in_sdf': chebi_id in chebi_native_ids if chebi_id else False,
                                        'chebi_mentioned_in_ebeye_xml': chebi_id in refs.get(accession, ()) if chebi_id else False,
                                        'status': status}
                            for key, val in expected.items():
                                assert row[key] == val, (count['paths'] + 1, key)
                            count['paths'] += 1
                            count[status] += 1
                            if chebi_id:
                                count['chebi_present_in_sdf'] += expected['chebi_present_in_sdf']
                                count['chebi_mentioned_in_ebeye_xml'] += expected['chebi_mentioned_in_ebeye_xml']
                                unique_pairs.add((accession, chebi_id))
                if args.limit and count['side_edges'] >= args.limit:
                    break
            if args.limit and count['side_edges'] >= args.limit:
                break
        assert not output.readline(), 'extra output path'
    assert dict(count) == receipt['counts'], (dict(count), receipt['counts'])
    assert len(unique_pairs) == receipt['distinct_candidate_reaction_chebi_pairs']
    result = {'status': 'PASS', 'limit': args.limit, 'counts': dict(count),
              'distinct_candidate_reaction_chebi_pairs': len(unique_pairs),
              'output_sha256': receipt['output_sha256']}
    (folder / 'independent-audit.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
