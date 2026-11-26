"""P1 of the conformer3d facet: one row per L1 record of pubchem-3d / zinc20-3d with its anchor, no text yet.
usage: conf_map.py DATASET OUT [shard_index shard_count]  (DATASET = pubchem-3d | zinc20-3d)
Output OUT/raw/map/<DATASET>/<unit_id>.parquet columns: unit_id, unit_row, record_id, src_id (CID as text | ZINC id as text), n_atoms, n_bonds,
 src_file (basename of source_uri), inchikey (zinc20-3d only: from the 2D `.txt` copy of the same tranche, NULL when the id is not in it), tranche.
Every record of the unit gets exactly one row (ledger base). Idempotent: existing output files are skipped; written via tmp + rename."""
import duckdb, glob, os, re, sys, time
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t16lib as L

ds, out = sys.argv[1], sys.argv[2]
MID = len(sys.argv) > 3 and sys.argv[3] == "mid"
REV = len(sys.argv) > 3 and sys.argv[3] in ("rev", "mid")
si = int(sys.argv[3]) if len(sys.argv) > 3 and not REV else int(os.environ.get("RESOURCE_SHARD_INDEX", 0))
sc = int(sys.argv[4]) if len(sys.argv) > 4 and not REV else int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
THREADS = int(os.environ.get("T916_THREADS", 4)); MEM = os.environ.get("T916_MEM", "12GB")
units = sorted((r["unit_id"], r["v3_unit"], r["records"]) for r in pq.read_table(L.CATALOG, columns=["unit_id", "dataset", "v3_unit", "records"]).to_pylist() if r["dataset"] == ds)
ONLY = set(filter(None, os.environ.get("T916_ONLY", "").split(",")))
if ONLY:
    units = [x for x in units if x[0] in ONLY]
if MID:
    units = units[len(units) // 2:] + units[:len(units) // 2]
elif REV:
    units = units[::-1]
D = out + "/raw/map/" + ds; os.makedirs(D, exist_ok=True)
tr2d = {}
if ds == "zinc20-3d":
    sys.path.insert(0, "/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/09-build-long-tail/code")
    import zinclib as Z
    for t in Z.tranches():
        tr2d[t["tranche"]] = t["txt_out"]
con = duckdb.connect(); os.makedirs(out + "/_tmp/p%d" % os.getpid(), exist_ok=True); con.execute("PRAGMA temp_directory='%s/_tmp/p%d'" % (out, os.getpid())); con.execute("PRAGMA threads=%d; PRAGMA memory_limit='%s'" % (THREADS, MEM))
for k, (uid, u, nrec) in enumerate(units):
    if k % sc != si:
        continue
    fin = "%s/%s.parquet" % (D, uid)
    if os.path.exists(fin):
        continue
    t0 = time.time()
    con.execute("""CREATE OR REPLACE TEMP TABLE m AS
      SELECT i.unit_row, r.record_id, r.source_record_id src_id, r.n_atoms, r.n_bonds, regexp_extract(r.source_uri, '[^/]*$') src_file, r.source_uri
      FROM read_parquet('%s/records/part-*.parquet') r
      JOIN read_parquet('%s/index.parquet') i USING (record_id)""" % (u, u))
    n = con.execute("SELECT count(*) FROM m").fetchone()[0]
    assert n == nrec, (uid, n, nrec)
    if ds == "zinc20-3d":
        # 3D uri .../raw/3D/DF/ADRN/DFADRN.xef.sdf.gz -> 2D tranche "DF/ADRN"
        con.execute("""CREATE OR REPLACE TEMP TABLE m2 AS SELECT *, regexp_extract(source_uri, '/raw/3D/([A-Z]+/[A-Z]+)/', 1) tranche,
                       try_cast(regexp_replace(src_id, '^ZINC0*', '') AS BIGINT) zid FROM m""")
        trs = [r[0] for r in con.execute("SELECT DISTINCT tranche FROM m2").fetchall()]
        files = []
        for t in trs:
            g, tt = t.split("/")                 # 3D 'JE/ACRN' (6-letter tranche JEACRN) lies in the 2D tranche 'JE/JEAC' (prefix of 4 letters)
            t2 = "%s/%s%s" % (g, g, tt[:2])
            if t2 in tr2d:
                files += sorted(glob.glob(tr2d[t2] + "/records/part-*.parquet"))
        if files:
            con.execute("""CREATE OR REPLACE TEMP TABLE k AS SELECT try_cast(payload.fields.zinc_id AS BIGINT) zid, payload.fields.inchikey ik
                           FROM read_parquet(%r) WHERE try_cast(payload.fields.zinc_id AS BIGINT) IN (SELECT zid FROM m2)""" % files)
        else:
            con.execute("CREATE OR REPLACE TEMP TABLE k(zid BIGINT, ik VARCHAR)")
        q = """SELECT '%s' unit_id, m2.unit_row, m2.record_id, m2.src_id, m2.n_atoms, m2.n_bonds, m2.src_file, m2.tranche, any_value(k.ik) inchikey, count(k.ik) n_2d_rows
               FROM m2 LEFT JOIN k ON k.zid = m2.zid
               GROUP BY ALL ORDER BY m2.unit_row""" % uid
    else:
        q = "SELECT '%s' unit_id, unit_row, record_id, src_id, n_atoms, n_bonds, src_file FROM m ORDER BY unit_row" % uid
    tmp = fin + ".tmp%d" % os.getpid()
    con.execute("COPY (%s) TO '%s' (FORMAT PARQUET, COMPRESSION ZSTD)" % (q, tmp)); os.replace(tmp, fin)
    print(uid, n, round(time.time() - t0, 1), "s", flush=True)
