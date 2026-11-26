#!/usr/bin/env python3
"""T9-17 coverage ledger `coverage-t917` over the T9-07 scope S (86,571,640 L1 records of 54 units).  Starts from coverage-final-r3 (T9-07 + T9-13) and replaces the dispositions of
RNAcentral, SILVA (per-record states from ledger-<tag>/), Rfam.full_region and Rfam.cm.  Everything else is copied.  Output OUT/coverage-t917/ledger.parquet (run-length) + summary.json.
usage: ledger17.py OUT [--tag main]"""
import collections, glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
import c17
SMAP = {'rep_v2_item': ('item', 'rna-pack-v2 merged or linked entry (representative)'), 'single_v1_item': ('item', 'rna-pack-v1 item unchanged'),
        'member_exact': ('merged', 'identical sequence listed in the representative entry'), 'member_near': ('merged', 'near-identical sequence listed in the representative entry (substitutions in the member table)')}

def runs(key, ords, codes, names):
    o = np.argsort(ords, kind='stable'); ords = ords[o]; codes = codes[o]
    cut = np.nonzero((np.diff(codes) != 0) | (np.diff(ords) != 1))[0] + 1
    lo = np.concatenate([[0], cut]); hi = np.concatenate([cut, [len(ords)]]) - 1
    return [(key, int(ords[l]), int(ords[h]), names[int(codes[l])], int(h - l + 1)) for l, h in zip(lo, hi)]

def main():
    out = sys.argv[1]; T = sys.argv[sys.argv.index('--tag') + 1] if '--tag' in sys.argv else 'main'
    r3 = pq.read_table(c17.OUT07 + '/coverage-final-r3/ledger.parquet').to_pylist()
    rna_keys = {'9648aba423ff', '599cc951defb', '21414b5e6a35'}; rfam_reg, rfam_cm = 'fde8455eccc2', 'b518f8aaf042'
    new = []; rep = collections.Counter()
    for r in r3:
        k = r['unit_key'][:12]
        if k in rna_keys or (k in (rfam_reg, rfam_cm)): continue
        new.append(r)
    # RNA per-record states
    led = pa.concat_tables([pq.read_table(f) for f in sorted(glob.glob('%s/ledger-%s/b*.parquet' % (out, T)))])
    rid = led['record_id'].to_pylist(); key = [x.split(':')[0] for x in rid]; ordn = led['ordinal'].to_numpy(); st = led['state'].to_pylist(); rs = led['reason'].to_pylist()
    by = collections.defaultdict(lambda: ([], [], []))
    for k, o, s, r in zip(key, ordn, st, rs): by[k][0].append(o); by[k][1].append((s, r)); 
    names = []; idx = {}
    for k, (o, sr, _) in by.items():
        codes = []
        for x in sr:
            if x not in idx: idx[x] = len(names); names.append(x)
            codes.append(idx[x])
        by[k] = (np.array(o, np.int64), np.array(codes, np.int32), None)
    grp = {}
    for r in r3: grp[r['unit_key']] = r['group']
    for k, (o, c, _) in by.items():
        for (kk, lo, hi, nm, cnt) in runs(k, o, c, names):
            s, reason = nm
            disp, rr = SMAP.get(s, ('excluded', reason if s in ('held', 'excluded') else s))
            if s == 'held': disp, rr = 'excluded', 'core_withheld:isolation_hold'
            if s in SMAP: rr = SMAP[s][1]
            new.append({'l1_dataset': 'nas4-supplemental', 'unit_key': k, 'row_lo': lo, 'row_hi': hi, 'disposition': disp, 'reason': rr, 'item_count': 0, 'group': grp.get(k, 'rnacentral')})
            rep[(grp.get(k, '?'), disp, rr)] += cnt
    # Rfam regions
    full = {r['unit_key']: r for r in r3 if r['unit_key'].startswith(rfam_reg)}
    ukey = next(iter(full)); n_reg = sum(r['row_hi'] - r['row_lo'] + 1 for r in r3 if r['unit_key'] == ukey)
    nd = pq.read_table(c17.BR + '/rfam-region-nondata.parquet').to_pydict()
    nd_o = np.array(sorted(nd['ordinal']), np.int64)
    cod = np.zeros(n_reg, np.int8); cod[nd_o] = 1
    for (kk, lo, hi, nm, cnt) in runs(ukey, np.arange(n_reg), cod, ['data', 'nondata']):
        if nm == 'data': d, rr = 'aggregated', 'family aggregate of the region rows (count, sequences, bit-score range, truncated) in the rfam-family item; region coordinates are not rendered'
        else: d, rr = 'excluded', 'not_a_data_row'
        new.append({'l1_dataset': 'nas4-supplemental', 'unit_key': ukey, 'row_lo': lo, 'row_hi': hi, 'disposition': d, 'reason': rr, 'item_count': 0, 'group': 'rfam'}); rep[('rfam', d, rr[:40])] += cnt
    # Rfam.cm
    ck = next(r['unit_key'] for r in r3 if r['unit_key'].startswith(rfam_cm)); n_cm = sum(r['row_hi'] - r['row_lo'] + 1 for r in r3 if r['unit_key'] == ck)
    fams = pq.read_table(c17.BR + '/rfam-families.parquet').to_pylist()
    cod = np.full(n_cm, 2, np.int8)
    for f in fams:
        if f['cm_record']: cod[int(f['cm_record'].split(':')[-1])] = 0
        if f['hmm_record']: cod[int(f['hmm_record'].split(':')[-1])] = 1
    for (kk, lo, hi, nm, cnt) in runs(ck, np.arange(n_cm), cod, ['cm', 'hmm', 'other']):
        d, rr = {'cm': ('item', 'rfam-family item (INFERNAL block)'), 'hmm': ('aggregated', 'HMMER3 block of the same family (name, accession, description cross-checked against the INFERNAL block)'), 'other': ('excluded', 'no_acc')}[nm]
        new.append({'l1_dataset': 'nas4-supplemental', 'unit_key': ck, 'row_lo': lo, 'row_hi': hi, 'disposition': d, 'reason': rr, 'item_count': 0, 'group': 'rfam'}); rep[('rfam-cm', d, rr[:40])] += cnt
    tb = pa.Table.from_pylist(new, schema=pq.read_schema(c17.OUT07 + '/coverage-final-r3/ledger.parquet'))
    d = out + '/' + (sys.argv[sys.argv.index('--name') + 1] if '--name' in sys.argv else 'coverage-t917'); os.makedirs(d, exist_ok=True); c17.atomic_write(tb, d + '/ledger.parquet')
    tot = int(pc.sum(pc.subtract(tb['row_hi'], tb['row_lo'])).as_py()) + tb.num_rows
    tot3 = sum(r['row_hi'] - r['row_lo'] + 1 for r in r3)
    summ = {'denominator_r3': tot3, 'ledger_rows_records': tot, 'difference': tot3 - tot, 'by_group_disposition_reason': {'|'.join(map(str, k)): v for k, v in sorted(rep.items())},
            'catalog_note': 'L1 reads in this ticket use explicit unit directories (v2 layout) and the v3 catalog /nas/nas3/users/wzc/datasets/_catalog/l1-v3/units.parquet for UniProt xrefs'}
    json.dump(summ, open(d + '/summary.json', 'w'), indent=1); print(json.dumps({k: summ[k] for k in ('denominator_r3', 'ledger_rows_records', 'difference')}))

if __name__ == '__main__':
    main()
