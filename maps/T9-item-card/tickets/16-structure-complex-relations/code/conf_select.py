"""P2 of the conformer3d facet: decide, for every L1 record of pubchem-3d / zinc20-3d, its ledger state and the item that gets the facet.
usage: conf_select.py DATASET WORK OUT THREADS MEM_GIB
Inputs: WORK/raw/map/<DATASET>/*.parquet (conf_map.py), WORK/idx/cpd_items.parquet, WORK/idx/cpd_key_mincid.parquet, zinc-pack items (zinc20-3d only),
        protected full InChIKey register (T9-05 patch/isolation_hold/protected_keys.parquet).
Outputs: OUT/ledger/conformer3d-<DATASET>/*.parquet (unit_id, unit_row, state), WORK/sel/<DATASET>.parquet (selected records with item), OUT/stats/conf_select-<DATASET>.json
Subset rule (coordinates are capped, recipe parameter): a record is considered only if sha256('conf3d|'||id) as 32-bit integer mod M = 0, with id = CID (pubchem-3d, M = 4)
or the ZINC id text (zinc20-3d, M = 16). Other records get state 5 and are NOT rendered (cited, not represented).
Ledger states: 1 selected for rendering, 2 no_item (anchor not a pack item), 3 no_key (zinc: ZINC id not in the 2D copy / no InChIKey), 4 held (protected molecule item),
 5 not_in_subset (coordinate budget), 6 duplicate_anchor (another selected record has the lowest id for the same item), 9 bad_record (no atoms)."""
import duckdb, json, os, sys, time
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t16lib as L

ds, work, out, thr, mem = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
M = {"pubchem-3d": 4, "zinc20-3d": 16}[ds]; RES = 0; TAG = ""
if len(sys.argv) > 8:      # band run: M R tag  (records with hash mod M == R; items that already have a facet in the base band are excluded)
    M, RES, TAG = int(sys.argv[6]), int(sys.argv[7]), sys.argv[8]
os.makedirs(work + "/sel", exist_ok=True); os.makedirs(out + "/stats", exist_ok=True)
SELN = ds + ("-" + TAG if TAG else "")
LD = "%s/ledger/conformer3d-%s" % (out, SELN); os.makedirs(LD, exist_ok=True)
con = duckdb.connect(); con.execute("PRAGMA threads=%d; PRAGMA memory_limit='%dGB'; PRAGMA temp_directory='%s/_tmp_sel_%s'" % (thr, mem, work, ds + '-' + (sys.argv[8] if len(sys.argv) > 8 else 'base')))
class _W:
    def __init__(self, c): self.c = c
    def execute(self, sql, *a):
        t = time.time(); r = self.c.execute(sql, *a); print("%.1fs %s" % (time.time() - t, " ".join(sql.split())[:80]), flush=True); return r
con = _W(con)
R = {"dataset": ds, "subset_modulus": M, "subset_residue": RES, "band_tag": TAG, "catalog": L.CATALOG}; t0 = time.time()
H = "CASE WHEN typeof(content_sha256) = 'BLOB' THEN lower(hex(content_sha256)) ELSE content_sha256 END"
con.execute("CREATE VIEW mp AS SELECT * FROM read_parquet('%s/raw/map/%s/*.parquet')" % (work, ds))
R["records"] = con.execute("SELECT count(*) FROM mp").fetchone()[0]
con.execute("""CREATE TABLE sub AS SELECT unit_id, unit_row, record_id, src_id, %s inchikey, n_atoms
   FROM mp WHERE n_atoms > 0 AND ((('0x' || substr(sha256('conf3d|' || src_id), 1, 8))::BIGINT) %% %d) = %d""" % ("inchikey" if ds == "zinc20-3d" else "NULL::VARCHAR", M, RES))
R["subset_records"] = con.execute("SELECT count(*) FROM sub").fetchone()[0]
con.execute("CREATE TABLE prot AS SELECT inchikey FROM read_parquet('%s/patch/isolation_hold/protected_keys.parquet')" % L.CPD)
if ds == "pubchem-3d":
    con.execute("""CREATE TABLE res AS SELECT s.unit_id, s.unit_row, s.record_id, s.src_id::BIGINT cid, i.item_id, i.base_sha256, i.split, i.recipe_version::VARCHAR rv, i.held,
        'pubchem_cid' ns, s.src_id anchor_value, 'cpd-pack' base_recipe FROM sub s LEFT JOIN read_parquet('%s/idx/cpd_items.parquet') i ON i.cid = s.src_id::BIGINT""" % work)
else:
    # key -> compound-pack item (min CID) else zinc-pack item
    con.execute("""CREATE TABLE k1 AS SELECT s.*, m.min_cid FROM sub s LEFT JOIN read_parquet('%s/idx/cpd_key_mincid.parquet') m ON m.inchikey = s.inchikey""" % work)
    con.execute("""CREATE TABLE kc AS SELECT k1.*, i.item_id, i.base_sha256, i.split, i.recipe_version::VARCHAR rv, i.held, 'pubchem_cid' ns, k1.min_cid::VARCHAR anchor_value, 'cpd-pack' base_recipe
        FROM k1 LEFT JOIN read_parquet('%s/idx/cpd_items.parquet') i ON i.cid = k1.min_cid""" % work)
    con.execute("CREATE TABLE need AS SELECT DISTINCT inchikey FROM kc WHERE min_cid IS NULL AND inchikey IS NOT NULL")
    con.execute("""CREATE TABLE zi AS SELECT z.anchor_value inchikey, 'B:inchikey:' || z.anchor_value item_id, lower(hex(z.content_sha256)) base_sha256, z.split, z.recipe_version::VARCHAR rv
        FROM read_parquet('%s/items/*/*.parquet') z SEMI JOIN need n ON n.inchikey = z.anchor_value""" % L.ZINC)
    R["zinc_items_matched"] = con.execute("SELECT count(*) FROM zi").fetchone()[0]
    con.execute("""CREATE TABLE res AS SELECT k.unit_id, k.unit_row, k.record_id, k.inchikey, k.src_id,
        CASE WHEN k.min_cid IS NOT NULL THEN k.item_id ELSE z.item_id END item_id, CASE WHEN k.min_cid IS NOT NULL THEN k.base_sha256 ELSE z.base_sha256 END base_sha256,
        CASE WHEN k.min_cid IS NOT NULL THEN k.split ELSE z.split END split, CASE WHEN k.min_cid IS NOT NULL THEN k.rv ELSE z.rv END rv,
        coalesce(k.held, false) OR p.inchikey IS NOT NULL held, CASE WHEN k.min_cid IS NOT NULL THEN 'pubchem_cid' ELSE 'inchikey' END ns,
        CASE WHEN k.min_cid IS NOT NULL THEN k.anchor_value ELSE k.inchikey END anchor_value, CASE WHEN k.min_cid IS NOT NULL THEN 'cpd-pack' ELSE 'zinc-pack' END base_recipe
        FROM kc k LEFT JOIN zi z ON z.inchikey = k.inchikey LEFT JOIN prot p ON p.inchikey = k.inchikey""")
con.execute("""CREATE TABLE st AS SELECT *, CASE WHEN %s THEN 3 WHEN item_id IS NULL THEN 2 WHEN held THEN 4 ELSE 1 END state0 FROM res""" % ("inchikey IS NULL" if ds == "zinc20-3d" else "false"))
con.execute("""CREATE TABLE st2 AS SELECT *, CASE WHEN state0 = 1 THEN (CASE WHEN row_number() OVER (PARTITION BY item_id ORDER BY record_id) = 1 THEN 1 ELSE 6 END) ELSE state0 END state FROM st""")
if TAG:   # an item that already carries the facet from an earlier band gets no second one: state 6 (duplicate_anchor)
    con.execute("CREATE TABLE have AS SELECT DISTINCT item_id FROM read_parquet('%s/sel/%s.parquet')" % (work, ds))
    con.execute("CREATE TABLE st3 AS SELECT * EXCLUDE (state), CASE WHEN state = 1 AND item_id IN (SELECT item_id FROM have) THEN 6 ELSE state END state FROM st2"); con.execute("DROP TABLE st2"); con.execute("ALTER TABLE st3 RENAME TO st2")
con.execute("COPY (SELECT * FROM st2 WHERE state = 1 ORDER BY unit_id, unit_row) TO '%s/sel/%s.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)" % (work, SELN))
R["subset_states"] = dict(con.execute("SELECT state, count(*) FROM st2 GROUP BY 1 ORDER BY 1").fetchall())
con.execute("CREATE TABLE sts AS SELECT unit_id, unit_row, state::TINYINT state FROM st2")
con.execute("""COPY (SELECT m.unit_id, m.unit_row, coalesce(s.state, CASE WHEN m.n_atoms IS NULL OR m.n_atoms <= 0 THEN 9 ELSE 5 END)::TINYINT state
   FROM mp m LEFT JOIN sts s ON s.unit_id = m.unit_id AND s.unit_row = m.unit_row) TO '%s' (FORMAT PARQUET, COMPRESSION ZSTD, PER_THREAD_OUTPUT)""" % LD)
R["ledger_states"] = dict(con.execute("SELECT state, count(*) FROM read_parquet('%s/*.parquet') GROUP BY 1 ORDER BY 1" % LD).fetchall())
R["ledger_rows"] = sum(R["ledger_states"].values()); R["selected"] = R["ledger_states"].get(1, 0)
R["distinct_ids"] = con.execute("SELECT count(DISTINCT src_id) FROM mp").fetchone()[0]
R["seconds"] = round(time.time() - t0, 1)
json.dump(R, open("%s/stats/conf_select-%s.json" % (out, SELN), "w"), indent=1, default=str); print(json.dumps(R, default=str))
