"""T9-23 pass 1: NEW revisions of the T9 ledgers/side tables that resolve today.  Old files are only read.
usage: repoint.py <family> [--cat DIR] [--limit N]      families: A, units, t910, ppi, unitmaps, astats
Adds columns (all old columns kept, same rows, same order, one output file per old file):
  catalog_dataset, catalog_unit_id, catalog_n_units, catalog_ordinal_lo, catalog_ordinal_hi (half open), resolved_via, resolved_reason
Catalog: a CONCRETE directory (default candidate-20261112 = target of the live link); never the link, never the reader.
shortcut: ordinals only where the old key is already a catalog unit row (catalog unit_id tables) or a record ordinal; v2 part-relative
row ranges (A, prot-pack, pmc-oa) get NULL ordinals.  Upgrade when T2 builds the (dataset, unit, ordinal) resolver."""
import sys, os, glob, json, re, hashlib, time, collections
import duckdb, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
pa.set_cpu_count(1); pa.set_io_thread_count(1)
R6 = '/nas/nas6/users/wzc/datasets/training-items-v1/'; R3 = '/nas/nas3/users/wzc/datasets/training-items-v1/'
CAT1 = '/nas/nas3/users/wzc/datasets/_catalog-v3-candidate-20261112'
CAT2 = '/nas/nas3/users/wzc/datasets/_catalog-v3-candidate2-20261112'
V2CAT = '/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/'
OUT = R6 + 't9-23-repoint-rev1/'
SEP = '\x1f'
NEW = ['catalog_dataset', 'catalog_unit_id', 'catalog_n_units', 'catalog_ordinal_lo', 'catalog_ordinal_hi', 'resolved_via', 'resolved_reason']

def duck():
    con = duckdb.connect(); con.execute('set threads=1'); con.execute("set memory_limit='6GB'"); return con

def connect(cat):
    con = duck()
    con.execute(f"create table u as select unit_id,dataset,v2_unit,v3_unit,records from read_parquet('{cat}/units.parquet')")
    con.execute(f"create table m as select dataset,key,v2_output,unit_id from read_parquet('{cat}/members.parquet')")
    con.execute("create table mh as select distinct dataset, h, unit_id from (select dataset, regexp_extract(v2_output,'input-([0-9a-f]+)',1) h, unit_id from m union all select dataset, regexp_extract(v2_unit,'input-([0-9a-f]+)',1), unit_id from u) where h<>''")
    con.execute("create table mk as select distinct dataset,key,unit_id from m")
    con.execute("create table pth as select distinct path, unit_id, dataset from (select v2_output path, unit_id, dataset from m union all select v2_unit, unit_id, dataset from u union all select v3_unit, unit_id, dataset from u)")
    con.execute("create table ud as select distinct dataset from u")
    con.execute(f"create table v2c as select key,dataset,output from read_parquet('{V2CAT}*.parquet', union_by_name=true, filename=true) where filename not like '%source-aliases%'")
    con.execute("create table vh as select distinct dataset, regexp_extract(output,'input-([0-9a-f]+)',1) h from v2c")
    con.execute("create table vk as select distinct dataset,key from v2c")
    con.execute("create table vp as select distinct output path from v2c")
    return con

def resolve(con, pairs, kind):
    """pairs: iterable of (ds or None, id) -> dict[(ds,id)] = (catalog_dataset, catalog_unit_id, n_units, via, reason)"""
    con.execute("create or replace table q(ds varchar, id varchar)")
    con.executemany("insert into q values (?,?)", [list(p) for p in pairs])
    dsj = "(q.ds is null or {t}.dataset=q.ds)"
    if kind == 'uid':
        j = "left join u t on t.unit_id=q.id and " + dsj.format(t='t'); inv = "false"
    elif kind == 'hash':
        j = "left join mh t on t.dataset=q.ds and starts_with(t.h,q.id)"; inv = "exists(select 1 from vh where vh.dataset=q.ds and starts_with(vh.h,q.id))"
    elif kind == 'inputname':
        j = "left join mh t on t.dataset=q.ds and regexp_extract(q.id,'input-([0-9a-f]+)',1)<>'' and starts_with(t.h,substr(regexp_extract(q.id,'input-([0-9a-f]+)',1),1,16))"
        inv = "exists(select 1 from vh where vh.dataset=q.ds and starts_with(vh.h,substr(regexp_extract(q.id,'input-([0-9a-f]+)',1),1,16)))"
    elif kind == 'key':
        j = "left join mk t on t.dataset=q.ds and t.key=q.id"; inv = "exists(select 1 from vk where vk.dataset=q.ds and vk.key=q.id)"
    elif kind == 'path':
        j = "left join pth t on t.path=q.id"; inv = "exists(select 1 from vp where vp.path=q.id)"
    else: raise ValueError(kind)
    base = con.execute(f"select q.ds,q.id, count(distinct t.unit_id) n, min(t.unit_id) cu, min(t.dataset) cd from q {j} group by q.ds,q.id").fetchall()
    flags = {}
    if kind != 'uid':
        for ds, id_, ds_live, in_v2 in con.execute(f"select q.ds,q.id, q.ds is not null and exists(select 1 from ud where ud.dataset=q.ds), {inv} from q").fetchall():
            flags[(ds, id_)] = (ds_live, in_v2)
    else:
        for ds, id_, ds_live in con.execute("select q.ds,q.id, q.ds is not null and exists(select 1 from ud where ud.dataset=q.ds) from q").fetchall():
            flags[(ds, id_)] = (ds_live, False)
    out = {}
    for ds, id_, n, cu, cd in base:
        if n >= 1:
            out[(ds, id_)] = (cd, cu, n, 'catalog', None); continue
        ds_live, in_v2 = flags[(ds, id_)]
        if kind == 'uid': why = 'unit_id is not in the catalog units table' + (' for this dataset' if ds else '')
        elif ds is not None and not ds_live: why = 'dataset has no unit in the live v3 catalog (v2 catalog fallback only; conversion pending or kept in v2)'
        elif in_v2: why = 'dataset has live units but this unit/key/path is not registered in the v3 catalog; the v2 catalog names it'
        else: why = 'dataset has live units; neither the v3 nor the v2 catalog names this unit/key/path (v2 dir absent or stale)'
        out[(ds, id_)] = (None, None, 0, 'v2-fallback-only', why)
    return out

def add_cols(t, ds_arr, id_arr, mp, ord_lo=None, ord_hi=None):
    ds = ds_arr if ds_arr is not None else pa.array([''] * len(id_arr), pa.string())
    keys = pc.binary_join_element_wise(pc.fill_null(ds, ''), pc.fill_null(id_arr, ''), SEP)
    ks = list(mp)
    kk = pa.array([(a or '') + SEP + b for a, b in ks])
    idx = pc.index_in(keys, value_set=kk)
    assert pc.sum(pc.is_null(idx).cast(pa.int64())).as_py() in (0, None), 'unmapped key (row id not in the distinct set)'
    vals = [mp[k] for k in ks]
    def col(i, typ): return pc.take(pa.array([v[i] for v in vals], typ), idx)
    cd, cu, n, via, why = col(0, pa.string()), col(1, pa.string()), col(2, pa.int32()), col(3, pa.string()), col(4, pa.string())
    ok = pc.and_(pc.equal(via, 'catalog'), pc.equal(n, 1))
    def ordc(a):
        if a is None: return pa.nulls(len(id_arr), pa.int64())
        return pc.if_else(ok, pc.cast(a, pa.int64()), pa.scalar(None, pa.int64()))
    cols = [cd, cu, n, ordc(ord_lo), ordc(ord_hi), via, why]
    out = t
    for name, c in zip(NEW, cols): out = out.append_column(name, c)
    return out

def distinct_pairs(g, dscol, idcol, ds_const=None, extra=None):
    con = duck()
    d = dscol if dscol else (f"'{ds_const}'" if ds_const else 'null')
    expr = idcol
    return [(a, b) for a, b in con.execute(f"select distinct {d}, {expr} from read_parquet('{g}', union_by_name=true) where {expr} is not null").fetchall()]

def revise(pack, files, base, mp, dscol, idcol, ds_const, ordspec, summ, idfun=None, post=None, con=None):
    """one output file per old file; asserts rows equal and old columns unchanged."""
    tot = collections.Counter(); ids_via = collections.defaultdict(set)
    for f in files:
        rel = os.path.relpath(f, base); outp = OUT + pack + '/' + rel
        t = pq.read_table(f)
        idarr = t[idcol] if idfun is None else idfun(t)
        dsarr = t[dscol] if dscol else (pa.array([ds_const] * t.num_rows) if ds_const else None)
        lo = hi = None
        if ordspec:
            lo, hi = ordspec(t)
        new = add_cols(t, dsarr, idarr.combine_chunks() if hasattr(idarr, 'combine_chunks') else idarr, mp, lo, hi)
        if post: new = post(new, con)
        os.makedirs(os.path.dirname(outp), exist_ok=True)
        pq.write_table(new, outp + '.tmp', compression='zstd'); os.replace(outp + '.tmp', outp)      # always rewritten (no reuse of an old output)
        assert new.num_rows == t.num_rows, (f, 'rows differ')
        assert new.select(t.column_names).equals(t), (f, 'old column changed')       # (d) no old column changed
        tot['files'] += 1; tot['rows'] += new.num_rows
        for v, c in collections.Counter(new['resolved_via'].to_pylist()).items(): tot['rows_' + v] += c
    summ.update(dict(tot))
    return summ


def post_pcdesc(new, con):
    """t9-22 pc ledger: `ordinal` is key-local (0..records-1 inside each key); the unit row is the key's unit_row_start + (ordinal - ordinal_start),
    taken from the v3 unit's members.parquet.  NULL when the key/ordinal is not in that table."""
    uids = sorted(set(x for x in new['catalog_unit_id'].to_pylist() if x))
    ks, st, os_, nn = [], [], [], []
    for uid in uids:
        v3 = con.execute("select v3_unit from u where unit_id=?", [uid]).fetchone()[0]
        m = pq.read_table(v3 + '/members.parquet', columns=['key', 'unit_row_start', 'ordinal_start', 'records']).to_pydict()
        ks += m['key']; st += m['unit_row_start']; os_ += m['ordinal_start']; nn += m['records']
    keys = pc.list_element(pc.split_pattern(new['record_id'], ':'), 0)
    idx = pc.index_in(keys, value_set=pa.array(ks))
    take = lambda a: pc.take(pa.array(a, pa.int64()), idx)
    ordn = new['ordinal']
    rel = pc.subtract(ordn, take(os_))
    ok = pc.and_(pc.and_(pc.is_valid(idx), pc.greater_equal(rel, 0)), pc.less(rel, take(nn)))
    ok = pc.and_(pc.fill_null(ok, False), pc.and_(pc.equal(new['resolved_via'], 'catalog'), pc.equal(new['catalog_n_units'], 1)))
    lo = pc.if_else(ok, pc.add(take(st), rel), pa.scalar(None, pa.int64()))
    hi = pc.if_else(ok, pc.add(lo, 1), pa.scalar(None, pa.int64()))
    i = new.column_names.index('catalog_ordinal_lo')
    new = new.set_column(i, 'catalog_ordinal_lo', lo).set_column(i + 1, 'catalog_ordinal_hi', hi)
    return new

def lohi_rows(t): return t['row_lo'], t['row_hi']
def lohi_unit_row(t): return t['unit_row'], pc.add(t['unit_row'], 1)
def lohi_l1_unit_row(t): return t['l1_unit_row'], pc.add(t['l1_unit_row'], 1)
def lohi_ordinal(t): return t['ordinal'], pc.add(t['ordinal'], 1)
def key_of_record_id(t): return pc.utf8_slice_codeunits(t['record_id'], 0, 64) if False else pc.list_element(pc.split_pattern(t['record_id'], ':'), 0)

SPECS = {  # family -> list of (pack, files glob, base, dscol, idcol, ds_const, kind, ordspec, idfun)
 'A': [('a-20261111-r1', R6 + 'a-20261111-r1/coverage-final-r5/*/*.parquet', R6 + 'a-20261111-r1/', 'l1_dataset', 'unit_id', None, 'hash', None, None)],
 'units': [
  ('prot-pack-s20261111', R3 + 'prot-pack-s20261111/coverage-final/ledger.parquet', R3 + 'prot-pack-s20261111/', 'l1_dataset', 'unit', None, 'inputname', None, None),
  ('t9-05-cpd-20261111', R3 + 't9-05-cpd-20261111/coverage/coverage-final.parquet', R3 + 't9-05-cpd-20261111/', 'l1_dataset', 'unit_id', None, 'uid', lohi_rows, None),
  ('struct-pack-s20261111', R6 + 'struct-pack-s20261111/coverage-final-r2/ledger.parquet', R6 + 'struct-pack-s20261111/', 'l1_dataset', 'unit_id', None, 'uid', lohi_rows, None),
  ('struct-pack-s20261111', R6 + 'struct-pack-s20261111/coverage-final-r2/ledger_rows.parquet', R6 + 'struct-pack-s20261111/', None, 'unit_id', None, 'uid', lohi_unit_row, None),
  ('t9-09-pmc-oa-20261111', R6 + 't9-09-pmc-oa-20261111/coverage/*.parquet', R6 + 't9-09-pmc-oa-20261111/', None, 'unit', 'pmc-oa-xml-txt-partial', 'hash', None, None),
  ('t9-22-defn-text-20261112', R6 + 't9-22-defn-text-20261112/pc/ledger/pcdesc.parquet', R6 + 't9-22-defn-text-20261112/', None, 'record_id', 'pubchem-description-text', 'key', lohi_ordinal, key_of_record_id),
  ('t9-14-stitch-facets-20261112', R6 + 't9-14-stitch-facets-20261112/hold/held_all_splits.parquet', R6 + 't9-14-stitch-facets-20261112/', None, 'unit_id', None, 'uid', lohi_unit_row, None),
  ('t9-14-stitch-facets-20261112', R6 + 't9-14-stitch-facets-20261112/held_outcome/v4/*.parquet', R6 + 't9-14-stitch-facets-20261112/', None, 'l1_unit_id', None, 'uid', lohi_l1_unit_row, None),
 ],
 't910': [
  ('t9-10-prot-facets-20261111', R6 + 't9-10-prot-facets-20261111/parts.parquet', R6 + 't9-10-prot-facets-20261111/', 'dataset', 'unit', None, 'path', None, None),
  ('t9-10-prot-facets-20261111', R6 + 't9-10-prot-facets-20261111/src_units.parquet', R6 + 't9-10-prot-facets-20261111/', 'dataset', 'output', None, 'path', None, None)],
}


def _write(tbl, outp):
    os.makedirs(os.path.dirname(outp), exist_ok=True)
    pq.write_table(tbl, outp + '.tmp', compression='zstd'); os.replace(outp + '.tmp', outp)

def ppi(con, summ_list, cat, msha):
    """t9-16 ppi_interface ledgers: record_id = '<v3 unit dir>/records/<part>#<row>' -> (catalog_unit_id, part, part_row)."""
    pack = 't9-16-facets-20261112'; base = R6 + pack + '/'
    for f in sorted(glob.glob(base + 'ledger/ppi_interface/*.parquet')):
        t = pq.read_table(f); sp = pc.split_pattern(t['record_id'], '/records/')
        dirs = pc.list_element(sp, 0); rest = pc.split_pattern(pc.list_element(sp, 1), '#')
        mp = resolve(con, [(None, d) for d in set(dirs.to_pylist())], 'path')
        new = add_cols(t, None, dirs, mp)
        new = new.append_column('catalog_part', pc.list_element(rest, 0)).append_column('catalog_part_row', pc.cast(pc.list_element(rest, 1), pa.int64()))
        _write(new, OUT + pack + '/' + os.path.relpath(f, base))
        assert new.num_rows == t.num_rows and new.select(t.column_names).equals(t)
        c = collections.Counter(new['resolved_via'].to_pylist())
        s = dict(pack=pack, file=f, rows=new.num_rows, distinct_dirs=len(mp), catalog=cat, members_sha256=msha, **{'rows_' + k: v for k, v in c.items()})
        summ_list.append(s); print(json.dumps(s), flush=True)

def astats(con, summ_list, cat, msha):
    """pack A stats/<dataset>/<unit>.json field l1_output (v2 unit path) -> NEW sidecar table; the json files are not edited."""
    import csv
    pack = 'a-20261111-r1'; base = R6 + pack + '/'
    rows = []
    for f in sorted(glob.glob(base + 'stats/*/*.json')):
        v = json.load(open(f)).get('l1_output')
        rows.append((os.path.basename(os.path.dirname(f)), os.path.basename(f)[:-5], os.path.relpath(f, base), v))
    mp = resolve(con, [(None, r[3]) for r in rows if r[3]], 'path')
    old = {r['path']: r['status'] for r in csv.DictReader(open(os.path.dirname(os.path.abspath(__file__)) + '/../results/resolve_cand1.csv')) if r['source'].startswith('A stats')}
    cols = collections.defaultdict(list)
    for ds, stem, rel, v in rows:
        m = mp.get((None, v), (None, None, 0, 'v2-fallback-only', 'no l1_output field'))
        for k, x in zip(['l1_dataset', 'unit_id_a', 'stats_file', 'l1_output', 'catalog_dataset', 'catalog_unit_id', 'catalog_n_units', 'resolved_via', 'resolved_reason', 'resolver_status_candidate1_run'], [ds, stem, rel, v, m[0], m[1], m[2], m[3], m[4], old.get(v)]): cols[k].append(x)
        cols['v2_path_exists'].append(os.path.exists(v) if v else None)
    tbl = pa.table(cols)
    _write(tbl, OUT + pack + '/stats_l1_output.parquet')
    c = collections.Counter(cols['resolved_via'])
    agree = sum(1 for a, b in zip(cols['resolved_via'], cols['resolver_status_candidate1_run']) if (a == 'catalog') == (b == 'RESOLVED'))
    s = dict(pack=pack, table='stats_l1_output.parquet', rows=tbl.num_rows, stats_files=len(rows), catalog=cat, members_sha256=msha, via=dict(c),
             agree_with_v2_resolver_run=agree, missing_on_disk=sum(1 for x in cols['v2_path_exists'] if x is False))
    summ_list.append(s); print(json.dumps(s), flush=True)

def unitmaps(con, summ_list, cat, msha):
    """big tables keyed by a catalog unit_id (t9-15 lookup, t9-16 ledgers): per-unit sidecar, rows not rewritten (limit)."""
    pack15 = 't9-15-cpd-facets-20261112'; pack16 = 't9-16-facets-20261112'
    for pack, name, g in [(pack15, 'lookup', R6 + pack15 + '/lookup/*.parquet'), (pack16, 'ledger', R6 + pack16 + '/ledger*/*/*.parquet')]:
        d = duck()
        files = [f for f in glob.glob(g) if '_tmp' not in f]
        # only files that have a unit_id column
        keep = [f for f in files if 'unit_id' in pq.ParquetFile(f).schema_arrow.names]
        rows = d.execute(f"select unit_id, count(*) from read_parquet({keep!r}) where unit_id is not null group by 1").fetchall()
        tot = d.execute(f"select count(*) from read_parquet({keep!r})").fetchone()[0]
        mp = resolve(con, [(None, r[0]) for r in rows], 'uid')
        cols = collections.defaultdict(list)
        for uid, n in rows:
            m = mp[(None, uid)]
            for k, x in zip(['unit_id', 'rows_in_old_tables', 'catalog_dataset', 'catalog_unit_id', 'catalog_n_units', 'resolved_via', 'resolved_reason'], [uid, n, m[0], m[1], m[2], m[3], m[4]]): cols[k].append(x)
        _write(pa.table(cols), OUT + pack + f'/unitmap.{name}.parquet')
        s = dict(pack=pack, table=f'unitmap.{name}.parquet', files=len(keep), old_rows_total=tot, old_rows_with_unit_id=sum(r[1] for r in rows), distinct_units=len(rows),
                 units_via_catalog=sum(1 for v in mp.values() if v[3] == 'catalog'), catalog=cat, members_sha256=msha)
        summ_list.append(s); print(json.dumps(s), flush=True)

def main():
    fam = sys.argv[1]; cat = CAT1; lim = None
    if '--cat' in sys.argv: cat = sys.argv[sys.argv.index('--cat') + 1]
    if '--limit' in sys.argv: lim = int(sys.argv[sys.argv.index('--limit') + 1])
    if '--out' in sys.argv:
        global OUT; OUT = sys.argv[sys.argv.index('--out') + 1]
    assert 'candidate' in cat and os.path.isdir(cat) and 'l1-v3' not in cat, 'explicit catalog dir only'
    con = connect(cat)
    msha = hashlib.sha256(open(cat + '/members.parquet', 'rb').read()).hexdigest()
    usha = hashlib.sha256(open(cat + '/units.parquet', 'rb').read()).hexdigest()
    os.makedirs(OUT, exist_ok=True)
    allsumm = []
    if fam in ('ppi', 'astats', 'unitmaps'):
        {'ppi': ppi, 'astats': astats, 'unitmaps': unitmaps}[fam](con, allsumm, cat, msha)
        json.dump(allsumm, open(OUT + f'_summary.{fam}.{os.path.basename(cat)}.json', 'w'), indent=1); return
    for pack, g, base, dscol, idcol, ds_const, kind, ordspec, idfun in SPECS.get(fam, []):
        files = sorted(glob.glob(g))
        if lim: files = files[:lim]
        t0 = time.time()
        if idfun is None:
            pairs = distinct_pairs(g, dscol, idcol, ds_const)
        else:                                          # record_id -> key
            pairs = [(ds_const, k) for (k,) in duck().execute(f"select distinct split_part({idcol},':',1) from read_parquet('{g}')").fetchall()]
        mp = resolve(con, pairs, kind)
        summ = dict(pack=pack, glob=g, kind=kind, catalog=cat, members_sha256=msha, units_sha256=usha, distinct_ids=len(mp),
                    ids_via_catalog=sum(1 for v in mp.values() if v[3] == 'catalog'), ids_multi_unit=sum(1 for v in mp.values() if v[2] > 1))
        revise(pack, files, base, mp, dscol, idcol, ds_const, ordspec, summ, idfun, post_pcdesc if idfun is key_of_record_id else None, con)
        summ['seconds'] = round(time.time() - t0, 1)
        if kind == 'hash' and pack.startswith('a-'):
            with open(OUT + pack + '/unmatched_units.csv', 'w') as fo:
                fo.write('l1_dataset,unit_id,reason\n')
                for (a, b), v in sorted(mp.items()):
                    if v[3] != 'catalog': fo.write(f'{a},{b},"{v[4]}"\n')
        allsumm.append(summ); print(json.dumps(summ), flush=True)
    json.dump(allsumm, open(OUT + f'_summary.{fam}.{os.path.basename(cat)}.json', 'w'), indent=1)

if __name__ == '__main__':
    main()
