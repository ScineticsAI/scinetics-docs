#!/usr/bin/env python3
"""Bounded native parser probe for W1 ontology and pathway archives."""
import json
import tarfile
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

ROOT = Path('/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1')
OUT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/remaining-discovery-v1/g1-pilot.json')

def obo_terms(path, limit=20):
    terms = []
    current = None
    for line in path.open(errors='replace'):
        line = line.rstrip('\n')
        if line == '[Term]':
            if current is not None:
                terms.append(current)
                if len(terms) >= limit:
                    break
            current = {'id': None, 'name': None, 'namespace': None, 'is_a': []}
        elif current is not None and ': ' in line:
            k, v = line.split(': ', 1)
            if k == 'is_a': current['is_a'].append(v.split(' ! ', 1)[0])
            elif k in ('id', 'name', 'namespace'): current[k] = v
    if current is not None and len(terms) < limit: terms.append(current)
    return {'path': str(path), 'sampled_terms': len(terms),
            'complete_core_fields': sum(bool(t['id'] and t['name'] and t['namespace']) for t in terms),
            'ids': [t['id'] for t in terms], 'isa_edges': sum(len(t['is_a']) for t in terms)}

def main():
    d = {'boundary': 'bounded pilot only, not full G1', 'go': [], 'reactome': {}}
    go = ROOT / 'S07_go/go-2026-08-05'
    for n in ('go-basic.obo', 'go.obo'):
        d['go'].append(obo_terms(go / n))
    p = ROOT / 'S36_reactome/97/biopax.zip'
    with ZipFile(p) as z:
        n = next(i.filename for i in z.infolist() if i.filename.endswith('.owl'))
        ids = []
        with z.open(n) as f:
            for _, el in ET.iterparse(f, events=('start',)):
                id_ = el.attrib.get('{http://www.w3.org/1999/02/22-rdf-syntax-ns#}ID') or el.attrib.get('{http://www.w3.org/1999/02/22-rdf-syntax-ns#}about')
                if id_ and el.tag.startswith('{http://www.biopax.org/release/biopax-level3.owl#}'):
                    ids.append({'type': el.tag.rsplit('}', 1)[-1], 'id': id_})
                    if len(ids) >= 20: break
        d['reactome']['biopax'] = {'archive': str(p), 'member': n, 'sampled_objects': ids}
    p = ROOT / 'S36_reactome/97/all_species.3.1.sbml.tgz'
    sample = []
    with tarfile.open(p, 'r:gz') as t:
        for m in t:
            if m.isfile() and m.name.endswith('.sbml'):
                with t.extractfile(m) as f:
                    for _, el in ET.iterparse(f, events=('start',)):
                        if el.tag.rsplit('}', 1)[-1] == 'model':
                            sample.append({'member': m.name, 'model_id': el.attrib.get('id'), 'model_name': el.attrib.get('name')})
                            break
                if len(sample) >= 10: break
    d['reactome']['sbml'] = {'archive': str(p), 'sampled_models': sample}
    OUT.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'go_terms': [x['sampled_terms'] for x in d['go']], 'biopax_objects': len(ids), 'sbml_models': len(sample)}))

if __name__ == '__main__': main()
