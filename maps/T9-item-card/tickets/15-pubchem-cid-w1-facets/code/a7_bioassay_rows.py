"""A7a: PubChem BioAssay rows of w1-nonprotein L1 (v1 per-AID csv units: payload dict; v2 packed zips: positional values list) -> compact (cid, aid, outcome, l1 unit) rows.
Shard over the unit list (catalog `output` dirs of the BioAssay source_uris). Output OUT/bioassay/rows/s<shard>.parquet (tmp->rename; skipped when present) + counts json.
Row filters (counted): RESULT_TYPE/RESULT_DESCR rows are headers (not data); data rows with empty CID are counted (substance without a compound record).
v1: payload.PUBCHEM_RESULT_TAG / PUBCHEM_CID / PUBCHEM_ACTIVITY_OUTCOME, AID from source_uri file name; v2: payload.row_role='source_data', values[2]=CID, values[4]=outcome, AID from source_uri member name."""
import os, sys, re, json, time, duckdb, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
si, sc = int(os.environ.get("RESOURCE_SHARD_INDEX", 0)), int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
os.makedirs(OUT + "/bioassay/rows", exist_ok=True)
dst = f"{OUT}/bioassay/rows/s{si:03d}of{sc:03d}.parquet"
if os.path.exists(dst): print("skip", dst); sys.exit(0)
cat = pq.read_table("/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/w1-nonprotein.parquet", columns=["source_uri", "output", "records", "schema_version"]).to_pylist()
ba = [r for r in cat if "pubchem_bioassay" in r["source_uri"] or re.search(r"^\d{7}_\d{7}/", r["source_uri"])]
ba.sort(key=lambda r: (r["output"], r["source_uri"]))
uo = {}
for r in ba: uo.setdefault(r["output"], []).append(r)
ukeys = sorted(uo)
mine = [r for i, o in enumerate(ukeys) if i % sc == si for r in uo[o]]
con = duckdb.connect(); con.execute(f"set threads={int(float(os.environ.get('RESOURCE_CPU_CORES', 8)))}; set memory_limit='{os.environ.get('MEM','30GB')}'")
t0 = time.time(); R = {"units": len(mine), "catalog_records": sum(int(r["records"]) for r in mine), "v1_units": 0, "v2_units": 0}
outs = {}
for r in mine: outs.setdefault(r["output"], r["schema_version"])
import glob as _g
def branch(o):
    fs = sorted(_g.glob(o + "/records/part-*.parquet"))
    if not fs: return "none"
    f = fs[0]
    names = [x.name for x in pq.read_schema(f).field("payload").type] if True else []
    if "row_role" in names: return "pos"
    if "fields" in names: return "fields"
    return "flat"
br = {"flat": [], "pos": [], "fields": [], "none": []}
for o in outs: br[branch(o)].append(o + "/records/part-*.parquet")
v1, v2, v3 = br["flat"], br["pos"], br["fields"]
R["v1_units"], R["v2_units"], R["fields_units"], R["dirs_without_records"] = len(v1), len(v2), len(v3), len(br["none"])
parts = []
def chunks(l, n):
    for i in range(0, len(l), n): yield l[i:i + n]
con.execute("create table rows (cid bigint, aid bigint, outcome varchar, kind varchar)")
cnt = {"header_rows": 0, "data_rows": 0, "data_rows_cid_empty": 0}
for ch in chunks(v1, 400):
    con.execute(f"""insert into rows select try_cast(payload.PUBCHEM_CID as bigint), try_cast(regexp_extract(source_uri, '(\\d+)\\.csv\\.gz$', 1) as bigint), payload.PUBCHEM_ACTIVITY_OUTCOME, 'v1'
        from read_parquet({ch}) where payload.PUBCHEM_RESULT_TAG not in ('RESULT_TYPE','RESULT_DESCR') """)
    cnt["header_rows"] += con.execute(f"select count(*) from read_parquet({ch}) where payload.PUBCHEM_RESULT_TAG in ('RESULT_TYPE','RESULT_DESCR')").fetchone()[0]
for ch in chunks(v2, 400):
    con.execute(f"""insert into rows select try_cast(payload['values'][3] as bigint), try_cast(regexp_extract(source_uri, '(\\d+)\\.csv\\.gz$', 1) as bigint), payload['values'][5], 'v2'
        from read_parquet({ch}) where payload.row_role = 'source_data' """)
    cnt["header_rows"] += con.execute(f"select count(*) from read_parquet({ch}) where payload.row_role <> 'source_data'").fetchone()[0]
for ch in chunks(v3, 400):
    con.execute(f"""insert into rows select try_cast(payload.fields.PUBCHEM_CID as bigint), try_cast(regexp_extract(source_uri, '(\\d+)\\.csv\\.gz$', 1) as bigint), payload.fields.PUBCHEM_ACTIVITY_OUTCOME, 'fields'
        from read_parquet({ch}) where payload.fields.PUBCHEM_RESULT_TAG not in ('RESULT_TYPE','RESULT_DESCR') """)
cnt["data_rows"], cnt["data_rows_cid_empty"], cnt["aid_null"] = con.execute("select count(*), sum((cid is null)::int), sum((aid is null)::int) from rows").fetchone()
R.update(cnt)
con.execute(f"copy rows to '{dst}.tmp' (format parquet, compression zstd)"); os.replace(dst + ".tmp", dst)
R["seconds"] = time.time() - t0
json.dump(R, open(dst + ".json", "w")); print(json.dumps(R))
