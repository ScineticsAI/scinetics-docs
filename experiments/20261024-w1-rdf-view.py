#!/usr/bin/env python3
"""Index every top-level RDF/XML assertion without pretending to infer nested semantics."""
import argparse
import gzip
import hashlib
import json
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

BASE = Path('/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S37_rhea/142')
OUT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/rhea-rdf-views-v1')
RDF = '{http://www.w3.org/1999/02/22-rdf-syntax-ns#}'
RULE = 'w1-rhea-rdf-top-level-v1'


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        while b := f.read(8 << 20):
            h.update(b)
    return h.hexdigest()


def records(path):
    with gzip.open(path, 'rb') as f:
        stack = []
        root = None
        for event, element in ET.iterparse(f, events=('start', 'end')):
            if event == 'start':
                stack.append(element)
                if root is None:
                    root = element
            else:
                if len(stack) == 2:
                    yield element
                    root.remove(element)
                    element.clear()
                stack.pop()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('name', choices=['rhea.rdf.gz', 'chebi.owl.gz'])
    ap.add_argument('--limit', type=int, default=0)
    a = ap.parse_args()
    path = BASE / a.name
    folder = OUT / a.name / ('pilot1000' if a.limit else 'full')
    folder.mkdir(parents=True, exist_ok=True)
    origin_sha = sha(path)
    counts = Counter()
    subjects = set()
    dest = folder / 'records.jsonl.gz'
    with gzip.open(dest, 'wt', encoding='utf-8') as f:
        for i, element in enumerate(records(path), 1):
            subject = element.get(RDF + 'about') or element.get(RDF + 'ID') or element.get(RDF + 'nodeID') or ''
            resources = [{'position': j, 'predicate': x.tag, 'target_uri': x.get(RDF + 'resource')}
                         for j, x in enumerate(element, 1) if x.get(RDF + 'resource') is not None]
            obj = {'rule_version': RULE, 'source_path': str(path), 'source_sha256': origin_sha,
                   'ordinal': i, 'element_type': element.tag, 'subject': subject,
                   'top_level_element_sha256': hashlib.sha256(ET.tostring(element, encoding='utf-8')).hexdigest(),
                   'direct_resources': resources, 'direct_child_count': len(element),
                   'complex_child_count': sum(len(x) > 0 for x in element)}
            f.write(json.dumps(obj, sort_keys=True, ensure_ascii=False) + '\n')
            counts['records'] += 1
            counts['direct_resources'] += len(resources)
            counts['complex_children'] += obj['complex_child_count']
            counts['missing_subject'] += not bool(subject)
            counts['duplicate_subject_records'] += subject in subjects if subject else False
            if subject:
                subjects.add(subject)
            if a.limit and i >= a.limit:
                break
    receipt = {'rule_version': RULE, 'name': a.name, 'source_path': str(path),
               'source_sha256': origin_sha, 'output_path': str(dest), 'output_sha256': sha(dest),
               'limit': a.limit, 'counts': dict(counts), 'distinct_subjects': len(subjects),
               'status': 'PRODUCED_NEEDS_INDEPENDENT_AUDIT'}
    (folder / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    main()
