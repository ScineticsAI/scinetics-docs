#!/usr/bin/env python3
"""Full native GO OBO block projection with independent source-first audit."""
import collections
import hashlib
import json
from pathlib import Path

ROOT = Path('/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S07_go/go-2026-08-05')
OUT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/remaining-discovery-v1/go-obo-g1')

def blocks(path):
    kind = 'Header'
    fields = []
    start = 1
    last = 0
    with path.open('r', encoding='utf8', errors='replace') as f:
        for n, line in enumerate(f, 1):
            last = n
            text = line.rstrip('\r\n')
            if text.startswith('[') and text.endswith(']'):
                if fields: yield kind, start, n-1, fields
                kind, fields, start = text[1:-1], [], n
            elif text:
                fields.append(text)
        if fields: yield kind, start, last, fields

def project(kind, start, end, lines, path):
    f = collections.defaultdict(list)
    malformed = []
    for line in lines:
        if line.startswith('!'): continue
        if ': ' not in line: malformed.append(line); continue
        k, v = line.split(': ', 1)
        f[k].append(v)
    return {'source_path': str(path), 'start_line': start, 'end_line': end,
            'block_type': kind, 'native_id': f.get('id', [None])[0],
            'fields': dict(f), 'malformed_lines': malformed,
            'status': 'accepted' if kind == 'Header' or (len(f.get('id', [])) == 1 and not malformed) else 'review'}

def run_one(path):
    output = OUT / (path.name + '.jsonl')
    seen = collections.Counter()
    types = collections.Counter()
    status = collections.Counter()
    with output.open('w') as dst:
        for kind, a, b, lines in blocks(path):
            row = project(kind, a, b, lines, path)
            if kind != 'Header' and row['native_id']:
                seen[(kind, row['native_id'])] += 1
                if seen[(kind, row['native_id'])] > 1:row['status']='review';row['duplicate_native_id']=True
            types[kind] += 1;status[row['status']] += 1
            dst.write(json.dumps(row, ensure_ascii=False) + '\n')
    return {'source_path':str(path),'output_path':str(output),'block_types':dict(types),
            'status':dict(status),'duplicate_native_ids':sum(v-1 for v in seen.values() if v>1)}

def audit_one(item):
    # Separate source-first counter and key collection, independent from G1 block projector.
    path = Path(item['source_path'])
    expected_types = collections.Counter()
    source_ids = collections.Counter()
    current_kind = 'Header'
    current_id = None
    header_nonempty = False
    with path.open('r', encoding='utf8', errors='replace') as f:
        for line in f:
            s=line.strip()
            if s.startswith('[') and s.endswith(']'):
                if current_kind == 'Header':
                    if header_nonempty: expected_types['Header'] += 1
                else:
                    expected_types[current_kind] += 1
                    if current_id:source_ids[(current_kind,current_id)] += 1
                current_kind=s[1:-1];current_id=None
            elif current_kind=='Header' and s:header_nonempty=True
            elif s.startswith('id: ') and current_id is None:current_id=s[4:]
        if current_kind!='Header':
            expected_types[current_kind]+=1
            if current_id:source_ids[(current_kind,current_id)]+=1
    got_types=collections.Counter();got_ids=collections.Counter();got_status=collections.Counter()
    with Path(item['output_path']).open() as f:
        for l in f:
            x=json.loads(l);got_types[x['block_type']]+=1;got_status[x['status']]+=1
            if x['block_type']!='Header' and x['native_id']:got_ids[(x['block_type'],x['native_id'])]+=1
    diff=source_ids-got_ids,got_ids-source_ids
    return {'source_path':str(path),'source_types':dict(expected_types),'output_types':dict(got_types),
            'source_ids':sum(source_ids.values()),'output_ids':sum(got_ids.values()),
            'missing_ids':sum(diff[0].values()),'extra_ids':sum(diff[1].values()),
            'status': 'PASS' if expected_types==got_types and not any(diff) else 'FAIL'}

def main():
    OUT.mkdir(exist_ok=True)
    rows=[];audits=[]
    for name in ('go.obo','go-basic.obo'):
        item=run_one(ROOT/name);rows.append(item);audits.append(audit_one(item))
    result={'scope':'two OBO views only; GO OWL G1 pending','views':rows,'audits':audits,
            'status':'PASS' if all(x['status']=='PASS' for x in audits) else 'FAIL'}
    (OUT/'summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':result['status'],'types':[x['block_types'] for x in rows]}))

if __name__=='__main__':main()
