#!/usr/bin/env python3
"""Project strict Rhea RDF reaction/side/participant/compound/ChEBI paths."""
import argparse
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1')
RDF_G1 = ROOT / 'rhea-rdf-views-v1/rhea.rdf.gz/full/records.jsonl.gz'
RDF_AUDIT = ROOT / 'rhea-rdf-views-v1/rhea.rdf.gz/full/independent-audit.json'
XML_G1 = ROOT / 'rhea-xml-v1/full/entries.jsonl.gz'
XML_AUDIT = ROOT / 'rhea-xml-v1/full/independent-audit.json'
CHEBI_G1 = ROOT / 'chebi-full-v1/chebi.sdf.gz.jsonl.gz'
OUT = ROOT / 'rhea-participants-v1'
RULE = 'w1-rhea-rdf-explicit-participants-v1'
NS = '{http://rdf.rhea-db.org/}'
PREDICATES = {'side', 'contains', 'compound', 'chebi'}


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(8 << 20), b''):
            h.update(b)
    return h.hexdigest()


def edge_maps():
    maps = {key: defaultdict(list) for key in PREDICATES}
    with gzip.open(RDF_G1, 'rt') as f:
        for line in f:
            row = json.loads(line)
            for e in row['direct_resources']:
                predicate = e['predicate']
                if not predicate.startswith(NS):
                    continue
                kind = predicate[len(NS):]
                if kind in maps:
                    maps[kind][row['subject']].append({'subject': row['subject'],
                        'predicate': predicate, 'target_uri': e['target_uri'],
                        'rdf_element_ordinal': row['ordinal'], 'child_position': e['position']})
    return maps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=0, help='First N explicit side edges for pilot')
    args = ap.parse_args()
    assert json.loads(RDF_AUDIT.read_text())['status'] == 'PASS'
    assert json.loads(XML_AUDIT.read_text())['status'] == 'PASS'
    chebi_ids = set()
    with gzip.open(CHEBI_G1, 'rt') as f:
        for line in f:
            chebi_ids.add(json.loads(line)['source_id'])
    xml_refs = defaultdict(set)
    with gzip.open(XML_G1, 'rt') as f:
        for line in f:
            row = json.loads(line)
            xml_refs[row['acc']].update(e['dbkey'] for e in row['chebi_reference_candidates'])
    maps = edge_maps()
    folder = OUT / ('pilot1000' if args.limit else 'full')
    folder.mkdir(parents=True, exist_ok=True)
    source_sha = json.loads(RDF_AUDIT.read_text())['source_sha256']
    counts = Counter()
    produced_pairs = set()
    path = folder / 'paths.jsonl.gz'
    with gzip.open(path, 'wt', encoding='utf-8') as out:
        for reaction_uri, sides in maps['side'].items():
            rid = reaction_uri.removeprefix('http://rdf.rhea-db.org/')
            accession = f'RHEA:{rid}' if rid.isdigit() else ''
            for s in sides:
                counts['side_edges'] += 1
                participant_edges = maps['contains'].get(s['target_uri']) or [None]
                for participant in participant_edges:
                    compound_edges = maps['compound'].get(participant['target_uri']) if participant else None
                    for compound in compound_edges or [None]:
                        chebi_edges = maps['chebi'].get(compound['target_uri']) if compound else None
                        for chebi in chebi_edges or [None]:
                            chebi_uri = chebi['target_uri'] if chebi else ''
                            chebi_id = 'CHEBI:' + chebi_uri.rsplit('CHEBI_', 1)[1] if 'CHEBI_' in chebi_uri else ''
                            status = 'candidate' if s and participant and compound and chebi and accession and chebi_id else 'review_incomplete_chain'
                            obj = {'rule_version': RULE, 'rdf_source_sha256': source_sha,
                                   'reaction_uri': reaction_uri, 'reaction_accession': accession,
                                   'side': s, 'participant': participant, 'compound': compound, 'chebi': chebi,
                                   'chebi_id': chebi_id, 'chebi_present_in_sdf': chebi_id in chebi_ids if chebi_id else False,
                                   'chebi_mentioned_in_ebeye_xml': chebi_id in xml_refs.get(accession, ()) if chebi_id else False,
                                   'status': status}
                            out.write(json.dumps(obj, ensure_ascii=False, sort_keys=True) + '\n')
                            counts['paths'] += 1
                            counts[status] += 1
                            if chebi_id:
                                counts['chebi_present_in_sdf'] += obj['chebi_present_in_sdf']
                                counts['chebi_mentioned_in_ebeye_xml'] += obj['chebi_mentioned_in_ebeye_xml']
                                produced_pairs.add((accession, chebi_id))
                if args.limit and counts['side_edges'] >= args.limit:
                    break
            if args.limit and counts['side_edges'] >= args.limit:
                break
    receipt = {'status': 'PRODUCED_NEEDS_INDEPENDENT_AUDIT', 'rule_version': RULE,
               'limit': args.limit, 'rdf_g1_sha256': sha(RDF_G1), 'xml_g1_sha256': sha(XML_G1),
               'chebi_g1_sha256': sha(CHEBI_G1), 'output_path': str(path), 'output_sha256': sha(path),
               'counts': dict(counts), 'distinct_candidate_reaction_chebi_pairs': len(produced_pairs)}
    (folder / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    main()
