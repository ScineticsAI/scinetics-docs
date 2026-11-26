"""T9-23 step 1h: assemble results/inventory.csv from scan_raw.json (schemas, footers, path fields), key_join2.csv (sampled ids vs catalogs),
cited_paths.csv + resolve_*.csv (full distinct cited unit paths)."""
import json, csv, re, collections, os
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/results/'
raw = json.load(open(D + 'scan_raw.json'))
def pkind(f, ex):
    p = ' '.join(x for x, _ in f['prefixes']) + ' ' + ex
    if '_catalog' in p: return 'catalog file/dir (provenance)'
    if 'training-items-v1' in p: return 'pack-internal path (not L1)'
    if 'T9-item-card' in p or '/docs/' in p or '/scratch/' in p: return 'doc/ticket path (not L1)'
    if 'RSI-BioMatrix-CPT' in p or 'screen-v1' in p or 'tokenizer' in p or '_l2_bridges' in p or '_t9-16-work' in p: return 'other input path (not L1 unit)'
    if f['field'].endswith('.part') or f['field'].endswith('.files[].path') or ex.startswith('input-') or ex.startswith('coverage-') or ex.startswith('uniprot-'): return 'pack-internal relative name (not a path)'
    if '-v3' in p: return 'v3 unit dir (or v3 parquet#row)'
    if '/l1/' in p or '/l1' in p: return 'L1 unit dir / L1 root (v2 form)'
    if 'raw-ext' in p or 'pro5000-imports' in p: return 'source/raw file path (not L1)'
    return 'other'
rows = []
full = {}
for fn in ('cited_paths.csv', 'resolve_cand1.csv', 'resolve_c2.csv'):
    if os.path.exists(D + fn): full[fn] = list(csv.DictReader(open(D + fn)))
cp = full.get('cited_paths.csv', [])
bysrc = collections.defaultdict(list)
for r in cp: bysrc[r['source']].append(r)
def full_stats(src):
    rs = bysrc.get(src)
    if not rs: return ('', '', '', '', '')
    ex = sum(r['exists'] == 'True' for r in rs)
    out = [len(rs), '%d (%.1f%%)' % (ex, 100 * ex / len(rs))]
    for fn in ('resolve_cand1.csv', 'resolve_c2.csv'):
        rr = [r for r in full.get(fn, []) if r['source'] == src]
        if rr:
            ok = sum(r['status'] == 'RESOLVED' for r in rr); v3 = sum(r['is_v3_unit_in_catalog'] == 'True' for r in rr)
            rc = collections.Counter((r['reason'].split(':')[0] or 'RESOLVED') for r in rr)
            out.append('%s: RESOLVED %d/%d (%.1f%%); path is a v3 unit in catalog %d; reasons %s' % (fn[8:-4], ok, len(rr), 100 * ok / len(rr), v3, dict(rc)))
        else: out.append('')
    return out
FULLSRC = {('A-text a-20261111-r1', '.l1_output'): 'A stats.l1_output', ('t9-10', 'output'): 't9-10 src_units.output', ('t9-10', 'unit'): 't9-10 parts.unit', ('t9-16', 'record_id'): 't9-16 ppi_interface ledger record_id (unit dir)'}
H = ['row_type', 'pack', 'file_pattern', 'column_or_field', 'files', 'rows_footer', 'path_kind_or_ref_kind', 'prefixes_top5_with_counts', 'sample_n_hits', 'exist_checked_n', 'exist_raw_pct', 'exist_unit_dir_pct', 'full_distinct_paths', 'full_exist', 'resolve_candidate1_live_target', 'resolve_candidate2', 'example']
out = []
for x in raw:
    for f in x['path_fields']:
        key = (x['pack'], f['field']) if x['kind'] == 'json' else (x['pack'].split()[0] if False else x['pack'], f['field'])
        src = None
        if x['pack'].startswith('A-text') and f['field'] == '.l1_output': src = 'A stats.l1_output'
        elif x['pack'] == 't9-10' and x['pattern'] == 'src_units.parquet' and f['field'] == 'output': src = 't9-10 src_units.output'
        elif x['pack'] == 't9-10' and x['pattern'] == 'parts.parquet' and f['field'] == 'unit': src = 't9-10 parts.unit'
        elif x['pack'] == 't9-16' and x['pattern'].startswith('ledger/ppi_interface'): src = 't9-16 ppi_interface ledger record_id (unit dir)'
        fs = full_stats(src) if src else ('', '', '', '')
        n = f['n_exist_checked']
        out.append(['path_field', x['pack'], x['pattern'], f['field'], x['files'], x.get('rows', ''), pkind(f, f['example']),
                    '; '.join('%s=%d' % (p or '(name only)', c) for p, c in f['prefixes']), f['hits'], n,
                    '%.0f' % (100 * f['exist_raw'] / n) if n else '', '%.0f' % (100 * f['exist_unit'] / n) if n else '',
                    fs[0], fs[1], fs[2] if len(fs) > 2 else '', fs[3] if len(fs) > 3 else '', f['example'][:160]])
w = csv.writer(open(D + 'inventory.csv', 'w')); w.writerow(H)
for r in out: w.writerow(r)
# key tables
kj = collections.defaultdict(lambda: collections.Counter())
for r in csv.DictReader(open(D + 'key_join2.csv')):
    top = r['pattern'].split('/')[0]
    for f in list(r)[3:]: kj[(r['pack'], top, r['col'])][f] += int(r[f])
agg = collections.OrderedDict()
for x in raw:
    if x['kind'] != 'parquet': continue
    top = x['pattern'].split('/')[0]
    a = agg.setdefault((x['pack'], top), dict(files=0, rows=0, cols=collections.Counter(), pathcols=set()))
    a['files'] += x['files']; a['rows'] += x['rows']
    for c in x.get('keycols', []): a['cols'][c] += 1
    for f in x['path_fields']: a['pathcols'].add(f['field'])
w2 = csv.writer(open(D + 'inventory_tables.csv', 'w'))
w2.writerow(['pack', 'table_dir', 'files', 'rows_footer', 'reference_columns', 'has_path_column', 'ref_kind', 'sampled_key_stats(col: n_distinct, in_live_v3_members, only_in_v2_catalog, in_neither)'])
def refkind(cols):
    s = set(cols)
    k = []
    if s & {'l1_record_id', 'record_id', 'src_record_id', 'rid', 'rna_record_id', 'aux_record_id', 'member_record_id', 'first_record_id'}: k.append('record_id (key[:tag:ordinal])')
    if s & {'l1_key', 'read_key', 'canonical_key', 'key', 'unit_key'}: k.append('L1 key')
    if s & {'unit_id', 'l1_unit_id', 'unit', 'canonical_unit_id'}: k.append('unit id / name')
    if s & {'l1_part', 'l1_row', 'l1_unit_row', 'row_lo', 'row_hi', 'ordinal', 'l1_ordinal', 'ord_lo', 'unit_row', 'member_ordinal', 'child_ordinal'}: k.append('position (part/row/ordinal)')
    return ' + '.join(k) or 'none found (no L1 reference column)'
for (p, t), a in agg.items():
    cols = sorted(a['cols'])
    stats = '; '.join('%s: %d, %d, %d, %d' % (c, v['n_keys_distinct'], v['in_live_v3_members'], v['not_in_live_but_in_v2_catalog'], v['in_neither']) for (pp, tt, c), v in kj.items() if pp == p and tt == t)
    w2.writerow([p, t, a['files'], a['rows'], ' '.join(cols), 'yes: ' + ' '.join(sorted(a['pathcols'])) if a['pathcols'] else 'no', refkind(cols), stats])
print(len(out), len(agg))
