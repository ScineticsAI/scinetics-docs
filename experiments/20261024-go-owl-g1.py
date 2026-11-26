#!/usr/bin/env python3
"""Stream GO OWL GO-term classes and explicit subclass edges; pilot/full modes."""
import argparse
import collections
import json
import xml.etree.ElementTree as ET
from pathlib import Path

SOURCE=Path('/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S07_go/go-2026-08-05/go.owl')
OUT=Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/remaining-discovery-v1/go-owl-g1')
RDF='{http://www.w3.org/1999/02/22-rdf-syntax-ns#}'
OWL='{http://www.w3.org/2002/07/owl#}'
RDFS='{http://www.w3.org/2000/01/rdf-schema#}'
OBOIN='{http://www.geneontology.org/formats/oboInOwl#}'
GO_URI='http://purl.obolibrary.org/obo/GO_'

def go_id(uri):
    return 'GO:'+uri[len(GO_URI):] if uri and uri.startswith(GO_URI) else None

def parse(limit=None):
    OUT.mkdir(exist_ok=True)
    suffix='pilot' if limit else 'full'
    path=OUT/(suffix+'-classes.jsonl')
    edgepath=OUT/(suffix+'-edges.jsonl')
    counts=collections.Counter();relations=collections.Counter();ids=set()
    with path.open('w') as dst, edgepath.open('w') as edst:
        depth=0
        for event,el in ET.iterparse(SOURCE,events=('start','end')):
            if event=='start':depth+=1;continue
            if depth==2 and el.tag==OWL+'Class':
                uri=el.attrib.get(RDF+'about')
                native=go_id(uri)
                claimed=el.findtext(OBOIN+'id')
                if native or (claimed and claimed.startswith('GO:')):
                    key=claimed if claimed and claimed.startswith('GO:') else native
                    status='accepted' if native==key else 'review'
                    if key in ids:status='review';counts['duplicate_go_id']+=1
                    ids.add(key)
                    row={'source_path':str(SOURCE),'class_uri':uri,'native_id':key,
                         'label':el.findtext(RDFS+'label'),'namespace':el.findtext(OBOIN+'hasOBONamespace'),
                         'deprecated':el.findtext(OWL+'deprecated'),'status':status}
                    dst.write(json.dumps(row,ensure_ascii=False)+'\n');counts['go_classes']+=1;counts[status]+=1
                    for sub in el.findall(RDFS+'subClassOf'):
                        direct=go_id(sub.attrib.get(RDF+'resource'))
                        if direct:
                            edge={'source_path':str(SOURCE),'class_uri':uri,'term_id':key,
                                  'relation':'is_a','target_id':direct,'evidence':'direct_subClassOf','status':status}
                            edst.write(json.dumps(edge)+'\n');relations['is_a']+=1
                        elif len(sub):
                            rest=sub.find(OWL+'Restriction')
                            if rest is not None:
                                prop=rest.find(OWL+'onProperty');obj=rest.find(OWL+'someValuesFrom')
                                propuri=prop.attrib.get(RDF+'resource') if prop is not None else None
                                target=go_id(obj.attrib.get(RDF+'resource')) if obj is not None else None
                                if propuri and target:
                                    edge={'source_path':str(SOURCE),'class_uri':uri,'term_id':key,
                                          'relation_uri':propuri,'target_id':target,
                                          'evidence':'explicit_restriction','status':status}
                                    edst.write(json.dumps(edge)+'\n');relations['restriction']+=1
                                else:counts['complex_or_unmapped_subclass']+=1
                            else:counts['complex_or_unmapped_subclass']+=1
                        else:counts['unmapped_subclass']+=1
                    if limit and counts['go_classes']>=limit:break
            if depth==2:el.clear()
            depth-=1
    result={'mode':suffix,'source':str(SOURCE),'classes':str(path),'edges':str(edgepath),
            'counts':dict(counts),'relations':dict(relations),'unique_go_ids':len(ids)}
    (OUT/(suffix+'-summary.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--limit',type=int);parse(a.parse_args().limit)
