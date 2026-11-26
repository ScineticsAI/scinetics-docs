#!/usr/bin/env python3
"""GO explicit OBO edges, preserving native row locators; independent source audit."""
import collections
import json
from pathlib import Path

BASE = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/remaining-discovery-v1')
G1 = BASE / 'go-obo-g1'
OUT = BASE / 'go-explicit-edges-v1'
NAMES = ['go.obo', 'go-basic.obo']

def candidate(x, kind, i, literal, ids):
    bits = literal.split()
    if kind == 'is_a':
        relation, target = 'is_a', bits[0] if bits else ''
    else:
        relation, target = (bits[0], bits[1]) if len(bits) >= 2 else ('','')
    source = x['native_id']
    status = 'accepted' if source and source.startswith('GO:') and target.startswith('GO:') and relation else 'review'
    if status == 'accepted' and target not in ids:status='dangling'
    return {'source_path':x['source_path'],'term_start_line':x['start_line'],
            'term_id':source,'field':kind,'field_index':i,'relation':relation,
            'target_id':target,'literal':literal,'status':status}

def project(name):
    path=G1/(name+'.jsonl');rows=[json.loads(l) for l in path.open()]
    ids={x['native_id'] for x in rows if x['block_type']=='Term' and x['native_id']}
    out=OUT/(name+'.edges.jsonl');counts=collections.Counter();types=collections.Counter()
    with out.open('w') as f:
        for x in rows:
            if x['block_type']!='Term':continue
            for kind in ('is_a','relationship'):
                for i,val in enumerate(x['fields'].get(kind,[])):
                    edge=candidate(x,kind,i,val,ids)
                    counts[edge['status']]+=1;types[edge['relation']]+=1
                    f.write(json.dumps(edge,ensure_ascii=False)+'\n')
    return {'source':str(path),'edges':str(out),'term_ids':len(ids),'counts':dict(counts),'relation_types':dict(types)}

def audit(item):
    # Independent direct OBO scan; no use of G1 projected fields.
    name=Path(item['source']).name.removesuffix('.jsonl')
    source=Path('/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S07_go/go-2026-08-05')/name
    expected=collections.Counter();ids=set();current='';start=0;term='';counts=collections.Counter()
    with source.open() as f:
        for n,line in enumerate(f,1):
            s=line.rstrip('\r\n')
            if s.startswith('[') and s.endswith(']'):
                current=s[1:-1];start=n;term='';counts.clear()
            elif current=='Term':
                if s.startswith('id: '):term=s[4:];ids.add(term)
                elif s.startswith('is_a: ') or s.startswith('relationship: '):
                    kind,val=s.split(': ',1);i=counts[kind];counts[kind]+=1
                    bits=val.split();rel='is_a' if kind=='is_a' else (bits[0] if bits else '')
                    target=bits[0] if kind=='is_a' and bits else (bits[1] if len(bits)>1 else '')
                    expected[(start,term,kind,i,rel,target,val)]+=1
    actual=collections.Counter()
    with Path(item['edges']).open() as f:
        for l in f:
            x=json.loads(l);actual[(x['term_start_line'],x['term_id'],x['field'],x['field_index'],x['relation'],x['target_id'],x['literal'])]+=1
    missing=expected-actual;extra=actual-expected
    return {'source':str(source),'source_edges':sum(expected.values()),'output_edges':sum(actual.values()),
            'missing':sum(missing.values()),'extra':sum(extra.values()),
            'status':'PASS' if not missing and not extra else 'FAIL'}

def main():
    OUT.mkdir(exist_ok=True)
    items=[project(n) for n in NAMES]
    audits=[audit(x) for x in items]
    result={'items':items,'audits':audits,'status':'PASS' if all(x['status']=='PASS' for x in audits) else 'FAIL'}
    (OUT/'summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':result['status'],'audits':audits,'counts':[x['counts'] for x in items]}))

if __name__=='__main__':main()
