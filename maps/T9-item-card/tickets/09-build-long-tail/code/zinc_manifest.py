"""manifest.json (file, bytes, parquet rows from footers; sha256 for files <= 64 MB) + checks.json (merges checks/*.json) for the ZINC pack."""
import glob, hashlib, json, os, sys
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zinclib as Z
O = Z.OUT; man = []; rows = {}
for sub in ["items", "coverage", "crossref", "patch", "stats_c", "stats_b", "stats_a", "stats_pc", "checks"]:
    n = b = r = 0
    for f in sorted(glob.glob(f"{O}/{sub}/**/*", recursive=True)):
        if not os.path.isfile(f): continue
        e = dict(path=os.path.relpath(f, O), bytes=os.path.getsize(f)); n += 1; b += e["bytes"]
        if f.endswith(".parquet"): e["rows"] = pq.ParquetFile(f).metadata.num_rows; r += e["rows"]
        if e["bytes"] <= 64 << 20: e["sha256"] = hashlib.sha256(open(f, "rb").read()).hexdigest()
        man.append(e)
    rows[sub] = dict(files=n, bytes=b, parquet_rows=r)
json.dump(dict(build_id="t9-09-zinc20-20261111", seed=Z.SEED, recipe=f"{Z.RECIPE_ID} v{Z.RECIPE_VERSION}", recipe_code=Z.__file__, layout_notes=dict(items="items/t<tid>/p<k>.parquet, one row per item; columns item_id, logical_id, exposure_group, parent_ids are NOT stored (derived: item_id=logical_id=B:inchikey:<anchor_value>, exposure_group=ent:inchikey:<anchor_value>, parent_ids=[inchikey:<anchor_value>]) to save about 4 copies of the 27-char key per row; content_sha256 is raw 32 bytes (spec says hex string); L1 reference = l1_unit_id (first 16 hex of the catalog key of the .txt unit) + l1_unit_row (ordinal), record_id = <key>:v2:<ordinal:012d>", coverage="coverage/t<tid>.parquet run-length rows over .txt unit ordinals; the .smi copy is one alias_of_canonical:smi_copy entry per tranche in checks/ledger.json (pair check in stats_a)", patch="patch/isolation_hold/t<tid>.parquet = items withheld (protected InChIKey, any split); crossref/ = ZINC id to PubChem CID for rows aliased to a PubChem item", license="item-license-registry.json (item-layer registry)"), summary=rows, files=man), open(O + "/manifest.json", "w"), indent=0)
ck = {os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob(O + "/checks/*.json")}
json.dump(ck, open(O + "/checks.json", "w"), indent=1); print(json.dumps(rows, indent=1))
