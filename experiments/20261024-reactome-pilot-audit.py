#!/usr/bin/env python3
"""Independent source-first replay of the bounded Reactome BioPAX pilot."""
import collections
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

BASE=Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/remaining-discovery-v1')
ARCHIVE=Path('/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S36_reactome/97/biopax.zip')
BP='{http://www.biopax.org/release/biopax-level3.owl#}'
RDF='{http://www.w3.org/1999/02/22-rdf-syntax-ns#}'
EVENT={'BiochemicalReaction','Transport','ComplexAssembly','TemplateReaction','Degradation','Conversion','Control','Catalysis','Pathway'}
NONPROTEIN={'SmallMolecule','Dna','Rna','DnaRegion','RnaRegion'}

def local(value):return value.lstrip('#') if value and value.startswith('#') else None

def main():
    pilot=json.loads((BASE/'reactome-pilot.json').read_text())
    xref={};entity={};event=[];all_events=0
    with ZipFile(ARCHIVE) as z:
        with z.open('Mus_musculus.owl') as f:
            depth=0
            for action,el in ET.iterparse(f,events=('start','end')):
                if action=='start':depth+=1;continue
                if depth==2:
                    t=el.tag.split('}')[-1]
                    key=el.get(RDF+'ID')
                    if key:
                        def links(tag):return tuple(local(c.get(RDF+'resource')) for c in el if c.tag==BP+tag and local(c.get(RDF+'resource')))
                        if t=='UnificationXref':xref[key]=(el.findtext(BP+'db'),el.findtext(BP+'id'))
                        elif t in NONPROTEIN|{'Protein','Complex','PhysicalEntity'}:entity[key]=(t,links('xref'))
                        elif t in EVENT:
                            all_events+=1
                            if len(event)<100:event.append((key,t,links('xref'),links('left')+links('right')+links('template')+links('pathwayComponent')))
                    el.clear()
                depth-=1
    rebuilt=[]
    for key,t,refs,participants in event:
        stable=tuple(v for ref in refs if (pair:=xref.get(ref)) and pair[0]=='Reactome' and (v:=pair[1]) and v.startswith('R-'))
        np=tuple(dict.fromkeys(p for p in participants if entity.get(p,(None,))[0] in NONPROTEIN))
        np_stable=tuple(p for p in np if any((pair:=xref.get(ref)) and pair[0]=='Reactome' and pair[1] and pair[1].startswith('R-') for ref in entity[p][1]))
        rebuilt.append((key,t,stable,np,np_stable))
    original=[(x['local_id'],x['type'],tuple(x['stable_reactome_ids']),tuple(x['nonprotein_participants']),tuple(x['nonprotein_with_stable_id'])) for x in pilot['sampled_events']]
    counts={'all_events_in_one_member':all_events,'sampled_events':len(rebuilt),
            'events_with_stable_id_and_nonprotein':sum(bool(x[2]) and bool(x[3]) for x in rebuilt),
            'qualified_events_all_nonprotein_stable':sum(bool(x[2]) and bool(x[3]) and len(x[3])==len(x[4]) for x in rebuilt)}
    missing=collections.Counter(original)-collections.Counter(rebuilt)
    extra=collections.Counter(rebuilt)-collections.Counter(original)
    checks={'sample_exact_multiset':not missing and not extra,
            'source_event_total':all_events==pilot['counts']['all_events_in_one_member'],
            'qualified_count':counts['qualified_events_all_nonprotein_stable']==pilot['counts']['qualified_events_all_nonprotein_stable']}
    result={'status':'PASS' if all(checks.values()) else 'FAIL','checks':checks,'counts':counts,
            'missing':sum(missing.values()),'extra':sum(extra.values()),'archive':str(ARCHIVE),'member':'Mus_musculus.owl'}
    (BASE/'reactome-pilot-independent-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))

if __name__=='__main__':main()
