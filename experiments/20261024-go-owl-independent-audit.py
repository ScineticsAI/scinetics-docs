#!/usr/bin/env python3
"""Independent SAX source-first GO OWL audit and OBO cross-view comparison."""
import collections
import json
import xml.sax
from pathlib import Path

BASE=Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/remaining-discovery-v1')
SOURCE=Path('/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S07_go/go-2026-08-05/go.owl')
GO_URI='http://purl.obolibrary.org/obo/GO_'
RELATION={
 'http://purl.obolibrary.org/obo/BFO_0000050':'part_of',
 'http://purl.obolibrary.org/obo/RO_0002211':'regulates',
 'http://purl.obolibrary.org/obo/RO_0002213':'positively_regulates',
 'http://purl.obolibrary.org/obo/RO_0002212':'negatively_regulates',
 'http://purl.obolibrary.org/obo/BFO_0000051':'has_part',
 'http://purl.obolibrary.org/obo/BFO_0000066':'occurs_in',
 'http://purl.obolibrary.org/obo/RO_0002092':'happens_during',
 'http://purl.obolibrary.org/obo/RO_0002093':'ends_during',
}
def gid(uri):return 'GO:'+uri[len(GO_URI):] if uri and uri.startswith(GO_URI) else None

class Handler(xml.sax.handler.ContentHandler):
 def __init__(self):
  self.depth=0;self.cls=None;self.classes=collections.Counter();self.edges=collections.Counter();self.pending=None;self.sub=None
 def startElement(self,name,attrs):
  self.depth+=1
  if self.depth==2 and name=='owl:Class':
   self.cls=gid(attrs.get('rdf:about'));self.pending=None;return
  if self.cls is None:return
  if self.depth==3 and name=='rdfs:subClassOf':
   direct=gid(attrs.get('rdf:resource'));self.sub={'direct':direct,'property':None,'target':None}
  elif self.sub is not None and name=='owl:onProperty':self.sub['property']=attrs.get('rdf:resource')
  elif self.sub is not None and name=='owl:someValuesFrom':self.sub['target']=gid(attrs.get('rdf:resource'))
 def endElement(self,name):
  if self.cls is not None and name=='rdfs:subClassOf' and self.sub is not None:
   if self.sub['direct']:self.edges[(self.cls,'is_a',self.sub['direct'])]+=1
   elif self.sub['property'] and self.sub['target']:
    self.edges[(self.cls,self.sub['property'],self.sub['target'])]+=1
   self.sub=None
  if self.depth==2 and name=='owl:Class' and self.cls:
   self.classes[self.cls]+=1;self.cls=None
  self.depth-=1

def main():
 parser=xml.sax.make_parser();parser.setFeature(xml.sax.handler.feature_namespaces,False);handler=Handler();parser.setContentHandler(handler)
 with SOURCE.open('rb') as f:parser.parse(f)
 projected_classes=collections.Counter(json.loads(l)['native_id'] for l in (BASE/'go-owl-g1/full-classes.jsonl').open())
 projected_edges=collections.Counter()
 for l in (BASE/'go-owl-g1/full-edges.jsonl').open():
  x=json.loads(l);rel=x.get('relation_uri',x.get('relation'));projected_edges[(x['term_id'],rel,x['target_id'])]+=1
 obo_terms=set();alt=set()
 for l in (BASE/'go-obo-g1/go.obo.jsonl').open():
  x=json.loads(l)
  if x['block_type']=='Term':obo_terms.add(x['native_id']);alt.update(x['fields'].get('alt_id',[]))
 obo_edges=collections.Counter()
 for l in (BASE/'go-explicit-edges-v1/go.obo.edges.jsonl').open():
  x=json.loads(l);obo_edges[(x['term_id'],x['relation'],x['target_id'])]+=1
 owl_mapped=collections.Counter()
 unknown=collections.Counter()
 for (term,rel,target),n in handler.edges.items():
  if rel=='is_a':mapped=rel
  else:mapped=RELATION.get(rel)
  if mapped:owl_mapped[(term,mapped,target)]+=n
  else:unknown[rel]+=n
 checks={
  'owl_raw_vs_projected_classes':handler.classes==projected_classes,
  'owl_raw_vs_projected_edges':handler.edges==projected_edges,
  'owl_classes_equal_obo_terms_plus_alt_ids':set(handler.classes)==obo_terms|alt,
  'owl_mapped_edges_equal_obo_main':owl_mapped==obo_edges,
  'no_unknown_relation':not unknown,
 }
 result={'checks':checks,'status':'PASS' if all(checks.values()) else 'FAIL',
         'owl_classes':sum(handler.classes.values()),'obo_terms':len(obo_terms),'obo_alt_ids':len(alt),
         'owl_edges':sum(handler.edges.values()),'obo_edges':sum(obo_edges.values()),
         'owl_projected_missing':sum((handler.edges-projected_edges).values()),
         'owl_projected_extra':sum((projected_edges-handler.edges).values()),
         'obo_missing':sum((obo_edges-owl_mapped).values()),'obo_extra':sum((owl_mapped-obo_edges).values()),
         'unknown_relations':dict(unknown)}
 out=BASE/'go-owl-g1/independent-audit.json';out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

if __name__=='__main__':main()
