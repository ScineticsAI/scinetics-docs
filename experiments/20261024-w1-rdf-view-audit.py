#!/usr/bin/env python3
"""Independent source reread of RDF view records and direct resource references."""
import argparse
import gzip
import hashlib
import json
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

BASE = Path('/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S37_rhea/142')
OUT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/rhea-rdf-views-v1')
RDF_NS = 'http://www.w3.org/1999/02/22-rdf-syntax-ns#'


def digest(path):
    value = hashlib.sha256()
    with open(path, 'rb') as f:
        for data in iter(lambda: f.read(4 << 20), b''):
            value.update(data)
    return value.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('name', choices=['rhea.rdf.gz', 'chebi.owl.gz'])
    ap.add_argument('--limit', type=int, default=0)
    a = ap.parse_args()
    source = BASE / a.name
    folder = OUT / a.name / ('pilot1000' if a.limit else 'full')
    receipt = json.loads((folder / 'receipt.json').read_text())
    result_path = Path(receipt['output_path'])
    assert digest(source) == receipt['source_sha256']
    assert digest(result_path) == receipt['output_sha256']
    count = Counter()
    subjects = set()
    with gzip.open(source, 'rb') as input_xml, gzip.open(result_path, 'rt') as output_rows:
        ancestors = []
        root = None
        for ev, node in ET.iterparse(input_xml, events=('start', 'end')):
            if ev == 'start':
                ancestors.append(node)
                if root is None:
                    root = node
                continue
            if len(ancestors) != 2:
                ancestors.pop()
                continue
            raw = output_rows.readline()
            assert raw, f'missing output record {count["records"] + 1}'
            row = json.loads(raw)
            assert row['ordinal'] == count['records'] + 1
            assert row['source_path'] == str(source)
            assert row['source_sha256'] == receipt['source_sha256']
            assert row['element_type'] == node.tag
            assert row['top_level_element_sha256'] == hashlib.sha256(ET.tostring(node, 'utf-8')).hexdigest()
            subject = next((node.attrib['{' + RDF_NS + '}' + key]
                            for key in ('about', 'ID', 'nodeID')
                            if '{' + RDF_NS + '}' + key in node.attrib), '')
            assert row['subject'] == subject
            relations = []
            complex_children = 0
            for pos, predicate_node in enumerate(list(node), 1):
                complex_children += bool(list(predicate_node))
                target = predicate_node.attrib.get('{' + RDF_NS + '}resource')
                if target is not None:
                    relations.append({'position': pos, 'predicate': predicate_node.tag, 'target_uri': target})
            assert row['direct_resources'] == relations
            assert row['direct_child_count'] == len(node)
            assert row['complex_child_count'] == complex_children
            count['records'] += 1
            count['direct_resources'] += len(relations)
            count['complex_children'] += complex_children
            count['missing_subject'] += not bool(subject)
            count['duplicate_subject_records'] += subject in subjects if subject else False
            if subject:
                subjects.add(subject)
            root.remove(node)
            node.clear()
            ancestors.pop()
            if a.limit and count['records'] >= a.limit:
                break
        assert not output_rows.readline(), 'extra output records'
    assert dict(count) == receipt['counts'], (dict(count), receipt['counts'])
    assert len(subjects) == receipt['distinct_subjects']
    result = {'status': 'PASS', 'name': a.name, 'limit': a.limit,
              'counts': dict(count), 'distinct_subjects': len(subjects),
              'source_sha256': receipt['source_sha256'], 'output_sha256': receipt['output_sha256']}
    (folder / 'independent-audit.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
