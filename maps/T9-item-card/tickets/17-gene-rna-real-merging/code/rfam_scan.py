#!/usr/bin/env python3
"""T9-17: Rfam 15.1 family table (Rfam.cm) and per-family aggregate of Rfam.full_region (10,070,931 data rows).
usage: rfam_scan.py OUTDIR      -> BR/rfam-families.parquet, BR/rfam-region-aggregate.json (line kinds), OUT/side/rfam_stats.json
Reads L1 only.  Region aggregate per family: rows, distinct rfamseq accessions, bit score min / max / mean, rows with the truncated flag != 0, rows on reverse strand (start > end)."""
import collections, glob, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
import c17

def families():
    fam = {}; kinds = collections.Counter()
    for p in sorted(glob.glob(c17.RFAM_CM + '/records/part-*.parquet')):
        t = pq.read_table(p, columns=['record_id', 'ordinal', 'payload'])
        for rid, o, pl in zip(t['record_id'].to_pylist(), t['ordinal'].to_pylist(), t['payload'].to_pylist()):
            kinds[pl['block_format'].split(' ')[0]] += 1
            d = {}
            for ln in pl['lines']:
                d.setdefault(ln['key'], ln['value'])
            acc = d.get('ACC')
            if not acc: kinds['no_acc'] += 1; continue
            f = fam.setdefault(acc, {'acc': acc, 'name': None, 'desc': None, 'clen': None, 'ga': None, 'tc': None, 'nc': None, 'cm_record': None, 'hmm_record': None, 'name_mismatch': False})
            if pl['block_format'].startswith('INFERNAL'):
                f['name'] = d.get('NAME'); f['desc'] = d.get('DESC'); f['clen'] = int(d['CLEN']) if d.get('CLEN') else None
                f['ga'], f['tc'], f['nc'] = d.get('GA'), d.get('TC'), d.get('NC'); f['cm_record'] = rid
            else:
                f['hmm_record'] = rid
                if f['name'] is not None and d.get('NAME') != f['name']: f['name_mismatch'] = True
    return fam, kinds

def main():
    outd = sys.argv[1]; t0 = time.time()
    fam, kinds = families()
    pairs = []; agg = {}; lk = collections.Counter(); nrows = 0; nondata = []; nfields = collections.Counter()
    for p in sorted(glob.glob(c17.RFAM_REG + '/records/part-*.parquet')):
        t = pq.read_table(p, columns=['ordinal', 'payload'])
        P = t['payload']; kind = pc.struct_field(P, 'line_kind'); fl = pc.struct_field(P, 'fields')
        nrows += t.num_rows
        for k, c in zip(*np.unique(np.array(kind.to_pylist()), return_counts=True)): lk[k] += int(c)
        m = pc.equal(kind, 'data')
        nd = t.filter(pc.invert(m)); nondata += list(zip(nd['ordinal'].to_pylist(), pc.struct_field(nd['payload'], 'line_kind').to_pylist()))
        fl = fl.filter(m)
        for k, c in zip(*np.unique(pc.list_value_length(fl).to_numpy(), return_counts=True)): nfields[int(k)] += int(c)
        acc = pc.list_element(fl, 0); seq = pc.list_element(fl, 1)
        st = pc.cast(pc.list_element(fl, 2), pa.int64()); en = pc.cast(pc.list_element(fl, 3), pa.int64())
        bit = pc.cast(pc.list_element(fl, 4), pa.float64()); trunc = pc.not_equal(pc.list_element(fl, 8), '0')
        tb = pa.table({'acc': acc, 'seq': seq, 'bit': bit, 'trunc': trunc, 'rev': pc.greater(st, en)})
        g = tb.group_by('acc').aggregate([('bit', 'min'), ('bit', 'max'), ('bit', 'sum'), ('bit', 'count'), ('trunc', 'sum'), ('rev', 'sum')]).to_pylist()
        for r in g:
            a = agg.setdefault(r['acc'], [1e18, -1e18, 0.0, 0, 0, 0])
            a[0] = min(a[0], r['bit_min']); a[1] = max(a[1], r['bit_max']); a[2] += r['bit_sum']; a[3] += r['bit_count']; a[4] += r['trunc_sum']; a[5] += r['rev_sum']
        pairs.append(tb.select(['acc', 'seq']).group_by(['acc', 'seq']).aggregate([]))
        print('part', p[-20:], t.num_rows, round(time.time() - t0), flush=True)
    pp = pa.concat_tables(pairs).group_by(['acc', 'seq']).aggregate([]).group_by('acc').aggregate([('seq', 'count')]).to_pylist()
    nseq = {r['acc']: r['seq_count'] for r in pp}
    rows = []
    for acc in sorted(set(fam) | set(agg)):
        f = fam.get(acc, {'acc': acc, 'name': None, 'desc': None, 'clen': None, 'ga': None, 'tc': None, 'nc': None, 'cm_record': None, 'hmm_record': None, 'name_mismatch': False})
        a = agg.get(acc, [0, 0, 0.0, 0, 0, 0])
        f = dict(f); f.update({'n_regions': a[3], 'n_seqs': nseq.get(acc, 0), 'bit_min': a[0] if a[3] else None, 'bit_max': a[1] if a[3] else None,
                               'bit_mean': (a[2] / a[3]) if a[3] else None, 'n_truncated': a[4], 'n_reverse': a[5], 'in_cm': acc in fam, 'in_regions': acc in agg})
        rows.append(f)
    c17.atomic_write(pa.Table.from_pylist(rows), c17.BR + '/rfam-families.parquet')
    c17.atomic_write(pa.table({'ordinal': pa.array([int(o) for o, k in nondata], pa.int64()), 'line_kind': pa.array([k for o, k in nondata])}), c17.BR + '/rfam-region-nondata.parquet')
    out = {'cm_block_kinds': dict(kinds), 'families_cm': len(fam), 'families_regions': len(agg), 'families_union': len(rows), 'regions_total_data': sum(a[3] for a in agg.values()),
           'region_rows_read': nrows, 'data_rows_by_field_count': {str(k): v for k, v in nfields.items()}, 'region_line_kinds': dict(lk), 'name_mismatch_between_cm_blocks': sum(1 for f in fam.values() if f['name_mismatch']),
           'families_without_regions': sum(1 for r in rows if not r['in_regions']), 'families_without_cm': sum(1 for r in rows if not r['in_cm']), 'seconds': round(time.time() - t0, 1)}
    os.makedirs(outd + '/side', exist_ok=True); json.dump(out, open(outd + '/side/rfam_stats.json', 'w'), indent=1); print(json.dumps(out, indent=1))

if __name__ == '__main__':
    main()
