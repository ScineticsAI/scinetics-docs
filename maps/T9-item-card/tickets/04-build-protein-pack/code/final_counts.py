#!/usr/bin/env python3
"""T9-04: corrected per-kind cap counts, coverage ledger reconciliation, on-disk sizes. usage: final_counts.py BUILD RESULTS THREADS MEM"""
import json, os, subprocess, sys
import duckdb
build, res, th, mem = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
con = duckdb.connect(); con.execute("PRAGMA threads=%d; PRAGMA memory_limit='%dGB'; PRAGMA temp_directory='%s/.duck-tmp-fc'" % (th, mem, build))
I = "read_parquet('%s/items/B/prot-pack-v1/*.parquet')" % build
caps = dict(location=8, feature=64, go=64, domain=32, literature=20, crossref=48, structure=16, reaction=16)
out = {}
rows = {}
for k, c in caps.items():
    t = "CAST(json_extract(facets_total_by_kind,'$.%s') AS INT)" % k
    r = con.execute("SELECT count(*) FILTER (WHERE %s IS NOT NULL), count(*) FILTER (WHERE %s > %d), max(%s), sum(%s), sum(CAST(json_extract(facets_kept_by_kind,'$.%s') AS INT)) FROM %s" % (t, t, c, t, t, k, I)).fetchone()
    rows[k] = dict(cap=c, items_with_kind=r[0], items_over_cap=r[1], max_candidates=r[2], candidates_total=r[3], kept_total=r[4])
out['kind_caps'] = rows
out['kept_exceeds_cap'] = con.execute("""SELECT count(*) FROM %s WHERE %s""" % (I, ' OR '.join(
    "CAST(json_extract(facets_kept_by_kind,'$.%s') AS INT) > %d" % (k, c) for k, c in caps.items()))).fetchone()[0]
out['truncated_items_by_dataset'] = con.execute("SELECT l1_dataset, count(*) FILTER (WHERE facets_truncated), count(*) FROM %s GROUP BY 1" % I).fetchall()
C = "read_parquet('%s/coverage/*.parquet')" % build
out['coverage'] = con.execute("SELECT l1_dataset, disposition, reason, sum(row_hi-row_lo+1) FROM %s GROUP BY 1,2,3 ORDER BY 1,2,3" % C).fetchall()
out['coverage_total'] = con.execute("SELECT sum(row_hi-row_lo+1) FROM %s" % C).fetchone()[0]
def du(p):
    return int(subprocess.check_output(['du', '-sb', p]).split()[0])
out['disk_bytes'] = {d: du(build + '/' + d) for d in ('items', 'facets', 'coverage', 'stats')}
out['rows_item_tables'] = con.execute("SELECT count(*) FROM %s" % I).fetchone()[0]
out['rows_facet_tables'] = con.execute("SELECT count(*), count(DISTINCT item_id) FROM read_parquet('%s/facets/B/prot-pack-v1/*.parquet')" % build).fetchone()
out['facet_states'] = con.execute("SELECT state, count(*) FROM read_parquet('%s/facets/B/prot-pack-v1/*.parquet') GROUP BY 1" % build).fetchall()
out['facet_kinds_swiss'] = con.execute("SELECT facet_kind, count(*) FROM read_parquet('%s/facets/B/prot-pack-v1/uniprot-swiss-prot*.parquet') WHERE state='rendered' GROUP BY 1 ORDER BY 2 DESC" % build).fetchall()
json.dump(out, open(res + '/final_counts.json', 'w'), indent=1, default=str)
print(json.dumps(out, default=str)[:3500])
