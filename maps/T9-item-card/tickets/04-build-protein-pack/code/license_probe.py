#!/usr/bin/env python3
"""T9-04 read-only licence provenance probe: how many UniProt records in L1 carry their own licence statement (CC lines)?
Scans the `lines` child table (tag == 'CC', text containing 'License'/'licence'/'Creative Commons') of seeded sample of record parts.
usage: license_probe.py OUT_JSON N_PARTS_TREMBL"""
import glob, json, random, re, sys
from collections import Counter
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
U = pq.read_table('/nas/nas3/users/wzc/datasets/_catalog/l1-v3/units.parquet', columns=['dataset', 'v3_unit']).to_pylist()
sel = {'uniprot-swiss-prot': [], 'uniprot-trembl': []}
for r in U:
    if r['dataset'] in sel:
        sel[r['dataset']] += sorted(glob.glob(r['v3_unit'] + '/lines/part-*.parquet'))
rng = random.Random(20261111)
res = {}
for ds, fs in sel.items():
    pick = fs if ds == 'uniprot-swiss-prot' else rng.sample(fs, min(len(fs), int(sys.argv[2])))
    recs, with_lic, txt, nc = set(), set(), Counter(), Counter()
    for f in pick:
        t = pq.read_table(f, columns=['record_id', 'tag', 'text']).filter(pc.equal(pq.read_table(f, columns=['tag'])['tag'], 'CC'))
        ids = t['record_id'].to_pylist(); tx = t['text'].to_pylist()
        allrec = set(pq.read_table(f, columns=['record_id'])['record_id'].to_pylist())
        recs |= allrec
        for i, x in zip(ids, tx):
            if 'Creative Commons' in x or re.search(r'licen[sc]e', x, re.I):
                with_lic.add(i); txt[re.sub(r'\s+', ' ', x.strip())] += 1
                if re.search(r'\b(NC|SA|ND|NonCommercial|ShareAlike|NoDerivatives)\b|-NC|-SA|-ND', x):
                    nc[i] += 1
    res[ds] = dict(parts_scanned=len(pick), parts_total=len(fs), records_in_parts_with_lines_rows=len(recs), records_with_licence_cc_line=len(with_lic),
                   licence_line_texts=txt.most_common(5), records_with_NC_SA_ND_text=len(nc))
json.dump(res, open(sys.argv[1], 'w'), indent=1); print(json.dumps(res))
