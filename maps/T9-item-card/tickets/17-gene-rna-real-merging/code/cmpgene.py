import duckdb, json, sys
out, A, B, res = sys.argv[1:5]
con = duckdb.connect(); con.execute("PRAGMA memory_limit='40GB'; PRAGMA threads=4")
R = {}
for name, pa_, pb_ in (('gene_items', 'items-%s/B/gene-pack-v3/part-0.parquet', None), ('gene_facets', 'facets-%s/B/gene-pack-v3/part-0.parquet', None)):
    a = "read_parquet('%s/%s')" % (out, pa_ % A); b = "read_parquet('%s/%s')" % (out, pa_ % B)
    R[name] = {'rows_a': con.execute("select count(*) from %s" % a).fetchone()[0], 'rows_b': con.execute("select count(*) from %s" % b).fetchone()[0],
               'a_minus_b': con.execute("select count(*) from (select * from %s except select * from %s)" % (a, b)).fetchone()[0], 'b_minus_a': con.execute("select count(*) from (select * from %s except select * from %s)" % (b, a)).fetchone()[0]}
json.dump(R, open(res, 'w'), indent=1); print(json.dumps(R, indent=1))
