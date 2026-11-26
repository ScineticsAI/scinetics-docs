"""T9-23 step 1d: the exact set of L1 units each pack's final coverage ledger names (full scan of the coverage tables, not a sample),
mapped to the live-link catalog (units.unit_id, v2_unit basename hash, members.key) and to the v2 catalog (key -> output, exists?).
out: results/units_full.csv.  read-only, duckdb threads=1."""
import duckdb, csv, os, sys, collections
R6 = '/nas/nas6/users/wzc/datasets/training-items-v1/'; R3 = '/nas/nas3/users/wzc/datasets/training-items-v1/'
LIVE = '/nas/nas3/users/wzc/datasets/_catalog/l1-v3'; C2 = '/nas/nas3/users/wzc/datasets/_catalog-v3-candidate2-20261112'
V2 = '/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/'
SPEC = [  # pack, table, glob, dataset expr, id col, id kind
 ('A-text', 'coverage-final', R6 + 'a-20261111-r1/coverage-final/*/*.parquet', 'l1_dataset', 'unit_id', 'hex16'),
 ('prot-pack', 'coverage-final', R3 + 'prot-pack-s20261111/coverage-final/ledger.parquet', 'l1_dataset', 'unit', 'input-name'),
 ('t9-05-cpd', 'coverage-final', R3 + 't9-05-cpd-20261111/coverage/coverage-final.parquet', 'l1_dataset', 'unit_id', 'hex16'),
 ('struct-pack', 'coverage-final', R6 + 'struct-pack-s20261111/coverage-final/ledger.parquet', 'l1_dataset', 'unit_id', 'hex16'),
 ('t9-07', 'coverage-final', R6 + 't9-07-gene-rna-20261111/coverage-final/ledger.parquet', 'l1_dataset', 'unit_key', 'key'),
 ('t9-09-zinc20', 'coverage', R6 + 't9-09-zinc20-20261111/coverage/t*.parquet', "'zinc20-2d'", 'unit', 'hex16'),
 ('t9-09-pmc-oa', 'coverage', R6 + 't9-09-pmc-oa-20261111/coverage/*.parquet', "'pmc-oa-xml-txt-partial'", 'unit', 'hex16'),
 ('t9-11', 'coverage-v2', R6 + 't9-11-small-20261111/coverage/coverage-v2.parquet', 'l1_dataset', 'l1_key', 'key'),
 ('t9-12', 'coverage-v3', R6 + 't9-12-cell-agg-20261112/coverage/coverage-v3.parquet', 'l1_dataset', 'unit_id', 'key'),
 ('t9-17', 'coverage-t917', R6 + 't9-17-gene-rna-merge-20261112/coverage-t917/*.parquet', 'l1_dataset', 'unit_key', 'key'),
]
con = duckdb.connect(); con.execute('set threads=1')
con.execute(f"create table um as select unit_id, dataset, regexp_extract(v2_unit,'input-([0-9a-f]+)',1) h, v2_unit from read_parquet('{LIVE}/units.parquet')")
con.execute(f"create table um2 as select unit_id, dataset, regexp_extract(v2_unit,'input-([0-9a-f]+)',1) h from read_parquet('{C2}/units.parquet')")
con.execute(f"create table mk as select distinct key, dataset from read_parquet('{LIVE}/members.parquet')")
con.execute(f"create table v2c as select key, dataset, output from read_parquet('{V2}*.parquet', union_by_name=true, filename=true) where filename not like '%source-aliases%'")
out = []
for pack, tab, g, dexpr, col, kind in SPEC:
    con.execute(f"create or replace table cu as select distinct {dexpr} ds, {col} id from read_parquet('{g}', union_by_name=true)")
    n = con.execute('select count(*) from cu').fetchone()[0]
    if kind == 'hex16':
        q = """select count(*), sum((select count(*)>0 from um u where u.unit_id=cu.id)::int),
                 sum((select count(*)>0 from um u where u.unit_id=cu.id and u.dataset=cu.ds)::int),
                 sum((select count(*)>0 from um u where u.dataset=cu.ds and starts_with(u.h, cu.id))::int),
                 sum((select count(*)>0 from um2 u where u.unit_id=cu.id)::int), 0, 0 from cu"""
    elif kind == 'input-name':
        q = """select count(*), 0, 0, sum((select count(*)>0 from um u where u.dataset=cu.ds and cu.id like 'input-'||u.h||'%')::int), 0, 0, 0 from cu"""
    else:
        q = """select count(*), sum((select count(*)>0 from mk m where m.key=cu.id)::int), sum((select count(*)>0 from mk m where m.key=cu.id and m.dataset=cu.ds)::int), 0, 0,
                 sum((select count(*)>0 from v2c v where v.key=cu.id)::int), sum((select count(*)>0 from v2c v where v.key=cu.id and v.dataset=cu.ds)::int) from cu"""
    r = con.execute(q).fetchone()
    ds = con.execute('select count(distinct ds) from cu').fetchone()[0]
    out.append((pack, tab, col, kind, ds) + tuple(r))
    print(out[-1], flush=True)
w = csv.writer(open(sys.argv[1], 'w'))
w.writerow('pack table id_col id_kind n_datasets n_distinct_units live_unit_id_eq live_unit_id_eq_and_dataset live_v2_input_hash_prefix_and_dataset c2_unit_id_eq live_or_c2_members_key_eq(key kind) v2cat_key_eq v2cat_key_and_dataset'.split())
for r in out: w.writerow(r)
