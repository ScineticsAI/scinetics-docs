#!/usr/bin/env python3
"""T9-10: term ids used by candidate rows (GO ids from GAF candidates, Pfam ids from region candidates) -> OUT/lookups_used.json. usage: used_sets.py THREADS MEM_GB"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duckdb
import common as C
con = duckdb.connect(); con.execute("PRAGMA threads=%s; PRAGMA memory_limit='%sGB'; PRAGMA temp_directory='%s/.duck-tmp'" % (sys.argv[1], sys.argv[2], C.OUT))
go = [r[0] for r in con.execute("SELECT DISTINCT go FROM read_parquet('%s/cand/go/b*/g*.parquet')" % C.OUT).fetchall()]
pf = [r[0] for r in con.execute("SELECT DISTINCT pf FROM read_parquet('%s/cand/pfam/b*/g*.parquet')" % C.OUT).fetchall()]
tmp = C.OUT + "/lookups_used.json.tmp"; json.dump(dict(go=sorted(go), pf=sorted(pf)), open(tmp, "w")); os.replace(tmp, C.OUT + "/lookups_used.json")
print(len(go), len(pf))
