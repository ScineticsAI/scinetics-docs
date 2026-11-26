"""P2: resolve every extracted record to an item, assign the ledger state, screen, write segments and the ledger.
usage: qm_join.py WORK OUT THREADS MEM_GIB
Inputs: WORK/raw/{pcqm4mv2,lbdd,spice}/*.parquet (qm_extract.py); T9-16 idx (cpd_items, cpd_key_mincid); zinc-pack items (T9-09); protected ikey register (T9-05 patch);
        existing geometry sections: T9-16 seg/conformer3d-* and seg/qc_b3lyp (item_id column).
Outputs: OUT/seg/conformer3d-<src>/part-NNNN.parquet, OUT/ledger/<src>/*.parquet (record_id, state), OUT/stats/join.json, WORK/join/*.parquet (intermediates).
Ledger states: see qmlib.STATES. Evaluation order: 11 bad_record, 12 multi_component, 9 protected_key, then no item (2, or 3 when only the 14-char connectivity block of some pack ikey
equals it), 4 held item, 5 ikey already has a geometry section, then one winner per item by (source rank, record_id) -> 1 else 6; screens may turn a winner into 7/8."""
import duckdb, glob, json, os, re, sys, time
import pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qmlib as Q
sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
from ops.pool_mvp_v1 import screen_v1 as S

work, out, thr, mem = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
T16W = "/nas/nas5/users/wzc/datasets/_t9-16-work"; T16O = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-16-facets-20261112"
ZINC = Q.L16.ZINC; PROT = Q.L16.CPD + "/patch/isolation_hold/protected_keys.parquet"
os.makedirs(work + "/join", exist_ok=True); os.makedirs(out + "/stats", exist_ok=True)
con = duckdb.connect(); con.execute("PRAGMA threads=%d; PRAGMA memory_limit='%dGB'; PRAGMA temp_directory='%s/join/_tmp'" % (thr, mem, work))
R = {}; T0 = time.time()
def ex(sql, tag=""):
    t = time.time(); r = con.execute(sql); print("%.1fs %s" % (time.time() - t, tag or " ".join(sql.split())[:90]), flush=True); return r
ex("CREATE TABLE raw AS SELECT * EXCLUDE (\"key\"), \"key\" AS ikey FROM read_parquet('%s/raw/*/*.parquet')" % work, "load raw")
R["records_by_src"] = dict(ex("SELECT src, count(*) FROM raw GROUP BY 1 ORDER BY 1").fetchall())
R["duplicate_record_ids"] = ex("SELECT count(*) - count(DISTINCT record_id) FROM raw").fetchone()[0]
assert R["duplicate_record_ids"] == 0, "duplicate record ids (must be an error, not last-wins)"
R["raw_state"] = {"%s/%s" % (a, b): c for a, b, c in ex("SELECT src, state, count(*) FROM raw GROUP BY 1,2 ORDER BY 1,2").fetchall()}
ex("CREATE TABLE prot AS SELECT inchikey ikey FROM read_parquet('%s')" % PROT)
R["protected_register_keys"] = ex("SELECT count(*) FROM prot").fetchone()[0]
# keys that already carry a geometry section
segs = sorted(glob.glob(T16O + "/seg/conformer3d-*")) + [T16O + "/seg/qc_b3lyp"]
R["geometry_segments"] = {os.path.basename(s): len(glob.glob(s + "/*.parquet")) for s in segs}
ex("CREATE TABLE have_items AS SELECT DISTINCT item_id FROM read_parquet(%r)" % [s + "/*.parquet" for s in segs], "existing geometry item ids")
R["geometry_items"] = ex("SELECT count(*) FROM have_items").fetchone()[0]
ex("CREATE TABLE ci AS SELECT cid, inchikey ikey, item_id, base_sha256, split, recipe_version::VARCHAR rv, held FROM read_parquet('%s/idx/cpd_items.parquet')" % T16W)
ex("""CREATE TABLE have_keys AS SELECT DISTINCT ikey FROM (SELECT c.ikey FROM have_items h JOIN ci c USING (item_id)
      UNION ALL SELECT substr(item_id, 12) FROM have_items WHERE item_id LIKE 'B:inchikey:%')""", "keys with geometry")
R["geometry_keys"] = ex("SELECT count(*) FROM have_keys").fetchone()[0]
# keys of the records
ex("CREATE TABLE k AS SELECT DISTINCT ikey, substr(ikey,1,14) p14 FROM raw WHERE state = 'ok'")
R["distinct_keys"] = ex("SELECT count(*) FROM k").fetchone()[0]
ex("CREATE TABLE km AS SELECT m.inchikey ikey, m.min_cid FROM read_parquet('%s/idx/cpd_key_mincid.parquet') m SEMI JOIN k ON k.ikey = m.inchikey" % T16W, "cpd ikey hits")
ex("CREATE TABLE unres AS SELECT k.ikey, k.p14 FROM k ANTI JOIN km USING (ikey)")
ex("""CREATE TABLE zi AS SELECT z.anchor_value ikey, lower(hex(z.content_sha256)) base_sha256, z.split, z.recipe_version::VARCHAR rv
      FROM read_parquet('%s/items/*/*.parquet') z SEMI JOIN unres u ON u.ikey = z.anchor_value""" % ZINC, "zinc exact hits")
ex("CREATE TABLE zp AS SELECT DISTINCT substr(anchor_value,1,14) p14 FROM read_parquet('%s/items/*/*.parquet') z SEMI JOIN unres u ON u.p14 = substr(z.anchor_value,1,14)" % ZINC, "zinc 14-char hits")
ex("CREATE TABLE cp AS SELECT DISTINCT substr(m.inchikey,1,14) p14 FROM read_parquet('%s/idx/cpd_key_mincid.parquet') m SEMI JOIN unres u ON u.p14 = substr(m.inchikey,1,14)" % T16W, "cpd 14-char hits")
ex("""CREATE TABLE res AS SELECT k.ikey, k.p14,
      CASE WHEN km.min_cid IS NOT NULL THEN c.item_id ELSE 'B:inchikey:' || k.ikey END item_id_,
      CASE WHEN km.min_cid IS NOT NULL THEN c.base_sha256 ELSE z.base_sha256 END base_sha256,
      CASE WHEN km.min_cid IS NOT NULL THEN c.split ELSE z.split END split, CASE WHEN km.min_cid IS NOT NULL THEN c.rv ELSE z.rv END rv,
      CASE WHEN km.min_cid IS NOT NULL THEN coalesce(c.held, false) ELSE false END held,
      CASE WHEN km.min_cid IS NOT NULL THEN 'pubchem_cid' ELSE 'inchikey' END ns, CASE WHEN km.min_cid IS NOT NULL THEN km.min_cid::VARCHAR ELSE k.ikey END anchor_value,
      CASE WHEN km.min_cid IS NOT NULL THEN 'cpd-pack' ELSE 'zinc-pack' END base_recipe,
      (km.min_cid IS NOT NULL AND c.cid IS NOT NULL) OR z.ikey IS NOT NULL has_item,
      (k.p14 IN (SELECT p14 FROM zp) OR k.p14 IN (SELECT p14 FROM cp)) conn
      FROM k LEFT JOIN km ON km.ikey = k.ikey LEFT JOIN ci c ON c.cid = km.min_cid LEFT JOIN zi z ON z.ikey = k.ikey""", "resolve keys")
ex("""CREATE TABLE st AS SELECT r.src, r.record_id, r.ordinal, r.ikey, r.n_atoms, r.n_heavy, r.n_kept, r.n_conf, v.item_id_ item_id, v.has_item, v.conn, v.base_sha256, v.split, v.rv, v.ns, v.anchor_value, v.base_recipe,
      CASE WHEN r.state = 'bad' THEN 11 WHEN r.state = 'multi' THEN 12 WHEN r.ikey IN (SELECT ikey FROM prot) THEN 9
           WHEN NOT coalesce(v.has_item, false) THEN (CASE WHEN coalesce(v.conn, false) THEN 3 ELSE 2 END)
           WHEN v.held THEN 4 WHEN r.ikey IN (SELECT ikey FROM have_keys) THEN 5 ELSE 0 END s0
      FROM raw r LEFT JOIN res v ON v.ikey = r.ikey""", "state before duplicates")
ex("""CREATE TABLE st2 AS SELECT *, CASE WHEN s0 = 0 THEN (CASE WHEN row_number() OVER (PARTITION BY item_id ORDER BY (CASE src WHEN 'pcqm4mv2' THEN 1 WHEN 'spice' THEN 2 ELSE 3 END), record_id) = 1 THEN 1 ELSE 6 END) ELSE s0 END state FROM st""", "duplicates")
R["state_by_src"] = {"%s/%d" % (a, b): c for a, b, c in ex("SELECT src, state, count(*) FROM st2 GROUP BY 1,2 ORDER BY 1,2").fetchall()}
# --- screens + segments on the winners
SC = S.Screener(S.B + "/screen-v1")
SECRET = [re.compile(p, re.I) for p in [r"BEGIN [A-Z ]*PRIVATE KEY", r"\b(password|passwd|pwd|secret|api[_-]?ikey|token)\s*[=:]\s*\S", r"\bAKIA[0-9A-Z]{16}\b", r"bearer\s+[A-Za-z0-9+/=_-]{40,}"]]
LIC = {"pcqm4mv2": "pcqm4mv2", "lbdd": "lbdd", "spice": "spice"}
drop = {}; segstat = {}; nseg = {}
cur = con.execute("""SELECT s.src, s.record_id, s.item_id, s.ns, s.anchor_value, s.base_sha256, s.base_recipe, s.rv, s.split, s.n_atoms, s.n_heavy, s.n_kept, s.n_conf, r.text
      FROM st2 s JOIN raw r USING (record_id) WHERE s.state = 1 ORDER BY s.src, s.item_id""")
buf = {}; t1 = time.time()
def flush(src):
    rows = buf.pop(src, [])
    if not rows: return
    d = "%s/seg/conformer3d-%s" % (out, src); os.makedirs(d, exist_ok=True); n = nseg.get(src, 0); nseg[src] = n + 1
    fin = "%s/part-%04d.parquet" % (d, n); pq.write_table(pa.Table.from_pylist(rows), fin + ".tmp", compression="zstd"); os.replace(fin + ".tmp", fin)
while True:
    batch = cur.fetchmany(50000)
    if not batch: break
    for src, rid, item_id, ns, av, bsha, brec, rv, split, na, nh, nk, nc, text in batch:
        r = SC.text(text); s = segstat.setdefault(src, dict(rendered=0, bytes=0, atoms=0, heavy=0, kept=0, truncated=0, text13=0, secret=0))
        if r is not None and r[0] == "HIT_EXACT": s["text13"] += 1; drop[rid] = 7; continue
        if any(p.search(text) for p in SECRET): s["secret"] += 1; drop[rid] = 8; continue
        b = text.encode(); s["rendered"] += 1; s["bytes"] += len(b); s["atoms"] += na; s["heavy"] += nh; s["kept"] += nk; s["truncated"] += int(nh > Q.MAX_HEAVY)
        buf.setdefault(src, []).append(dict(item_id=item_id, anchor_ns=ns, anchor_value=av, kind="conformer3d", base_sha256=bsha, base_recipe=brec, base_recipe_version=str(rv), append_text=text,
            append_sha256=Q.sha256_hex(b), n_bytes=len(b), split=split, evidence_level=3, license_id=LIC[src], src_dataset=src, src_record_id=rid, match_level="full", n_atoms=na, n_heavy=nh,
            n_kept=nk, n_conf_in_record=nc, truncated=bool(nh > Q.MAX_HEAVY), build_id=Q.BUILD_ID, seed=Q.SEED))
        if len(buf[src]) >= 200000: flush(src)
for src in list(buf): flush(src)
R["segment_stats"] = segstat; R["screen_seconds"] = round(time.time() - t1, 1)
con.execute("CREATE TABLE dropt(record_id VARCHAR, s INTEGER)")
if drop: con.executemany("INSERT INTO dropt VALUES (?,?)", list(drop.items()))
ex("CREATE TABLE fin AS SELECT st2.src, st2.record_id, coalesce(d.s, st2.state)::TINYINT state FROM st2 LEFT JOIN dropt d USING (record_id)")
for src in Q.SRCRANK:
    d = "%s/ledger/%s" % (out, src); os.makedirs(d, exist_ok=True)
    con.execute("COPY (SELECT record_id, state FROM fin WHERE src = '%s' ORDER BY record_id) TO '%s/part-0000.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)" % (src, d))
R["ledger_by_src"] = {"%s/%d" % (a, b): c for a, b, c in ex("SELECT src, state, count(*) FROM fin GROUP BY 1,2 ORDER BY 1,2").fetchall()}
R["ledger_rows"] = {s: ex("SELECT count(*) FROM fin WHERE src='%s'" % s).fetchone()[0] for s in Q.SRCRANK}
# keys: new molecules (distinct item) per source and overlap facts for the Answer
R["items_with_row"] = ex("SELECT count(DISTINCT item_id) FROM st2 WHERE state = 1").fetchone()[0]
R["records_with_item_any"] = ex("SELECT src, count(*) FROM st2 WHERE has_item GROUP BY 1 ORDER BY 1").fetchall()
R["records_with_item_has_geometry_or_not"] = {"%s/%s" % (a, b): c for a, b, c in ex("SELECT src, (ikey IN (SELECT ikey FROM have_keys)), count(*) FROM st2 WHERE has_item AND state NOT IN (9,11,12) GROUP BY 1,2 ORDER BY 1,2").fetchall()}
R["distinct_keys_with_item_by_src"] = {a: b for a, b in ex("SELECT src, count(DISTINCT ikey) FROM st2 WHERE has_item GROUP BY 1 ORDER BY 1").fetchall()}
R["distinct_keys_by_src"] = {a: b for a, b in ex("SELECT src, count(DISTINCT ikey) FROM st2 WHERE ikey IS NOT NULL AND ikey <> '' GROUP BY 1 ORDER BY 1").fetchall()}
R["seconds"] = round(time.time() - T0, 1)
json.dump(R, open(out + "/stats/join.json", "w"), indent=1, default=str); print(json.dumps(R, default=str)[:3000])
