"""T9-23 pass 1 verification of the new revisions (read-only).  usage: verify.py <check> ...   checks: counts, c2, readback <pack-key>
 counts   (a)+(b): row/file equality old vs new per table, old columns equal (re-checked here, independent of repoint.py's assert),
          duplicates of the old key equal, resolved_via counts -> results/verify_counts.json
 c2       the same mapping recomputed against candidate2 equals the written columns -> results/verify_c2.json
 readback (c): n>=2000 sampled rows per pack, fixed seed, explicit L1_V3_CATALOG, single-threaded reader -> results/verify_readback.<key>.json
"""
import os, sys, json, glob, hashlib, collections, random
HERE = os.path.dirname(os.path.abspath(__file__)); RES = HERE + '/../results/'
CAT1 = '/nas/nas3/users/wzc/datasets/_catalog-v3-candidate-20261112'; CAT2 = '/nas/nas3/users/wzc/datasets/_catalog-v3-candidate2-20261112'
os.environ['L1_V3_CATALOG'] = CAT1
sys.path.insert(0, HERE); sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3'); sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data')
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
pa.set_cpu_count(1); pa.set_io_thread_count(1)
import repoint as RP
OUT = RP.OUT; N = 2100; LOC = ('_unit', '_unit_row')    ; SEED = 20261112   # LOC: physical location keys differ for packed_into aliases by design


def old_new_pairs():
    """yield (pack, spec, old_file, new_file) for every revised file."""
    for fam in ('A', 'units', 't910'):
        for pack, g, base, dscol, idcol, dsc, kind, ordspec, idfun in RP.SPECS[fam]:
            for f in sorted(glob.glob(g)):
                yield fam, (pack, g, base, dscol, idcol, dsc, kind), f, OUT + pack + '/' + os.path.relpath(f, base)
    pack = 't9-16-facets-20261112'
    for f in sorted(glob.glob(RP.R6 + pack + '/ledger/ppi_interface/*.parquet')):
        yield 'ppi', (pack, None, RP.R6 + pack + '/', None, 'record_id', None, 'path'), f, OUT + pack + '/' + os.path.relpath(f, RP.R6 + pack + '/')

def counts():
    agg = collections.OrderedDict(); files = collections.defaultdict(lambda: ([], []))
    for fam, spec, fo, fn in old_new_pairs():
        k = (spec[0], spec[1] or 'ppi', os.path.dirname(os.path.relpath(fo, spec[2])))
        a = agg.setdefault(k, collections.Counter()); files[k][0].append(fo); files[k][1].append(fn)
        po, pn = pq.ParquetFile(fo), pq.ParquetFile(fn)
        a['files'] += 1; a['old_rows'] += po.metadata.num_rows; a['new_rows'] += pn.metadata.num_rows
        to, tn = pq.read_table(fo), pq.read_table(fn)
        a['old_cols_equal_files'] += int(tn.select(to.column_names).equals(to))
        a['extra_cols_ok_files'] += int(tn.column_names[len(to.column_names):len(to.column_names) + 7] == RP.NEW)
        for v, c in collections.Counter(tn['resolved_via'].to_pylist()).items(): a['via_' + v] += c
    res = []
    for k, v in agg.items():
        fo, fn = files[k]; cols = pq.ParquetFile(fo[0]).schema_arrow.names; q = ','.join('"%s"' % c for c in cols); dd = RP.duck()
        # table-level duplicate rows over all old columns (all files of the table together, duckdb threads=1)
        od = dd.execute(f"select count(*) from (select distinct {q} from read_parquet({fo!r}, union_by_name=true))").fetchone()[0]
        nd = dd.execute(f"select count(*) from (select distinct {q} from read_parquet({fn!r}, union_by_name=true))").fetchone()[0]
        r = dict(pack=k[0], table=k[1], dir=k[2], **dict(v)); r['table_old_dup_rows'] = v['old_rows'] - od; r['table_new_dup_rows'] = v['new_rows'] - nd
        res.append(r); print(json.dumps(r), flush=True)
    json.dump(res, open(RES + 'verify_counts.json', 'w'), indent=1)

def c2():
    con = RP.connect(CAT2); out = []
    for fam in ('A', 'units', 't910'):
        for pack, g, base, dscol, idcol, dsc, kind, ordspec, idfun in RP.SPECS[fam]:
            files = sorted(glob.glob(g)); outs = [OUT + pack + '/' + os.path.relpath(f, base) for f in files]
            d = RP.duck()
            idexpr = idcol if idfun is None else f"split_part({idcol},':',1)"
            dsx = dscol if dscol else (f"'{dsc}'" if dsc else 'null')
            rows = d.execute(f"select distinct {dsx}, {idexpr}, catalog_unit_id, resolved_via from read_parquet({outs!r}, union_by_name=true) where {idcol} is not null").fetchall()
            mp = RP.resolve(con, [(a, b) for a, b, _, _ in rows], kind)
            same = sum(1 for a, b, cu, via in rows if mp[(a, b)][1] == cu and mp[(a, b)][3] == via)
            out.append(dict(pack=pack, glob=g, ids=len(rows), same_in_candidate2=same))
            print(json.dumps(out[-1]), flush=True)
    json.dump(out, open(RES + 'verify_c2.json', 'w'), indent=1)

# ------------------------------------------------------------------------------------------------ readback
def digest(row):
    row = {k: v for k, v in row.items() if k not in LOC}
    return hashlib.sha256(json.dumps(row, sort_keys=True, default=str).encode()).hexdigest()

def readback(key):
    import reader
    U = reader.units_by_id(); PK = reader._packed_into()
    rng = random.Random(SEED)
    d = RP.duck()
    samples = []          # (rid_old or None, catalog_unit_id, catalog_dataset, pos or None, source)
    def from_out(pack, relglob, ordinal=True, where='true'):
        outs = [f for f in sorted(glob.glob(OUT + pack + '/' + relglob))]
        lo = 'catalog_ordinal_lo' if ordinal else 'null'
        q = f"select * from (select catalog_unit_id, catalog_dataset, {lo} from read_parquet({outs!r}, union_by_name=true) where resolved_via='catalog' and catalog_n_units=1 and {where}) using sample reservoir({N} rows) repeatable ({SEED})"
        return d.execute(q).fetchall()
    def rand_pos(uid): return rng.randrange(int(U[uid]['records']))
    src = key
    if key in ('A', 'prot', 'pmc', 'astats', 't910-parts', 't910-src'):
        spec = {'A': ('a-20261111-r1', 'coverage-final-r5/*/*.parquet'), 'prot': ('prot-pack-s20261111', 'coverage-final/ledger.parquet'),
                'pmc': ('t9-09-pmc-oa-20261111', 'coverage/*.parquet'), 'astats': ('a-20261111-r1', 'stats_l1_output.parquet'),
                't910-parts': ('t9-10-prot-facets-20261111', 'parts.parquet'), 't910-src': ('t9-10-prot-facets-20261111', 'src_units.parquet')}[key]
        for uid, ds, _ in from_out(spec[0], spec[1], ordinal=False): samples.append((None, uid, ds, rand_pos(uid), key))
    elif key == 't905':          # t9-05 items carry no l1_record_id: unit row sampled from the revised ranges, old key = the record at that row read by id (locate)
        for uid, ds, lo, hi in d.execute(f"select * from (select catalog_unit_id, catalog_dataset, catalog_ordinal_lo, catalog_ordinal_hi from read_parquet('{OUT}t9-05-cpd-20261111/coverage/coverage-final.parquet') where resolved_via='catalog' and catalog_n_units=1 and catalog_ordinal_hi>catalog_ordinal_lo) using sample reservoir({N} rows) repeatable ({SEED})").fetchall():
            samples.append((None, uid, ds, rng.randrange(int(lo), int(hi)), key))
    elif key == 'struct':
        # independent old record id: item rows (l1_unit_id, l1_unit_row, l1_record_id); NEW columns looked up in the revised coverage
        if True:
            items = sorted(glob.glob(RP.R6 + 'struct-pack-s20261111/items/B/struct-pack-v1/*.parquet')); cov = OUT + 'struct-pack-s20261111/coverage-final-r2/ledger_rows.parquet'
        items = [f for f in items if 'l1_record_id' in pq.ParquetFile(f).schema_arrow.names]
        picks = d.execute(f"select l1_unit_id,l1_unit_row,l1_record_id from read_parquet({items!r}, union_by_name=true) where l1_record_id is not null using sample reservoir({N} rows) repeatable ({SEED})").fetchall()
        d.execute(f"create table cv as select unit_id, {'unit_row' if key == 'struct' else 'row_lo'} as row_lo, {'unit_row + 1' if key == 'struct' else 'row_hi'} as row_hi, catalog_unit_id, catalog_dataset, catalog_ordinal_lo, catalog_ordinal_hi, resolved_via from read_parquet('{cov}')")
        d.execute("create table pk(u varchar, r bigint, rid varchar)"); d.executemany("insert into pk values (?,?,?)", [list(p) for p in picks])
        rows = d.execute("select pk.u, pk.r, pk.rid, c.catalog_unit_id, c.catalog_dataset, c.catalog_ordinal_lo, c.catalog_ordinal_hi from pk left join cv c on c.unit_id=pk.u and pk.r>=c.row_lo and pk.r<c.row_hi and c.resolved_via='catalog'").fetchall()
        for u, r, rid, cu, cd, lo, hi in rows:
            if cu is None: samples.append((rid, None, None, None, key + ':item-not-covered-by-catalog-row')); continue
            samples.append((rid, cu, cd, r, key))      # catalog unit_id tables: unit row == v2 row
    elif key == 't922':
        for rid, uid, ds in d.execute(f"select * from (select record_id, catalog_unit_id, catalog_dataset from read_parquet('{OUT}t9-22-defn-text-20261112/pc/ledger/pcdesc.parquet') where resolved_via='catalog') using sample reservoir({N} rows) repeatable ({SEED})").fetchall():
            samples.append((rid, uid, ds, None, key))
    elif key in ('t914hold', 't914held'):
        rel = 'hold/held_all_splits.parquet' if key == 't914hold' else 'held_outcome/v4/*.parquet'
        for uid, ds, lo in from_out('t9-14-stitch-facets-20261112', rel): samples.append((None, uid, ds, int(lo), key))
    elif key == 'ppi':
        for f in sorted(glob.glob(OUT + 't9-16-facets-20261112/ledger/ppi_interface/*.parquet')):
            for rid, uid, ds, part, prow in d.execute(f"select * from (select record_id, catalog_unit_id, catalog_dataset, catalog_part, catalog_part_row from read_parquet('{f}') where resolved_via='catalog') using sample reservoir({N // 2} rows) repeatable ({SEED})").fetchall():
                samples.append((rid, uid, ds, None, key))
    else: raise SystemExit('unknown key ' + key)
    res = collections.Counter(); bad = []
    for rid_old, uid, ds, pos, tag in samples:
        res['n'] += 1
        if uid is None: res['not_covered'] += 1; bad.append((rid_old, tag)); continue
        try:
            u = U[uid]; v3 = u['v3_unit']
            if key == 'ppi':
                part_path, prow = rid_old.split('#')[0], int(rid_old.split('#')[1])
                tab = pq.read_table(part_path, columns=['record_id']) if 'record_id' in pq.ParquetFile(part_path).schema_arrow.names else None
                if tab is None: res['no_record_id_col'] += 1; continue
                rid_new = tab['record_id'][prow].as_py()
            elif pos is not None:
                rid_new = reader._record_ids_at(v3, [pos])[pos]
            else:
                rid_new = rid_old
            if rid_old is not None and pos is not None and key not in ('ppi',):
                res['rid_equal_old'] += int(rid_new == rid_old)
            lc = reader.locate(rid_new, ds)
            same = lc[0] == 'v3' and lc[1]['unit_id'] == uid
            canon = PK.get(v3, (None,))[0]
            res['locate_unit_equal'] += int(same)
            res['locate_unit_is_packed_into_canonical'] += int((not same) and lc[0] == 'v3' and canon is not None and lc[1]['v3_unit'] == canon)
            res['unit_ok'] += int(same or (lc[0] == 'v3' and canon is not None and lc[1]['v3_unit'] == canon))
            new = reader.read_record(rid_new, ds, unit=v3)
            old = reader.read_record(rid_old if rid_old is not None and key != 'ppi' else rid_new, ds)
            res['digest_equal'] += int(digest(new) == digest(old))
        except Exception as e:
            res['errors'] += 1; bad.append((rid_old, uid, pos, repr(e)[:160]))
    out = dict(check=key, catalog=CAT1, seed=SEED, **dict(res), first_problems=bad[:5])
    json.dump(out, open(RES + f'verify_readback.{key}.json', 'w'), indent=1, default=str); print(json.dumps(out, default=str))

def extent():
    """independent check of the hash-prefix mapping: sum of the ledger's row ranges over the v2 parts of a unit == the catalog unit's records."""
    d = RP.duck(); out = {}
    for name, g, lo, hi in (('A', OUT + 'a-20261111-r1/coverage-final-r5/*/*.parquet', 'row_lo', 'row_hi'), ('pmc-oa', OUT + 't9-09-pmc-oa-20261111/coverage/*.parquet', 'row_lo', 'row_hi')):
        d.execute(f"create or replace table e as select catalog_unit_id, sum({hi}-{lo}) ext from read_parquet('{g}') where resolved_via='catalog' and catalog_n_units=1 group by 1")
        d.execute(f"create or replace table uu as select unit_id, records from read_parquet('{CAT1}/units.parquet')")
        r = d.execute("select count(*), sum((e.ext=uu.records)::int), sum((e.ext<uu.records)::int), sum((e.ext>uu.records)::int) from e join uu on uu.unit_id=e.catalog_unit_id").fetchone()
        out[name] = dict(units=r[0], extent_equals_catalog_records=r[1], extent_less=r[2], extent_more=r[3])
    json.dump(out, open(RES + 'verify_extent.json', 'w'), indent=1); print(out)

if __name__ == '__main__':
    {'counts': counts, 'c2': c2, 'extent': extent}.get(sys.argv[1], lambda: readback(sys.argv[2]))()
