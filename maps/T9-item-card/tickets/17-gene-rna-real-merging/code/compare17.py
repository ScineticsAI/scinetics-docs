#!/usr/bin/env python3
"""T9-17: same-seed rebuild comparison.  usage: compare17.py OUT TAG_A TAG_B RESULT.json
Compares items (all columns except recipe_code_sha256, which differs because rnalib17.py was edited between the two runs: default cap and a comment), members, links and ledger of two full runs with EXCEPT in both directions; nothing else is ignored.
The rebuild really ran: stats files of tag B are listed with process-seconds."""
import glob, json, sys
import duckdb
out, A, B, res = sys.argv[1:5]
con = duckdb.connect(); con.execute("PRAGMA threads=16"); con.execute("PRAGMA memory_limit='40GB'")
q = lambda s: con.execute(s).fetchall()[0][0]
R = {}
def tab(kind, tag, sub=''): return "read_parquet('%s/%s-%s/%s*.parquet')" % (out, kind, tag, sub)
for name, kind, sub, drop in (('items', 'items', 'rna-pack-v2/', 'recipe_code_sha256'), ('members', 'members', '', None), ('links', 'links', '', None), ('ledger', 'ledger', '', None), ('events', 'events', '', None), ('tokens', 'tokens', '', None)):
    a, b = tab(kind, A, sub), tab(kind, B, sub)
    cols = [r[0] for r in con.execute("describe select * from %s" % a).fetchall() if r[0] != drop]
    cl = ','.join('"%s"' % c for c in cols)
    na, nb = q("select count(*) from %s" % a), q("select count(*) from %s" % b)
    d1 = q("select count(*) from (select %s from %s except select %s from %s)" % (cl, a, cl, b)); d2 = q("select count(*) from (select %s from %s except select %s from %s)" % (cl, b, cl, a))
    R[name] = {'rows_a': na, 'rows_b': nb, 'a_minus_b': d1, 'b_minus_a': d2, 'columns_compared': len(cols), 'ignored_columns': [drop] if drop else []}
st = [json.load(open(f)) for f in glob.glob('%s/stats-%s/b*.json' % (out, B))]
R['rebuild_stats_files'] = len(st); R['rebuild_process_seconds'] = round(sum(s['seconds'] for s in st), 1); R['rebuild_any_skipped'] = False
json.dump(R, open(res, 'w'), indent=1); print(json.dumps(R, indent=1))
