import duckdb, json, re, sys
O = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-16-facets-20261112"
con = duckdb.connect(); con.execute("PRAGMA threads=8")
PAT = [r"(?i)BEGIN [A-Z ]*PRIVATE KEY", r"(?i)\b(password|passwd|pwd|secret|api[_-]?key|token)\s*[=:]\s*\S", r"\bAKIA[0-9A-Z]{16}\b", r"(?i)bearer\s+[A-Za-z0-9+/=_-]{40,}", r"(?i)postgres(ql)?://\S+:\S+@"]
ctl = ["-----BEGIN RSA PRIVATE KEY-----", "x password=abc", "AKIAABCDEFGHIJKLMNOP", "Authorization: Bearer " + "A" * 48, "postgres://u:p@h/db"]
R = {"pos_control_each_pattern_matches": [int(any(re.search(p, c) for c in ctl)) for p in PAT]}
for k in ("ppi_interface", "plinder_system"):
    R[k] = {"rows": con.execute("SELECT count(*) FROM read_parquet('%s/seg/%s/*.parquet')" % (O, k)).fetchone()[0], "hits_by_pattern": [con.execute("SELECT count(*) FROM read_parquet('%s/seg/%s/*.parquet') WHERE regexp_matches(append_text, ?)" % (O, k), [p]).fetchone()[0] for p in PAT],
            "nonprintable_rows": con.execute(r"SELECT count(*) FROM read_parquet('%s/seg/%s/*.parquet') WHERE regexp_matches(append_text, '[^\x20-\x7e\n]')" % (O, k)).fetchone()[0],
            "bytes": con.execute("SELECT sum(n_bytes), avg(n_bytes), max(n_bytes) FROM read_parquet('%s/seg/%s/*.parquet')" % (O, k)).fetchone()}
json.dump(R, open(sys.argv[1], "w"), indent=1, default=str); print(R)
