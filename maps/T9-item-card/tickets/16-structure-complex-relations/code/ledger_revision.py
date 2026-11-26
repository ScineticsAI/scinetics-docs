"""Ledger revision r2 for the nested bands: one state per source record over base band + extra bands (the bands partition the records by hash residue, so at most one ledger has a state other than 5 (not in this band)
for a record; 9 = bad record in all). usage: ledger_revision.py DS OUTJSON BASE_LEDGER_DIR BAND_LEDGER_DIR...  Output: JSON at OUTJSON; parquet in <bands dir>/ledger_rev2-<DS>/."""
import duckdb, json, os, sys
ds, oj, base, bands = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
con = duckdb.connect(); con.execute("PRAGMA threads=16; PRAGMA memory_limit='80GB'")
srcs = [base] + bands
sel = " UNION ALL ".join("SELECT unit_id, unit_row, state, %d band FROM read_parquet('%s/*.parquet')" % (i, d) for i, d in enumerate(srcs))
con.execute("CREATE VIEW u AS " + sel)
n0 = con.execute("SELECT count(*) FROM read_parquet('%s/*.parquet')" % base).fetchone()[0]
outp = os.path.dirname(os.path.dirname(bands[0])) + "/ledger_rev2-" + ds; os.makedirs(outp, exist_ok=True)
con.execute("""COPY (SELECT unit_id, unit_row, coalesce(min(state) FILTER (WHERE state <> 5), 5)::TINYINT state, count(*) FILTER (WHERE state <> 5) n_nonbase FROM u GROUP BY unit_id, unit_row)
   TO '%s' (FORMAT PARQUET, COMPRESSION ZSTD, PER_THREAD_OUTPUT)""" % outp)
R = {"dataset": ds, "ledgers": srcs, "rows_base": n0}
R["rows_rev2"] = con.execute("SELECT count(*) FROM read_parquet('%s/*.parquet')" % outp).fetchone()[0]
R["states_rev2"] = dict(con.execute("SELECT state, count(*) FROM read_parquet('%s/*.parquet') GROUP BY 1 ORDER BY 1" % outp).fetchall())
R["records_with_two_nonbase_states"] = con.execute("SELECT count(*) FROM read_parquet('%s/*.parquet') WHERE n_nonbase > 1" % outp).fetchone()[0]
R["difference_vs_base_rows"] = R["rows_rev2"] - n0
json.dump(R, open(oj, "w"), indent=1); print(R)
