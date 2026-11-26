#!/usr/bin/env python3
"""T9-07 coverage ledger for the gene/RNA group (scope S = nas4-supplemental sub-datasets rnacentral, silva, ensembl-116 (gtf/cdna/ncrna/dna/small files, both path
copies), rfam-15.1, encode/fantom5/epdnew (both path copies)).

usage: ledger.py --out OUT --tag T [--holds PATCH_HOLD_DIR] --name NAME
Denominator = sum of the catalog `records` of the L1 units in S (catalog l1-20261101).  Every unit gets run-length rows (l1_dataset, unit_key, row_lo, row_hi,
disposition, reason, item_count) from: builder coverage files (rnacentral, silva, ensembl canonical copies), `alias_of_canonical` (catalog dedup_class 'a'),
and static reasons (no_anchor / out_of_recipe) for the datasets that have no recipe.  Holds (patch) are carved out as excluded/core_withheld.
Check: per unit, ledger rows sum to the catalog records, no overlap; totals by disposition/reason.  Writes OUT/coverage-<NAME>/ledger.parquet + summary.json.
"""
import argparse, collections, glob, json, os, re, sys, time
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq

CAT = '/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/nas4-supplemental.parquet'
SCHEMA = pa.schema([('l1_dataset', pa.string()), ('unit_key', pa.string()), ('row_lo', pa.int64()), ('row_hi', pa.int64()), ('disposition', pa.string()),
                    ('reason', pa.string()), ('item_count', pa.int64()), ('group', pa.string())])


def classify(uri):
    u = uri.split('xdc-cpt-v1/')[-1]
    if u.startswith('raw/rnacentral-27.0'):
        return 'rnacentral', 'builder'
    if u.startswith('raw/silva-138.1'):
        return 'silva', 'builder'
    if u.startswith('raw/rfam-15.1'):
        return 'rfam', 'static:out_of_recipe'          # Rfam rows start with a family accession (RFxxxxx); there is no family recipe
    if 'ensembl-116' in u:
        base = os.path.basename(u)
        if base.endswith(('Homo_sapiens.GRCh38.116.gtf.gz', 'cdna.all.fa.gz', 'ncrna.fa.gz', 'primary_assembly.fa.gz')):
            return 'ensembl-' + ('gtf' if 'gtf' in base else 'cdna' if 'cdna' in base else 'ncrna' if 'ncrna' in base else 'dna'), 'builder'
        return 'ensembl-small', 'static:out_of_recipe'
    if u.endswith('Hs_EPDnew.dat'):
        return 'epdnew', 'static:core_withheld:license_hold'      # EPDnew: licence review (registry entry epdnew, HOLD)
    if any(x in u for x in ('encode-screen-registry', 'fantom5-2019', 'epdnew-human')):
        if u.endswith(('.bed', '.bed.gz', '.osc.txt.gz', 'Hs_EPDnew.dat', '_matrix.txt.gz')) and 'gcs-metadata' not in u:
            return 'regulatory', 'static:no_anchor'
        return 'regulatory-small', 'static:out_of_recipe'
    return None, None


def carve(runs, holds, reason):
    """runs: list of [lo, hi, disp, reason, n]; holds: sorted ordinals to turn into excluded/reason."""
    if not holds:
        return runs
    out = []
    hs = sorted(holds); j = 0
    for lo, hi, d, r, n in runs:
        cur = lo
        while j < len(hs) and hs[j] < lo:
            j += 1
        k = j
        while k < len(hs) and hs[k] <= hi:
            h = hs[k]
            if h > cur:
                out.append([cur, h - 1, d, r, (h - cur) if d == 'item' else 0])
            out.append([h, h, 'excluded', reason, 0]); cur = h + 1; k += 1
        if cur <= hi:
            out.append([cur, hi, d, r, (hi - cur + 1) if d == 'item' else 0])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--tag', default='main'); ap.add_argument('--name', default='v1')
    ap.add_argument('--holds', default=None, help='parquet files with columns l1_key,l1_ordinal,reason (items removed by a patch)')
    a = ap.parse_args()
    cat = pq.read_table(CAT, columns=['key', 'source_uri', 'records', 'dedup_class', 'dedup_canonical_key']).to_pylist()
    units = {}
    for r in cat:
        grp, how = classify(r['source_uri'])
        if grp:
            units[r['key']] = dict(r, group=grp, how=how)
    nas4_total = sum(r['records'] for r in cat)
    S_total = sum(u['records'] for u in units.values())
    # builder coverage
    bcov = collections.defaultdict(list)
    for f in sorted(glob.glob('%s/coverage-%s/*.parquet' % (a.out, a.tag))):
        for r in pq.read_table(f).to_pylist():
            bcov[r['unit_key']].append([r['row_lo'], r['row_hi'], r['disposition'], r['reason'], r['item_count']])
    holds = collections.defaultdict(list)
    if a.holds:
        for f in sorted(glob.glob(a.holds + '/*.parquet')):
            t = pq.read_table(f, columns=['l1_key', 'l1_ordinal', 'reason']).to_pylist()
            for r in t:
                holds[(r['l1_key'], r['reason'])].append(r['l1_ordinal'])
    rows = []; problems = []
    for key, u in sorted(units.items()):
        n = u['records']
        if u['dedup_class'] == 'a':
            runs = [[0, n - 1, 'excluded', 'alias_of_canonical', 0]]
        elif u['how'] == 'builder':
            runs = sorted(bcov.get(key, []))
        else:
            reason = u['how'].split(':', 1)[1]
            runs = [[0, n - 1, 'excluded', reason, 0]]
        # builder runs for a unit may have been written under a short or a full key
        if u['how'] == 'builder' and u['dedup_class'] != 'a' and not runs:
            problems.append(('no builder coverage', key, u['source_uri'][-60:]))
        for (hk, hr), hs in holds.items():
            if hk == key:
                runs = carve(runs, hs, 'core_withheld:' + hr)
        # check partition
        pos = 0; ok = True
        for lo, hi, d, r, c in sorted(runs):
            if lo != pos:
                ok = False
            pos = hi + 1
        if pos != n:
            ok = False
        if not ok:
            problems.append(('partition mismatch', key, u['source_uri'][-60:], pos, n))
        for lo, hi, d, r, c in sorted(runs):
            rows.append({'l1_dataset': 'nas4-supplemental', 'unit_key': key, 'row_lo': lo, 'row_hi': hi, 'disposition': d, 'reason': r, 'item_count': (c if d == 'item' else 0), 'group': u['group']})
    t = pa.Table.from_pylist(rows, schema=SCHEMA)
    d = '%s/coverage-%s' % (a.out, a.name); os.makedirs(d, exist_ok=True)
    pq.write_table(t, d + '/ledger.parquet.tmp', compression='zstd'); os.replace(d + '/ledger.parquet.tmp', d + '/ledger.parquet')
    ln = pc.add(pc.subtract(t['row_hi'], t['row_lo']), 1)
    t2 = t.append_column('n', ln)
    by = t2.group_by(['group', 'disposition', 'reason']).aggregate([('n', 'sum'), ('item_count', 'sum')]).to_pylist()
    tot = int(pc.sum(ln).as_py())
    summ = {'name': a.name, 'tag': a.tag, 'scope_units': len(units), 'denominator_catalog_records': S_total, 'ledger_records': tot, 'difference': S_total - tot,
            'nas4_supplemental_total_catalog_records': nas4_total, 'complement_outside_scope': nas4_total - S_total, 'problems': problems[:20], 'n_problems': len(problems),
            'by_group_disposition_reason': sorted(by, key=lambda r: (r['group'], r['disposition'], str(r['reason']))),
            'referenced_records': int(pc.sum(pc.filter(ln, pc.equal(t['disposition'], 'item'))).as_py() or 0)}
    summ['referenced_fraction'] = summ['referenced_records'] / S_total
    json.dump(summ, open(d + '/summary.json', 'w'), indent=1)
    print(json.dumps({k: v for k, v in summ.items() if k != 'by_group_disposition_reason'}, indent=1))
    for r in summ['by_group_disposition_reason']:
        print(r)


if __name__ == '__main__':
    main()
