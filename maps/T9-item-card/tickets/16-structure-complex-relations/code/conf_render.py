"""P3 of the conformer3d facet: render the section text of the selected records and write the segment.
usage: conf_render.py DATASET WORK OUT [shard_index shard_count]
Inputs: WORK/sel/<DATASET>.parquet (conf_select.py), L1 v3 units (atoms, text family; catalog path in t16lib.CATALOG).
Output: OUT/seg/conformer3d-<DATASET>/<unit_id>.parquet (one file per unit with selected records; tmp + rename; existing files skipped).
Section text (every number from the record, coordinates rounded by the integer rule in t16lib):
 3D conformer (<PubChem|ZINC20>; computed, not measured):
 Atoms: <n> (<h> heavy); bonds: <b>[; MMFF94 energy: <e>; shape volume: <v>; effective rotors: <r>; conformer ID: <id>]
 Heavy-atom coordinates (Angstrom; hydrogens omitted; element x y z):
 <element> <x> <y> <z>          at most 64 lines (heavy atoms in L1 atom order; H, D, T are hydrogens)
 (<k> more heavy atoms omitted)  when more than 64 heavy atoms
Screens on every rendered text: screen-v1 text13 (HIT_EXACT drops the facet and is counted), secret patterns (counts only)."""
import duckdb, glob, json, os, re, sys, time
import pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t16lib as L
sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
from ops.pool_mvp_v1 import screen_v1 as S

ds, work, out = sys.argv[1:4]
TAG = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4].startswith("band") else ""
si = int(sys.argv[4]) if len(sys.argv) > 4 and not TAG else int(os.environ.get("RESOURCE_SHARD_INDEX", 0))
sc = int(sys.argv[5]) if len(sys.argv) > 5 and not TAG else int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
SELN = ds + ("-" + TAG if TAG else "")
kind = "conformer3d"; SD = "%s/seg/conformer3d-%s" % (out, SELN); os.makedirs(SD, exist_ok=True); os.makedirs(out + "/stats", exist_ok=True)
SRC = {"pubchem-3d": "PubChem", "zinc20-3d": "ZINC20"}[ds]; LIC = {"pubchem-3d": "pubchem", "zinc20-3d": "zinc20"}[ds]
SECRET = [re.compile(p, re.I) for p in [r"BEGIN [A-Z ]*PRIVATE KEY", r"\b(password|passwd|pwd|secret|api[_-]?key|token)\s*[=:]\s*\S", r"\bAKIA[0-9A-Z]{16}\b", r"bearer\s+[A-Za-z0-9+/=_-]{40,}"]]
THREADS = int(os.environ.get("T916_THREADS", 2)); MEM = os.environ.get("T916_MEM", "8GB")
units = {r["unit_id"]: r["v3_unit"] for r in pq.read_table(L.CATALOG, columns=["unit_id", "dataset", "v3_unit"]).to_pylist() if r["dataset"] == ds}
con = duckdb.connect(); os.makedirs(work + "/_tmp/p%d" % os.getpid(), exist_ok=True); con.execute("PRAGMA temp_directory='%s/_tmp/p%d'" % (work, os.getpid())); con.execute("PRAGMA threads=%d; PRAGMA memory_limit='%s'" % (THREADS, MEM)); con.execute(L.SQL_MACROS)
sel_units = [r[0] for r in con.execute("SELECT DISTINCT unit_id FROM read_parquet('%s/sel/%s.parquet') ORDER BY 1" % (work, SELN)).fetchall()]
SC = S.Screener(S.B + "/screen-v1")
TAGS = ["PUBCHEM_MMFF94_ENERGY", "PUBCHEM_SHAPE_VOLUME", "PUBCHEM_EFFECTIVE_ROTOR_COUNT", "PUBCHEM_CONFORMER_ID"]
st = dict(units=0, rendered=0, screen_text13=0, screen_secret=0, bytes=0, atoms=0, heavy=0, kept=0, truncated=0)
for k, uid in enumerate(sel_units):
    if k % sc != si:
        continue
    fin = "%s/%s.parquet" % (SD, uid)
    if os.path.exists(fin):
        continue
    u = units[uid]; t0 = time.time()
    con.execute("CREATE OR REPLACE TEMP TABLE s AS SELECT * FROM read_parquet('%s/sel/%s.parquet') WHERE unit_id = '%s'" % (work, SELN, uid))
    con.execute("""CREATE OR REPLACE TEMP TABLE a AS SELECT record_id, child_ordinal, element, x, y, z, (element NOT IN ('H','D','T')) hv FROM read_parquet('%s/atoms/part-*.parquet')
        SEMI JOIN s USING (record_id)""" % u)
    con.execute("""CREATE OR REPLACE TEMP TABLE c AS SELECT record_id, count(*) n_atoms, count(*) FILTER (WHERE hv) n_heavy,
        string_agg(element || ' ' || fx(x) || ' ' || fx(y) || ' ' || fx(z), chr(10) ORDER BY child_ordinal) FILTER (WHERE hv AND rk <= %d) coords, count(*) FILTER (WHERE hv AND rk <= %d) n_kept
        FROM (SELECT *, sum(hv::INTEGER) OVER (PARTITION BY record_id ORDER BY child_ordinal) rk FROM a) GROUP BY record_id""" % (L.MAX_HEAVY, L.MAX_HEAVY))
    if ds == "pubchem-3d":
        con.execute("""CREATE OR REPLACE TEMP TABLE pr AS SELECT i.record_id, %s FROM read_parquet('%s/text/part-*.parquet') t JOIN read_parquet('%s/index.parquet') i ON i.unit_row = t.unit_row
            WHERE i.record_id IN (SELECT record_id FROM s)""" % (", ".join("list_filter(t.properties, p -> p.tag = '%s')[1].value AS p%d" % (tg, j) for j, tg in enumerate(TAGS)), u, u))
        con.execute("CREATE OR REPLACE TEMP TABLE nb AS SELECT record_id, n_bonds FROM read_parquet('%s/raw/map/%s/%s.parquet')" % (work, ds, uid))
        hdr = """'Atoms: ' || c.n_atoms || ' (' || c.n_heavy || ' heavy); bonds: ' || nb.n_bonds
            || coalesce('; MMFF94 energy: ' || pr.p0, '') || coalesce('; shape volume: ' || pr.p1, '') || coalesce('; effective rotors: ' || pr.p2, '') || coalesce('; conformer ID: ' || pr.p3, '')"""
        join = "LEFT JOIN pr ON pr.record_id = s.record_id LEFT JOIN nb ON nb.record_id = s.record_id"
    else:
        con.execute("CREATE OR REPLACE TEMP TABLE nb AS SELECT record_id, n_bonds FROM read_parquet('%s/raw/map/%s/%s.parquet')" % (work, ds, uid))
        hdr = "'Atoms: ' || c.n_atoms || ' (' || c.n_heavy || ' heavy); bonds: ' || nb.n_bonds"
        join = "LEFT JOIN nb ON nb.record_id = s.record_id"
    rows = con.execute("""SELECT s.record_id, s.item_id, s.ns, s.anchor_value, s.base_sha256, s.base_recipe, s.rv, s.split, c.n_atoms, c.n_heavy, c.n_kept,
        '3D conformer (%s; computed, not measured):' || chr(10) || %s || chr(10) || 'Heavy-atom coordinates (Angstrom; hydrogens omitted; element x y z):' || chr(10) || coalesce(c.coords, '') || chr(10)
        FROM s LEFT JOIN c ON c.record_id = s.record_id %s ORDER BY s.unit_row""" % (SRC, hdr, join)).fetchall()
    seg = []
    for rid, item_id, ns, av, bsha, brec, rv, split, na, nh, nk, t in rows:
        if na is None:
            continue
        if nh > L.MAX_HEAVY:
            t += "(%d more heavy atoms omitted)\n" % (nh - L.MAX_HEAVY)
        r = SC.text(t)
        if r is not None and r[0] == "HIT_EXACT": st["screen_text13"] += 1; continue
        if any(p.search(t) for p in SECRET): st["screen_secret"] += 1; continue
        b = t.encode()
        st["rendered"] += 1; st["bytes"] += len(b); st["atoms"] += na; st["heavy"] += nh; st["kept"] += nk; st["truncated"] += int(nh > L.MAX_HEAVY)
        seg.append(dict(item_id=item_id, anchor_ns=ns, anchor_value=av, kind=kind, base_sha256=bsha, base_recipe=brec, base_recipe_version=rv, append_text=t, append_sha256=L.sha256_hex(b),
                        n_bytes=len(b), split=split, evidence_level=3, license_id=LIC, src_dataset=ds, src_record_id=rid, n_atoms=na, n_heavy=nh, n_kept=nk, truncated=bool(nh > L.MAX_HEAVY),
                        build_id=L.BUILD_ID, seed=L.SEED))
    pq.write_table(pa.Table.from_pylist(seg) if seg else pa.table({"item_id": pa.array([], pa.string())}), fin + ".tmp", compression="zstd"); os.replace(fin + ".tmp", fin)
    st["units"] += 1
    print(uid, len(rows), len(seg), round(time.time() - t0, 1), flush=True)
json.dump(st, open("%s/stats/conf_render-%s-%02d.json" % (out, SELN, si), "w"))
