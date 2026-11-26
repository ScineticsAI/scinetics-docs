"""Evidence for the exclusion of crossdocked2020-v1-3: record types from file names, distinct PDB ids, overlap with struct-pack entries and with the protected PDB ids.
usage: crossdocked_evidence.py OUTJSON THREADS MEM_GIB. Reads only source_uri/record_kind columns of the v3 records (catalog path explicit)."""
import duckdb, glob, json, sys, os
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t16lib as L
out, thr, mem = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
units = [r["v3_unit"] for r in pq.read_table(L.CATALOG, columns=["dataset", "v3_unit"]).to_pylist() if r["dataset"] in ("crossdocked2020-v1-3",)]
files = [f for u in sorted(units) for f in sorted(glob.glob(u + "/records/part-*.parquet"))]
con = duckdb.connect(); con.execute("PRAGMA threads=%d; PRAGMA memory_limit='%dGB'" % (thr, mem))
con.execute("CREATE TABLE r AS SELECT record_kind, regexp_extract(source_uri, '[^/]*$') fn FROM read_parquet(%r, columns=1) " % files if False else "CREATE TABLE r AS SELECT record_kind, regexp_extract(source_uri, '[^/]*$') fn FROM read_parquet(%r)" % files)
R = {"catalog": L.CATALOG, "units": len(units), "records": con.execute("SELECT count(*) FROM r").fetchone()[0]}
con.execute("""CREATE TABLE t AS SELECT record_kind, fn,
   CASE WHEN fn LIKE '%docked.sdf' THEN 'docked_pose' WHEN fn LIKE '%\\_lig\\_tt\\_min.sdf' ESCAPE '\\' THEN 'minimised_pose' WHEN fn LIKE '%\\_lig.pdb' ESCAPE '\\' THEN 'crystal_ligand' WHEN fn LIKE '%\\_rec.pdb' ESCAPE '\\' THEN 'crystal_receptor' WHEN fn LIKE '%.sdf' THEN 'other_sdf' ELSE 'other' END ftype,
   lower(substr(fn, 1, 4)) rec_pdb, lower(regexp_extract(fn, '_rec_([0-9a-z]{4})_', 1)) lig_pdb FROM r""")
R["by_type"] = {f"{k}|{t}": n for k, t, n in con.execute("SELECT record_kind, ftype, count(*) FROM t GROUP BY 1,2 ORDER BY 1,2").fetchall()}
con.execute("CREATE TABLE ids AS SELECT rec_pdb pid FROM t UNION SELECT lig_pdb FROM t WHERE lig_pdb <> ''")
R["distinct_pdb_ids"] = con.execute("SELECT count(*) FROM ids").fetchone()[0]
con.execute("CREATE TABLE sp AS SELECT lower(anchor_value) pid FROM read_parquet('%s/items/B/struct-pack-v1/*.parquet')" % L.STRUCT)
R["in_struct_pack_items"] = con.execute("SELECT count(*) FROM ids JOIN sp USING (pid)").fetchone()[0]
prot = [x.lower() for x in json.load(open(L.PROTECTED + "/pdb_ids.json"))]
con.execute("CREATE TABLE prot AS SELECT * FROM (VALUES %s) t(pid)" % ",".join("('%s')" % p for p in prot))
R["protected_ids_total"] = len(prot); R["protected_ids_hit_in_crossdocked"] = con.execute("SELECT count(*) FROM ids JOIN prot USING (pid)").fetchone()[0]
R["records_with_protected_rec_or_lig_pdb"] = con.execute("SELECT count(*) FROM t WHERE rec_pdb IN (SELECT pid FROM prot) OR lig_pdb IN (SELECT pid FROM prot)").fetchone()[0]
R["generated_share"] = con.execute("SELECT sum(CASE WHEN ftype IN ('docked_pose','minimised_pose') THEN 1 ELSE 0 END)::DOUBLE / count(*) FROM t").fetchone()[0]
json.dump(R, open(out, "w"), indent=1); print(json.dumps(R, indent=1))
