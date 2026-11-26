#!/usr/bin/env python3
"""Project Rhea 142 EB-eye native entries and explicit ChEBI references."""
import argparse
import gzip
import hashlib
import json
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

SRC = Path('/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S37_rhea/142/rhea-ebeye.xml.gz')
CHEBI = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/chebi-full-v1/chebi.sdf.gz.jsonl.gz')
ROOT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/rhea-xml-v1')
RULE = 'w1-rhea-ebeye-explicit-refs-v1'


def digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for part in iter(lambda: f.read(8 << 20), b''):
            h.update(part)
    return h.hexdigest()


def entries():
    with gzip.open(SRC, 'rb') as f:
        for _, elem in ET.iterparse(f, events=('end',)):
            if elem.tag == 'entry':
                yield elem
                elem.clear()


def project(elem, ordinal, source_sha, chebi_ids):
    refs = [{'position': i + 1, 'dbname': r.get('dbname', ''), 'dbkey': r.get('dbkey', '')}
            for i, r in enumerate(elem.findall('./cross_references/ref'))]
    equations = [x.text or '' for x in elem.findall('./additional_fields/field')
                 if x.get('name') == 'chebiIdEquation']
    chebi_refs = [dict(ref, target_present_in_chebi_sdf=ref['dbkey'] in chebi_ids)
                  for ref in refs if ref['dbname'] == 'ChEBI' and ref['dbkey'].startswith('CHEBI:')]
    return {'rule_version': RULE, 'source_path': str(SRC), 'source_sha256': source_sha,
            'ordinal': ordinal, 'acc': elem.get('acc', ''), 'id': elem.get('id', ''),
            'references': refs, 'chebi_id_equations': equations,
            'chebi_reference_candidates': chebi_refs}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--limit', type=int, default=0)
    a = p.parse_args()
    outdir = ROOT / ('pilot100' if a.limit else 'full')
    outdir.mkdir(parents=True, exist_ok=True)
    chebi_ids = set()
    with gzip.open(CHEBI, 'rt') as f:
        for line in f:
            chebi_ids.add(json.loads(line)['source_id'])
    source_sha = digest(SRC)
    counts = Counter()
    outfile = outdir / 'entries.jsonl.gz'
    with gzip.open(outfile, 'wt', encoding='utf-8') as out:
        for n, elem in enumerate(entries(), 1):
            obj = project(elem, n, source_sha, chebi_ids)
            out.write(json.dumps(obj, ensure_ascii=False, sort_keys=True) + '\n')
            counts['entries'] += 1
            counts['references'] += len(obj['references'])
            counts['chebi_references'] += len(obj['chebi_reference_candidates'])
            counts['chebi_references_matching_sdf'] += sum(r['target_present_in_chebi_sdf'] for r in obj['chebi_reference_candidates'])
            counts['missing_acc'] += not bool(obj['acc'])
            if a.limit and n == a.limit:
                break
    receipt = {'rule_version': RULE, 'source_path': str(SRC), 'source_sha256': source_sha,
               'chebi_g1_path': str(CHEBI), 'chebi_g1_sha256': digest(CHEBI),
               'output_path': str(outfile), 'output_sha256': digest(outfile),
               'limit': a.limit, 'counts': dict(counts), 'status': 'PRODUCED_NEEDS_INDEPENDENT_AUDIT'}
    (outdir / 'receipt.json').write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps(receipt, ensure_ascii=False))


if __name__ == '__main__':
    main()
