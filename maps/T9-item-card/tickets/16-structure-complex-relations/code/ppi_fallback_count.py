"""How many ppiref structure records have an empty auth_asym_id for chain 1 or 2 (file-name fallback used by struct_facets.py)? Catalog: t16lib.CATALOG (explicit draft path). usage: ppi_fallback_count.py OUT OUTJSON"""
import duckdb, glob, json, sys, os
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import t16lib as L
out, oj = sys.argv[1:3]
us = [r["v3_unit"] for r in pq.read_table(L.CATALOG, columns=["dataset", "v3_unit"]).to_pylist() if r["dataset"] == "ppiref"]
files = [f for u in sorted(us) for f in sorted(glob.glob(u + "/records/part-*.parquet"))]
con = duckdb.connect(); con.execute("PRAGMA threads=8")
con.execute("CREATE TABLE r AS SELECT filename || '#' || file_row_number record_id, record_kind, (coalesce(nullif(chains[1].auth_asym_id, ''), '') = '' OR coalesce(nullif(chains[2].auth_asym_id, ''), '') = '') fb FROM read_parquet(%r, filename = true, file_row_number = true)" % files)
con.execute("CREATE TABLE l AS SELECT record_id, state FROM read_parquet('%s/ledger/ppi_interface/*.parquet')" % out)
R = {"catalog": L.CATALOG, "structure_records": con.execute("SELECT count(*) FROM r WHERE record_kind='structure'").fetchone()[0],
     "fallback_records": con.execute("SELECT count(*) FROM r WHERE record_kind='structure' AND fb").fetchone()[0],
     "fallback_records_rendered_state1": con.execute("SELECT count(*) FROM r JOIN l USING (record_id) WHERE r.record_kind='structure' AND r.fb AND l.state = 1").fetchone()[0]}
json.dump(R, open(oj, "w"), indent=1); print(R)
