"""T9-23 pass-1 fix verification: (1) ORDINAL-level readback, (2) v2-bytes comparison.  Read-only, single thread, explicit catalog dir.
usage: verify_ordinal.py ordinal <t922|struct|t905|t914hold|t914held>   |   verify_ordinal.py v2bytes <A|pmc|struct> [n]
ordinal: the record found at (catalog_unit_id, catalog_ordinal_lo) of the NEW columns must be the record the OLD key names
         (t922: the ledger's record_id; struct: the item's l1_record_id; t905/t914: source_record_id == cid of the independent anchor/hold row).
v2bytes: the record read straight from the v2 unit by the old locator (v2 catalog output + v2 index, reader.V2Reader) equals the record read
         through the NEW columns (catalog unit + row), field by field on the common fields."""
import os, sys, json, glob, re, random, collections
HERE = os.path.dirname(os.path.abspath(__file__)); RES = HERE + '/../results/'
CAT1 = '/nas/nas3/users/wzc/datasets/_catalog-v3-candidate-20261112'
os.environ['L1_V3_CATALOG'] = CAT1
sys.path.insert(0, HERE); sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3'); sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data')
import pyarrow as pa, pyarrow.parquet as pq
pa.set_cpu_count(1); pa.set_io_thread_count(1)
import repoint as RP, reader
OUT = RP.OUT; SEED = 20261112; U = reader.units_by_id()
d = RP.duck()

def ordinal(key, N=700):
    res = collections.Counter(); bad = []
    def check(uid, lo, want_rid=None, want_cid=None, tag=''):
        res['n'] += 1
        if uid is None or lo is None: res['no_new_columns'] += 1; bad.append(tag); return
        v3 = U[uid]['v3_unit']; ds = U[uid]['dataset']
        rid = reader._record_ids_at(v3, [int(lo)])[int(lo)]
        rec = reader.read_record(rid, ds, unit=v3)
        if want_rid is not None: res['record_at_ordinal_equals_old_key'] += int(rid == want_rid and rec['record_id'] == want_rid)
        if want_cid is not None: res['record_at_ordinal_has_old_cid'] += int(str(rec.get('source_record_id')) == str(want_cid))
        if (want_rid is not None and rid != want_rid) or (want_cid is not None and str(rec.get('source_record_id')) != str(want_cid)): bad.append((tag, uid, lo, rid))
    q = lambda sql: d.execute(sql).fetchall()
    if key == 't922':
        for rid, uid, lo in q(f"select * from (select record_id, catalog_unit_id, catalog_ordinal_lo from '{OUT}t9-22-defn-text-20261112/pc/ledger/pcdesc.parquet') using sample reservoir({N} rows) repeatable ({SEED})"):
            check(uid, lo, want_rid=rid, tag=rid)
    elif key == 'struct':
        items = [f for f in sorted(glob.glob(RP.R6 + 'struct-pack-s20261111/items/B/struct-pack-v1/*.parquet')) if 'l1_record_id' in pq.ParquetFile(f).schema_arrow.names]
        picks = q(f"select * from (select l1_unit_id,l1_unit_row,l1_record_id from read_parquet({items!r}, union_by_name=true) where l1_record_id is not null) using sample reservoir({N} rows) repeatable ({SEED})")
        d.execute(f"create or replace table lr as select unit_id, unit_row, catalog_unit_id, catalog_ordinal_lo from '{OUT}struct-pack-s20261111/coverage-final-r2/ledger_rows.parquet'")
        d.execute(f"create or replace table lg as select unit_id, row_lo, row_hi, catalog_unit_id, catalog_ordinal_lo, catalog_ordinal_hi from '{OUT}struct-pack-s20261111/coverage-final-r2/ledger.parquet'")
        for u, r, rid in picks:
            x = q(f"select catalog_unit_id, catalog_ordinal_lo from lr where unit_id='{u}' and unit_row={r}")
            if not x: res['n'] += 1; res['item_not_in_ledger_rows'] += 1; continue
            check(x[0][0], x[0][1], want_rid=rid, tag=rid)
            g = q(f"select catalog_ordinal_lo, catalog_ordinal_hi from lg where unit_id='{u}' and row_lo<={r} and {r}<row_hi")
            res['ranges_ledger_covers_item'] += int(bool(g)); res['ranges_ledger_ordinal_range_contains_row'] += int(any(a <= r < b for a, b in g))
    elif key == 't905':
        files = sorted(glob.glob(RP.R3 + 't9-05-cpd-20261111/anchor_index/*.parquet'))
        picks = q(f"select * from (select unit_id, unit_row, cid from read_parquet({files!r})) using sample reservoir({N} rows) repeatable ({SEED})")
        d.execute(f"create or replace table cv as select unit_id, row_lo, row_hi, catalog_unit_id, catalog_ordinal_lo, catalog_ordinal_hi from '{OUT}t9-05-cpd-20261111/coverage/coverage-final.parquet' where resolved_via='catalog'")
        for u, r, cid in picks:
            x = q(f"select catalog_unit_id, catalog_ordinal_lo, catalog_ordinal_hi from cv where unit_id='{u}' and row_lo<={r} and {r}<row_hi")
            if not x: res['n'] += 1; res['anchor_row_not_in_coverage'] += 1; continue
            res['range_contains_row'] += int(x[0][1] <= r < x[0][2])
            check(x[0][0], r, want_cid=cid, tag=(u, r))        # ordinal used = the anchor row, inside the NEW range columns
    elif key == 't914hold':
        for cid, uid, lo in q(f"select * from (select cid, catalog_unit_id, catalog_ordinal_lo from '{OUT}t9-14-stitch-facets-20261112/hold/held_all_splits.parquet') using sample reservoir({N} rows) repeatable ({SEED})"):
            check(uid, lo, want_cid=cid, tag=cid)
    elif key == 't914held':
        for item, uid, lo in q(f"select item_id, catalog_unit_id, catalog_ordinal_lo from '{OUT}t9-14-stitch-facets-20261112/held_outcome/v4/*.parquet'"):
            check(uid, lo, want_cid=item.split(':')[-1], tag=item)
    out = dict(check=key, kind='ordinal', catalog=CAT1, seed=SEED, **dict(res), first_problems=bad[:5])
    json.dump(out, open(RES + f'verify_ordinal.{key}.json', 'w'), indent=1, default=str); print(json.dumps(out, default=str))

def same(v2, v3):
    ks = [k for k in v2 if not k.startswith('_') and k != 'schema_version' and k in v3 and not (k == 'raw_record' and v2[k] is None)]    # schema_version differs by design (l1-v2 vs l1-v3)
    return ks, [k for k in ks if v2[k] != v3[k]]

def v2bytes(key, N=300):
    res = collections.Counter(); bad = []
    V2 = reader.V2Reader(); q = lambda sql: d.execute(sql).fetchall()
    if key == 'A':
        files = sorted(glob.glob(RP.R6 + 'a-20261111-r1/items/*/*.parquet'))
        picks = q(f"select * from (select l1_dataset,l1_record_id,l1_part,l1_row from read_parquet({files!r})) using sample reservoir({N * 3} rows) repeatable ({SEED})")
    elif key == 'pmc':
        files = sorted(glob.glob(RP.R6 + 't9-09-pmc-oa-20261111/items/*.parquet'))
        picks = q(f"select * from (select l1_dataset,l1_record_id,l1_part,l1_row from read_parquet({files!r})) using sample reservoir({N * 3} rows) repeatable ({SEED})")
        d.execute(f"create or replace table pc as select * from read_parquet('{OUT}t9-09-pmc-oa-20261111/coverage/*.parquet')")
    else:
        files = [f for f in sorted(glob.glob(RP.R6 + 'struct-pack-s20261111/items/B/struct-pack-v1/*.parquet')) if 'l1_record_id' in pq.ParquetFile(f).schema_arrow.names]
        picks = [('wwpdb-mmcif', rid, None, r, u) for (u, r, rid) in q(f"select * from (select l1_unit_id,l1_unit_row,l1_record_id from read_parquet({files!r}, union_by_name=true)) using sample reservoir({N * 3} rows) repeatable ({SEED})")]
        d.execute(f"create or replace table lr as select unit_id, unit_row, catalog_unit_id, catalog_ordinal_lo from '{OUT}struct-pack-s20261111/coverage-final-r2/ledger_rows.parquet'")
    done = 0; cmpkeys = 0
    for pk in picks:
        ds, rid, part, row = pk[:4]; unit0 = pk[4] if len(pk) > 4 else None
        if done >= N: break
        key_ = rid.split(':')[0]
        outs = sorted({r['output'] for r in reader.v2_catalog_rows(key_, ds)})
        if len(outs) != 1: res['skip_v2_catalog_outputs_not_1'] += 1; continue
        o = outs[0]
        try: v2 = V2.row(o, rid)
        except Exception as e: res['skip_v2_read_error'] += 1; bad.append((rid, repr(e)[:100])); continue
        if key == 'struct':
            x = q(f"select catalog_unit_id, catalog_ordinal_lo from lr where unit_row={row} and unit_id='{unit0}'")
            if not x: res['skip_no_ledger_row'] += 1; continue
            uid, pos = x[0]; v3 = U[uid]['v3_unit']
            rid_at = reader._record_ids_at(v3, [int(pos)])[int(pos)]
        else:
            h = re.search(r'input-([0-9a-f]+)', o); h16 = h.group(1)[:16] if h else None
            if key == 'A':
                f = OUT + f'a-20261111-r1/coverage-final-r5/{ds}/{h16}.parquet'
                x = q(f"select catalog_unit_id from '{f}' where l1_part={part} and row_lo<={row} and {row}<row_hi and resolved_via='catalog'") if os.path.exists(f) else []
            else:
                x = q(f"select catalog_unit_id from pc where unit='{h16}' and part={part} and row_lo<={row} and {row}<row_hi and resolved_via='catalog'")
            if not x: res['skip_ledger_row_fallback_or_missing'] += 1; continue
            uid = x[0][0]; v3 = U[uid]['v3_unit']; rid_at = rid
        try: v3r = reader.read_record(rid_at, U[uid]['dataset'], unit=v3)
        except Exception as e: res['v3_read_error'] += 1; bad.append((rid, repr(e)[:100])); continue
        ks, diff = same(v2, v3r)
        done += 1; res['compared'] += 1; cmpkeys += len(ks); res['record_id_equal'] += int(rid_at == rid)
        res['all_common_fields_equal'] += int(not diff and len(ks) >= 5)
        for k in diff: res['field_differs:' + k] += 1
    out = dict(check='v2bytes-' + key, kind='v2bytes', catalog=CAT1, seed=SEED, avg_common_fields=(cmpkeys / done if done else 0), **dict(res), first_problems=bad[:5])
    json.dump(out, open(RES + f'verify_v2bytes.{key}.json', 'w'), indent=1, default=str); print(json.dumps(out, default=str))

if __name__ == '__main__':
    if sys.argv[1] == 'ordinal': ordinal(sys.argv[2])
    else: v2bytes(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 300)
