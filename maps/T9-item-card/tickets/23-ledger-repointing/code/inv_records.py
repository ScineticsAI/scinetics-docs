"""T9-23 step 1g: records named by each pack's final coverage ledger, split by whether the dataset has any unit in the live-link catalog
(units.dataset) and whether the unit/key itself is registered.  Full scan of coverage tables.  out: results/records_by_dataset.csv"""
import duckdb, csv, sys
R6 = '/nas/nas6/users/wzc/datasets/training-items-v1/'; R3 = '/nas/nas3/users/wzc/datasets/training-items-v1/'
LIVE = '/nas/nas3/users/wzc/datasets/_catalog/l1-v3'
SPEC = [('A-text', R6 + 'a-20261111-r1/coverage-final/*/*.parquet', 'l1_dataset', 'row_hi-row_lo'),
 ('prot-pack', R3 + 'prot-pack-s20261111/coverage-final/ledger.parquet', 'l1_dataset', 'row_hi-row_lo'),
 ('t9-05-cpd', R3 + 't9-05-cpd-20261111/coverage/coverage-final.parquet', 'l1_dataset', 'row_hi-row_lo'),
 ('struct-pack', R6 + 'struct-pack-s20261111/coverage-final/ledger.parquet', 'l1_dataset', 'row_hi-row_lo'),
 ('t9-07', R6 + 't9-07-gene-rna-20261111/coverage-final/ledger.parquet', 'l1_dataset', 'row_hi-row_lo'),
 ('t9-09-zinc20', R6 + 't9-09-zinc20-20261111/coverage/t*.parquet', "'zinc20-2d'", 'row_hi-row_lo'),
 ('t9-09-pmc-oa', R6 + 't9-09-pmc-oa-20261111/coverage/*.parquet', "'pmc-oa-xml-txt-partial'", 'row_hi-row_lo'),
 ('t9-11', R6 + 't9-11-small-20261111/coverage/coverage-v2.parquet', 'l1_dataset', 'n_records'),
 ('t9-12', R6 + 't9-12-cell-agg-20261112/coverage/coverage-v3.parquet', 'l1_dataset', 'records'),
 ('t9-17', R6 + 't9-17-gene-rna-merge-20261112/coverage-t917/*.parquet', 'l1_dataset', 'row_hi-row_lo')]
con = duckdb.connect(); con.execute('set threads=1')
con.execute(f"create table ud as select dataset, count(*) n_units, sum(records) rec from read_parquet('{LIVE}/units.parquet') group by 1")
w = csv.writer(open(sys.argv[1], 'w')); w.writerow(['pack', 'l1_dataset', 'coverage_rows', 'records_named', 'dataset_has_units_in_live_catalog', 'live_units_of_dataset'])
for pack, g, d, e in SPEC:
    for r in con.execute(f"select {d} ds, count(*), sum({e}), coalesce(max(ud.n_units),0) from read_parquet('{g}', union_by_name=true) c left join ud on ud.dataset={d} group by 1 order by 3 desc").fetchall():
        w.writerow([pack, r[0], r[1], r[2], r[3] > 0, r[3]])
