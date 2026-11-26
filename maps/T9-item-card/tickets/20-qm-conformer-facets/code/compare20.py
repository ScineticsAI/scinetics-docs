"""Compare a fresh same-seed rebuild with the build: ledger rows and segment rows (item_id, base/append sha, record, split, n_*), both directions. usage: compare20.py OUT OUT2 WORK WORK2 OUTJSON"""
import duckdb, json, sys, glob, os
out, out2, w, w2, oj = sys.argv[1:6]
con = duckdb.connect(); con.execute("PRAGMA threads=8; PRAGMA memory_limit='60GB'"); R = {}
def rp(d): return "read_parquet('%s', union_by_name=true)" % d
for s in ("pcqm4mv2", "lbdd", "spice"):
    q = lambda a, b: con.execute("SELECT count(*) FROM (SELECT * FROM %s EXCEPT SELECT * FROM %s)" % (a, b)).fetchone()[0]
    L1, L2 = rp(out + "/ledger/%s/*.parquet" % s), rp(out2 + "/ledger/%s/*.parquet" % s)
    cols = "item_id, anchor_ns, anchor_value, base_sha256, base_recipe, base_recipe_version, append_sha256, n_bytes, split, src_record_id, n_atoms, n_heavy, n_kept"
    S1 = "(SELECT %s FROM %s)" % (cols, rp(out + "/seg/conformer3d-%s/*.parquet" % s)); S2 = "(SELECT %s FROM %s)" % (cols, rp(out2 + "/seg/conformer3d-%s/*.parquet" % s))
    X1, X2 = rp(w + "/raw/%s/*.parquet" % s), rp(w2 + "/raw/%s/*.parquet" % s)
    R[s] = dict(ledger_rows=con.execute("SELECT count(*) FROM " + L1).fetchone()[0], ledger_rows_rebuild=con.execute("SELECT count(*) FROM " + L2).fetchone()[0], ledger_except_both_ways=[q(L1, L2), q(L2, L1)],
                segment_rows=con.execute("SELECT count(*) FROM " + S1).fetchone()[0], segment_rows_rebuild=con.execute("SELECT count(*) FROM " + S2).fetchone()[0], segment_except_both_ways=[q(S1, S2), q(S2, S1)],
                raw_rows_except_both_ways=[q(X1, X2), q(X2, X1)], rebuild_raw_files=len(glob.glob(w2 + "/raw/%s/*.parquet" % s)), build_raw_files=len(glob.glob(w + "/raw/%s/*.parquet" % s)))
R["rebuild_dirs"] = [out2, w2]; R["seed_note"] = "seed 20261112 enters no rule (keys, ranks and ties are deterministic): this shows determinism, not seed sensitivity"
json.dump(R, open(oj, "w"), indent=1); print(json.dumps(R, indent=1))
