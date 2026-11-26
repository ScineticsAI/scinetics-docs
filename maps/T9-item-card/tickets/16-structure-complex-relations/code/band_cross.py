"""Item/record overlap between all pairs of pubchem-3d bands (base + 3 bands) and the union size. usage: band_cross.py OUTJSON DIR..."""
import duckdb, json, sys, itertools
oj, dirs = sys.argv[1], sys.argv[2:]
con = duckdb.connect(); con.execute("PRAGMA threads=8; PRAGMA memory_limit='50GB'")
for i, d in enumerate(dirs):
    con.execute("CREATE TABLE b%d AS SELECT item_id, src_record_id FROM read_parquet('%s/*.parquet', union_by_name=true) WHERE append_text IS NOT NULL" % (i, d))
R = {"dirs": dirs, "rows": [con.execute("SELECT count(*) FROM b%d" % i).fetchone()[0] for i in range(len(dirs))]}
R["pair_item_overlap"] = {"%d-%d" % (i, j): con.execute("SELECT count(*) FROM b%d SEMI JOIN b%d USING (item_id)" % (i, j)).fetchone()[0] for i, j in itertools.combinations(range(len(dirs)), 2)}
R["union_items"] = con.execute("SELECT count(*) FROM (%s)" % " UNION ".join("SELECT item_id FROM b%d" % i for i in range(len(dirs)))).fetchone()[0]
R["sum_rows"] = sum(R["rows"]); json.dump(R, open(oj, "w"), indent=1); print(R)
