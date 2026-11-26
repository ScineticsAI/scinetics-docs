#!/usr/bin/env python3
"""Independently re-read Rhea XML and verify every native-reference row."""
import argparse
import gzip
import hashlib
import json
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

SRC = Path('/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S37_rhea/142/rhea-ebeye.xml.gz')
ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/rhea-xml-v1')


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        while block := f.read(4 << 20):
            h.update(block)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=0)
    args = ap.parse_args()
    folder = ROOT / ('pilot100' if args.limit else 'full')
    receipt = json.loads((folder / 'receipt.json').read_text())
    assert sha(SRC) == receipt['source_sha256']
    output = Path(receipt['output_path'])
    assert sha(output) == receipt['output_sha256']
    chebi = Path(receipt['chebi_g1_path'])
    assert sha(chebi) == receipt['chebi_g1_sha256']
    ids = set()
    with gzip.open(chebi, 'rt') as f:
        for line in f:
            ids.add(json.loads(line)['source_id'])
    c = Counter()
    declared = None
    with gzip.open(SRC, 'rb') as source, gzip.open(output, 'rt') as produced:
        for event, elem in ET.iterparse(source, events=('end',)):
            if elem.tag == 'entry_count':
                declared = int(elem.text)
            if elem.tag != 'entry':
                continue
            line = produced.readline()
            assert line, f'missing output at entry {c["entries"]+1}'
            got = json.loads(line)
            ordinal = c['entries'] + 1
            assert got['ordinal'] == ordinal
            assert got['source_path'] == str(SRC)
            assert got['source_sha256'] == receipt['source_sha256']
            assert got['acc'] == elem.attrib.get('acc', '')
            assert got['id'] == elem.attrib.get('id', '')
            expected_refs = []
            expected_chebi = []
            for pos, ref in enumerate(elem.iter('ref'), 1):
                item = {'position': pos, 'dbname': ref.attrib.get('dbname', ''),
                        'dbkey': ref.attrib.get('dbkey', '')}
                expected_refs.append(item)
                if item['dbname'] == 'ChEBI' and item['dbkey'].startswith('CHEBI:'):
                    expected_chebi.append({**item, 'target_present_in_chebi_sdf': item['dbkey'] in ids})
            equations = [x.text or '' for x in elem.iter('field') if x.attrib.get('name') == 'chebiIdEquation']
            assert got['references'] == expected_refs, f'refs at {ordinal}'
            assert got['chebi_reference_candidates'] == expected_chebi, f'CheBI refs at {ordinal}'
            assert got['chebi_id_equations'] == equations, f'equations at {ordinal}'
            c['entries'] += 1
            c['references'] += len(expected_refs)
            c['chebi_references'] += len(expected_chebi)
            c['chebi_references_matching_sdf'] += sum(r['target_present_in_chebi_sdf'] for r in expected_chebi)
            c['missing_acc'] += not bool(got['acc'])
            elem.clear()
            if args.limit and c['entries'] == args.limit:
                break
        assert not produced.readline(), 'output contains extra entries'
    assert dict(c) == receipt['counts'], (dict(c), receipt['counts'])
    if not args.limit:
        assert c['entries'] == declared, (c['entries'], declared)
    result = {'status': 'PASS', 'limit': args.limit, 'declared_entries': declared,
              'counts': dict(c), 'source_sha256': receipt['source_sha256'],
              'output_sha256': receipt['output_sha256']}
    (folder / 'independent-audit.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
