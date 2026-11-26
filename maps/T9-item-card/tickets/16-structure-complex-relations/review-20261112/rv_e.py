"""Reviewer's own scan of the crossdocked v3 records (source_uri/record_kind only) for the exclusion evidence."""
import duckdb, pyarrow.parquet as pq, glob, json, sys, time
OUT = sys.argv[1]; t0 = time.time()
cat = pq.read_table("/nas/nas3/users/wzc/datasets/_catalog-v3-draft/units.parquet", columns=["dataset", "v3_unit", "records"]).to_pylist()
us = [r for r in cat if r["dataset"] == "crossdocked2020-v1-3"]
files = [f for r in us for f in sorted(glob.glob(r["v3_unit"] + "/records/part-*.parquet"))]
con = duckdb.connect(); con.execute("PRAGMA threads=12; PRAGMA memory_limit='40GB'")
con.execute("CREATE TABLE r AS SELECT record_kind k, regexp_extract(source_uri, '[^/]*$') fn, regexp_extract(source_uri, '/CrossDocked2020_v1.3/([^/]*)/', 1) pocket FROM read_parquet(%r)" % files)
R = {"units": len(us), "catalog_records": sum(r["records"] for r in us), "scanned": con.execute("SELECT count(*) FROM r").fetchone()[0]}
con.execute(r"""CREATE TABLE t AS SELECT k, fn, pocket,
  CASE WHEN regexp_matches(fn, '_docked(_[0-9]+)?\.sdf$') THEN 'docked' WHEN regexp_matches(fn, '_min\.sdf$') THEN 'min' WHEN fn LIKE '%.sdf' THEN 'other_sdf' WHEN regexp_matches(fn, '_rec\.pdb$') THEN 'rec' WHEN regexp_matches(fn, '_lig\.pdb$') THEN 'lig' ELSE 'other' END ft,
  lower(regexp_extract(fn, '^([0-9a-zA-Z]{4})_', 1)) rp, lower(regexp_extract(fn, '_rec_([0-9a-zA-Z]{4})_', 1)) lp FROM r""")
R["by_type"] = dict((f"{k}|{t}", n) for k, t, n in con.execute("SELECT k, ft, count(*) FROM t GROUP BY 1,2 ORDER BY 1,2").fetchall())
R["file_names_without_4char_prefix_underscore"] = con.execute("SELECT count(*) FROM t WHERE rp = ''").fetchone()[0]
R["generated_share_docked_plus_min"] = con.execute("SELECT sum((ft IN ('docked','min'))::INT)::DOUBLE/count(*) FROM t").fetchone()[0]
R["pockets"] = con.execute("SELECT count(DISTINCT pocket) FROM t").fetchone()[0]
con.execute("CREATE TABLE ids AS SELECT rp pid FROM t WHERE rp<>'' UNION SELECT lp FROM t WHERE lp<>''")
R["distinct_ids"] = con.execute("SELECT count(*) FROM ids").fetchone()[0]
R["ids_fail_pdb_format(^[0-9][a-z0-9]{3}$)"] = con.execute("SELECT count(*) FROM ids WHERE NOT regexp_matches(pid, '^[0-9][a-z0-9]{3}$')").fetchone()[0]
ST = "/nas/nas6/users/wzc/datasets/training-items-v1/struct-pack-s20261111"
con.execute("CREATE TABLE sp AS SELECT lower(anchor_value) pid FROM read_parquet('%s/items/B/struct-pack-v1/*.parquet')" % ST)
R["in_struct_pack"] = con.execute("SELECT count(*) FROM ids JOIN sp USING (pid)").fetchone()[0]
R["not_in_struct_pack"] = con.execute("SELECT count(*) FROM ids WHERE pid NOT IN (SELECT pid FROM sp)").fetchone()[0]
R["not_in_struct_pack_and_valid_format"] = con.execute("SELECT count(*) FROM ids WHERE pid NOT IN (SELECT pid FROM sp) AND regexp_matches(pid, '^[0-9][a-z0-9]{3}$')").fetchone()[0]
prot = [x.lower() for x in json.load(open("/nas/nas3/users/wzc/datasets/three-pools-v1/screen-v1/protected/pdb_ids.json"))]
con.execute("CREATE TABLE prot AS SELECT * FROM (VALUES %s) t(pid)" % ",".join("('%s')" % p for p in prot))
R["protected_ids"] = len(prot); R["protected_ids_in_crossdocked"] = con.execute("SELECT count(*) FROM ids JOIN prot USING (pid)").fetchone()[0]
R["records_touching_protected_id"] = con.execute("SELECT count(*) FROM t WHERE rp IN (SELECT pid FROM prot) OR lp IN (SELECT pid FROM prot)").fetchone()[0]
R["records_touching_protected_by_rec_only"] = con.execute("SELECT count(*) FROM t WHERE rp IN (SELECT pid FROM prot)").fetchone()[0]
R["records_touching_protected_by_lig_only"] = con.execute("SELECT count(*) FROM t WHERE lp IN (SELECT pid FROM prot)").fetchone()[0]
# crystal-only subset (rec / lig files): how many distinct ids are only in docked/min file names
R["ids_from_crystal_files_only"] = con.execute("SELECT count(DISTINCT rp) FROM t WHERE ft IN ('rec','lig')").fetchone()[0]
R["seconds"] = round(time.time() - t0, 1)
json.dump(R, open(OUT, "w"), indent=1); print(json.dumps(R, indent=1))
