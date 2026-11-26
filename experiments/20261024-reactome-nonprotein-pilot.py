#!/usr/bin/env python3
"""Bounded one-species BioPAX pilot; explicit event ID and nonprotein participants."""
import collections
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

ARCHIVE=Path('/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/biopax.zip')
OUT=Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/remaining-discovery-v1/reactome-pilot.json')
BP='{http://www.biopax.org/release/biopax-level3.owl#}'
RDF='{http://www.w3.org/1999/02/22-rdf-syntax-ns#}'
EVENTS={'BiochemicalReaction','Transport','ComplexAssembly','TemplateReaction','Degradation','Conversion','Control','Catalysis','Pathway'}
NONPROTEIN={'SmallMolecule','Dna','Rna','DnaRegion','RnaRegion'}

def lid(uri):return uri[1:] if uri and uri.startswith('#') else None
def refs(el,name):return [lid(c.attrib.get(RDF+'resource')) for c in el.findall(BP+name) if lid(c.attrib.get(RDF+'resource'))]

def main():
    xrefs={};types={};physical_xrefs={};events=[];nonprotein=[];counts=collections.Counter()
    with ZipFile(ARCHIVE) as z:
        member='Mus_musculus.owl'
        with z.open(member) as f:
            depth=0
            for event,el in ET.iterparse(f,events=('start','end')):
                if event=='start':depth+=1;continue
                if depth==2:
                    t=el.tag.removeprefix(BP)
                    local=el.attrib.get(RDF+'ID')
                    if local:
                        if t=='UnificationXref':
                            xrefs[local]={'db':el.findtext(BP+'db'),'id':el.findtext(BP+'id')}
                        elif t in NONPROTEIN or t in {'Protein','Complex','PhysicalEntity'}:
                            types[local]=t
                            physical_xrefs[local]=refs(el,'xref')
                            if t in NONPROTEIN and len(nonprotein)<100:
                                nonprotein.append({'local_id':local,'type':t,'xrefs':refs(el,'xref')})
                        if t in EVENTS:
                            types[local]=t
                            counts['all_events_in_one_member']+=1
                            if len(events)<100:
                                events.append({'local_id':local,'type':t,'xrefs':refs(el,'xref'),
                                               'left':refs(el,'left'),'right':refs(el,'right'),
                                               'template':refs(el,'template'),'participant':refs(el,'pathwayComponent')})
                    el.clear()
                depth-=1
    for e in events:
        e['reactome_xrefs']=[xrefs.get(i) for i in e['xrefs'] if xrefs.get(i,{}).get('db','').lower().startswith('reactome')]
        e['participant_types']={i:types.get(i,'unresolved') for i in e['left']+e['right']+e['template']+e['participant']}
        e['nonprotein_participants']=[i for i,t in e['participant_types'].items() if t in NONPROTEIN]
        e['stable_reactome_ids']=[x['id'] for x in e['reactome_xrefs'] if x['db']=='Reactome' and x['id'] and x['id'].startswith('R-')]
        e['nonprotein_with_stable_id']=[i for i in e['nonprotein_participants'] if any(xrefs.get(r,{}).get('db')=='Reactome' and str(xrefs.get(r,{}).get('id','')).startswith('R-') for r in physical_xrefs.get(i,[]))]
    for x in nonprotein:x['reactome_xrefs']=[xrefs.get(i) for i in x['xrefs'] if xrefs.get(i,{}).get('db','').lower().startswith('reactome')]
    counts.update(sampled_events=len(events),sampled_nonprotein_entities=len(nonprotein),
                  events_with_reactome_xref=sum(bool(e['reactome_xrefs']) for e in events),
                  events_with_nonprotein_participant=sum(bool(e['nonprotein_participants']) for e in events),
                  events_with_stable_id_and_nonprotein=sum(bool(e['stable_reactome_ids']) and bool(e['nonprotein_participants']) for e in events),
                  qualified_events_all_nonprotein_stable=sum(bool(e['stable_reactome_ids']) and bool(e['nonprotein_participants']) and len(e['nonprotein_participants'])==len(e['nonprotein_with_stable_id']) for e in events),
                  sampled_nonprotein_with_reactome_xref=sum(bool(x['reactome_xrefs']) for x in nonprotein),
                  unresolved_sample_participants=sum(sum(v=='unresolved' for v in e['participant_types'].values()) for e in events))
    result={'scope':'one BioPAX member full local-index scan, first 100 events and first 100 nonprotein entities retained',
            'archive':str(ARCHIVE),'member':member,'counts':dict(counts),'sampled_events':events,'event_examples':events[:8],
            'nonprotein_examples':nonprotein[:8]}
    OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result['counts']))

if __name__=='__main__':main()
