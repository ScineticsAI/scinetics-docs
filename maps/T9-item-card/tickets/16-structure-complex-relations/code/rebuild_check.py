"""Fresh same-seed rebuild into a NEW directory and table comparison (EXCEPT both ways, 0 rows expected). usage: rebuild_check.py WHAT MAIN WORK REB
WHAT: qc (extract all 40 units + join bucket 3) | ppi | plinder | pc (render 40 units of pubchem-3d from the same selection) | zinc (render 40 units of zinc20-3d)
The seed (20261112) is written to the tables but enters no rule (subset rule hashes the key only), so this shows determinism of the code, not seed sensitivity."""
import duckdb, glob, json, os, subprocess, sys, time
what, main, work, reb = sys.argv[1:5]
here = os.path.dirname(os.path.abspath(__file__)); py = sys.executable
os.makedirs(reb, exist_ok=True); con = duckdb.connect(); res = {"what": what, "rebuild_dir": reb}; t0 = time.time()
def rp(x):
    return "read_parquet(%r)" % x if isinstance(x, list) else "read_parquet('%s')" % x
def cmp(a, b, cols="*"):
    x = con.execute("SELECT count(*) FROM (SELECT %s FROM %s EXCEPT SELECT %s FROM %s)" % (cols, rp(a), cols, rp(b))).fetchone()[0]
    y = con.execute("SELECT count(*) FROM (SELECT %s FROM %s EXCEPT SELECT %s FROM %s)" % (cols, rp(b), cols, rp(a))).fetchone()[0]
    na = con.execute("SELECT count(*) FROM %s" % rp(a)).fetchone()[0]; nb = con.execute("SELECT count(*) FROM %s" % rp(b)).fetchone()[0]
    return dict(rows_main=na, rows_rebuild=nb, only_main=x, only_rebuild=y)
if what == "qc":
    subprocess.check_call([py, "-I", here + "/par.py", "20", "qc_extract.py", reb]); subprocess.check_call([py, "-I", here + "/par.py", "16", "join_cpd.py", "qc_b3lyp", work, reb])
    res["raw"] = cmp(main + "/raw/qc/*.parquet", reb + "/raw/qc/*.parquet", "record_id, cid, inchikey, text, n_atoms, n_heavy, n_kept, state")
    res["seg_all_buckets"] = cmp(main + "/seg/qc_b3lyp/*.parquet", reb + "/seg/qc_b3lyp/*.parquet")
    res["ledger_all_buckets"] = cmp(main + "/ledger/qc_b3lyp/*.parquet", reb + "/ledger/qc_b3lyp/*.parquet")
elif what == "afdb":
    subprocess.check_call([py, here + "/prot_afdb.py", work, reb, "16", "100"])
    res["seg"] = cmp(main + "/seg/afdb_train/*.parquet", reb + "/seg/afdb_train/*.parquet"); res["ledger"] = cmp(main + "/ledger/afdb_train/*.parquet", reb + "/ledger/afdb_train/*.parquet")
elif what in ("ppi", "plinder"):
    k = "ppi_interface" if what == "ppi" else "plinder_system"
    subprocess.check_call([py, here + "/struct_facets.py", k, work, reb, "8", "60"])
    res["seg"] = cmp(main + "/seg/%s/*.parquet" % k, reb + "/seg/%s/*.parquet" % k); res["ledger"] = cmp(main + "/ledger/%s/*.parquet" % k, reb + "/ledger/%s/*.parquet" % k)
else:
    ds = "pubchem-3d" if what == "pc" else "zinc20-3d"
    sel = sorted(r[0] for r in con.execute("SELECT DISTINCT unit_id FROM read_parquet('%s/sel/%s.parquet')" % (work, ds)).fetchall())
    pick = sel[::max(1, len(sel) // 40)][:40]; os.makedirs("%s/seg/conformer3d-%s" % (reb, ds), exist_ok=True)
    # render only the picked units: temp sel file restricted to them
    tmpw = reb + "/_work"; os.makedirs(tmpw + "/sel", exist_ok=True); os.system("ln -sfn %s/raw %s/raw" % (work, tmpw))
    con.execute("COPY (SELECT * FROM read_parquet('%s/sel/%s.parquet') WHERE unit_id IN (%s)) TO '%s/sel/%s.parquet' (FORMAT PARQUET)" % (work, ds, ",".join("'%s'" % u for u in pick), tmpw, ds))
    subprocess.check_call([py, here + "/conf_render.py", ds, tmpw, reb, "0", "1"])
    res["units"] = len(pick); res["seg"] = cmp(["%s/seg/conformer3d-%s/%s.parquet" % (main, ds, u) for u in pick], reb + "/seg/conformer3d-%s/*.parquet" % ds)
res["seconds"] = round(time.time() - t0, 1)
json.dump(res, open(reb + "/rebuild-%s.json" % what, "w"), indent=1); print(res)
