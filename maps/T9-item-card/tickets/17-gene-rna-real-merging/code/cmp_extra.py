#!/usr/bin/env python3
"""T9-17: rebuild comparisons not covered by compare17.py: coverage-t917 vs coverage-t917-frb (ledger17.py --tag frb --name coverage-t917-frb), stats-f vs stats-frb (all fields except seconds),
and the gene patch lists (changed genes, deductions) derived from gf and from gfrb.  usage: cmp_extra.py OUT RESULT.json"""
import glob, json, sys
import duckdb
out, res = sys.argv[1:3]
O7 = '/nas/nas6/users/wzc/datasets/training-items-v1/t9-07-gene-rna-20261111'
con = duckdb.connect(); con.execute("PRAGMA threads=8; PRAGMA memory_limit='40GB'"); q = lambda s: con.execute(s).fetchone()[0]
R = {}
a, b = "read_parquet('%s/coverage-t917/ledger.parquet')" % out, "read_parquet('%s/coverage-t917-frb/ledger.parquet')" % out
R['coverage_ledger'] = {'rows_a': q("select count(*) from %s" % a), 'rows_b': q("select count(*) from %s" % b), 'a_minus_b': q("select count(*) from (select * from %s except select * from %s)" % (a, b)), 'b_minus_a': q("select count(*) from (select * from %s except select * from %s)" % (b, a))}
R['coverage_summary_equal'] = json.load(open(out + '/coverage-t917/summary.json')) == json.load(open(out + '/coverage-t917-frb/summary.json'))
diff = []; n = 0
for f in sorted(glob.glob(out + '/stats-f/b*.json')):
    x = json.load(open(f)); y = json.load(open(f.replace('stats-f', 'stats-frb'))); x.pop('seconds'); y.pop('seconds'); n += 1
    if x != y: diff.append(f.split('/')[-1])
R['stats_files_compared'] = n; R['stats_files_different_ignoring_seconds'] = diff[:10]; R['stats_files_different_count'] = len(diff)
g = {}
for t in ('gf', 'gfrb'):
    items = "read_parquet('%s/items-%s/B/gene-pack-v3/part-0.parquet')" % (out, t)
    base = "(select item_id, content_sha256 from read_parquet('%s/items-main/B/gene-pack-v1/part-0.parquet') where item_id not in (select item_id from read_parquet('%s/items-patch/B/gene-pack-v1/part-0.parquet')) union all select item_id, content_sha256 from read_parquet('%s/items-patch/B/gene-pack-v1/part-0.parquet'))" % (O7, O7, O7)
    con.execute("create temp table chg_%s as select a.item_id, a.content_sha256 s3, b.content_sha256 s0 from %s a join %s b using(item_id) where a.content_sha256 <> b.content_sha256" % (t, items, base))
    con.execute("create temp table ded_%s as select distinct item_id from read_parquet('%s/events-%s/gene-pack.parquet') where result='HIT_EXACT' and channel not like 'seq_sha%%'" % (t, out, t))
R['gene_changed_list'] = {'rows_gf': q("select count(*) from chg_gf"), 'rows_gfrb': q("select count(*) from chg_gfrb"), 'diff': q("select count(*) from (select * from chg_gf except select * from chg_gfrb)") + q("select count(*) from (select * from chg_gfrb except select * from chg_gf)")}
R['gene_deduction_list'] = {'rows_gf': q("select count(*) from ded_gf"), 'rows_gfrb': q("select count(*) from ded_gfrb"), 'diff': q("select count(*) from (select * from ded_gf except select * from ded_gfrb)") + q("select count(*) from (select * from ded_gfrb except select * from ded_gf)")}
json.dump(R, open(res, 'w'), indent=1); print(json.dumps(R, indent=1))
