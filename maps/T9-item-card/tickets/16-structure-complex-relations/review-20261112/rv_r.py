import os, sys, json, glob, re, random, time
os.environ["L1_V3_CATALOG"] = "/nas/nas3/users/wzc/datasets/_catalog-v3-draft"
sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import duckdb
from decimal import Decimal, ROUND_HALF_UP
from ops.l1_v3 import reader as RD
from ops.pool_mvp_v1 import screen_v1 as S
O = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-16-facets-20261112"; OUT = sys.argv[1]; R = {}; t0 = time.time()
con = duckdb.connect(); con.execute("PRAGMA threads=8; PRAGMA memory_limit='40GB'")
sf = glob.glob(O + "/seg/conformer3d-pubchem-3d/*.parquet"); R["seg_files"] = len(sf)
q = "SELECT item_id, src_record_id, append_text, n_heavy, anchor_value FROM read_parquet(%r)" % sf
rows = con.execute(q + " USING SAMPLE reservoir(300 ROWS) REPEATABLE (41)").fetchall()
big = con.execute(q + " WHERE n_heavy > 64 USING SAMPLE reservoir(100 ROWS) REPEATABLE (42)").fetchall()
R["rows_gt64_available"] = con.execute("SELECT count(*) FROM read_parquet(%r) WHERE n_heavy > 64" % sf).fetchone()[0]
def r3(v):  # v: integer with 4 implied decimals
    d = (Decimal(int(v)) / Decimal(10000)).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)  # half away from zero
    s = format(d, "f"); return "0.000" if s in ("-0.000",) else s
ok = bad = 0; types = set(); bd = []
for iid, rid, txt, nh, cid in rows + big:
    rec = RD.read_record(rid); at = RD.children(rid, "atoms").to_pydict()
    types.add(type(at["x"][0]).__name__)
    atoms = list(zip(at["element"], at["x"], at["y"], at["z"]))
    heavy = [a for a in atoms if a[0] not in ("H", "D", "T")]
    pr = {p["tag"]: p["value"] for p in (rec.get("properties") or [])}
    h = "Atoms: %d (%d heavy); bonds: %s" % (len(atoms), len(heavy), rec["n_bonds"])
    for lab, tg in (("MMFF94 energy", "PUBCHEM_MMFF94_ENERGY"), ("shape volume", "PUBCHEM_SHAPE_VOLUME"), ("effective rotors", "PUBCHEM_EFFECTIVE_ROTOR_COUNT"), ("conformer ID", "PUBCHEM_CONFORMER_ID")):
        if tg in pr: h += "; %s: %s" % (lab, pr[tg])
    t = "3D conformer (PubChem; computed, not measured):\n%s\nHeavy-atom coordinates (Angstrom; hydrogens omitted; element x y z):\n" % h
    t += "".join("%s %s %s %s\n" % (e, r3(x), r3(y), r3(z)) for e, x, y, z in heavy[:64])
    if len(heavy) > 64: t += "(%d more heavy atoms omitted)\n" % (len(heavy) - 64)
    if t == txt and str(rec["source_record_id"]) == cid: ok += 1
    else: bad += 1; bd.append(iid)
R["replay"] = dict(n=len(rows) + len(big), identical=ok, differ=bad, gt64_included=len(big), coordinate_py_types=sorted(types), seeds="41,42")
# sections: text13 positive control, secrets over ALL rows (counts only)
SC = S.Screener(S.B + "/screen-v1"); prot_texts = []; n = 0
for lab, s in S.text_items():
    if len(S.words(s)) < 13: continue
    n += 1
    if n % 40 != 1: continue
    r = SC.text(s)
    if r is not None and r[0] == "HIT_EXACT": prot_texts.append(s)
    if len(prot_texts) >= 200: break
base = [r[2] for r in rows]
R["text13"] = dict(real_hits=sum(1 for t in base if (SC.text(t) or ("",))[0] == "HIT_EXACT"), n=len(base), with_protected_text_appended_hit=sum(1 for i, t in enumerate(base) if (SC.text(t + prot_texts[i % len(prot_texts)]) or ("",))[0] == "HIT_EXACT"))
PAT = [r"(?i)BEGIN [A-Z ]*PRIVATE KEY", r"(?i)\b(password|passwd|pwd|secret|api[_-]?key|token)\s*[=:]\s*\S", r"\bAKIA[0-9A-Z]{16}\b", r"(?i)bearer\s+[A-Za-z0-9+/=_-]{40,}"]
R["secret_hits_all_rows"] = [con.execute("SELECT count(*) FROM read_parquet(%r) WHERE regexp_matches(append_text, ?)" % sf, [p]).fetchone()[0] for p in PAT]
R["nonprintable_rows"] = con.execute(r"SELECT count(*) FROM read_parquet(%r) WHERE regexp_matches(append_text, '[^\x20-\x7e\n]')" % sf).fetchone()[0]
R["section_first_line_variants"] = con.execute("SELECT split_part(append_text, chr(10), 1), count(*) FROM read_parquet(%r) GROUP BY 1" % sf).fetchall()
R["coordinate_line_shape_bad_rows"] = con.execute(r"SELECT count(*) FROM read_parquet(%r) WHERE regexp_matches(append_text, '\n[A-Za-z]{1,2} -?[0-9]+\.[0-9]{3} -?[0-9]+\.[0-9]{3} -?[0-9]+\.[0-9]{3}\n') = false AND n_kept > 0" % sf).fetchone()[0]
R["negative_zero_rows"] = con.execute(r"SELECT count(*) FROM read_parquet(%r) WHERE regexp_matches(append_text, ' -0\.000')" % sf).fetchone()[0]
R["seconds"] = round(time.time() - t0, 1)
json.dump(R, open(OUT, "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
