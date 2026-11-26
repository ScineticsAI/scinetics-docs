"""Reviewer replay of qc_b3lyp: own composer (own element table, own formatting) from reader.read_record; base-body hash check against the pack's body store. Counts only."""
import os, sys, json, hashlib, random, glob, time
os.environ["L1_V3_CATALOG"] = "/nas/nas3/users/wzc/datasets/_catalog-v3-draft"
sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import duckdb
from decimal import Decimal, ROUND_HALF_EVEN, ROUND_HALF_UP
from ops.l1_v3 import reader as RD
O = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-16-facets-20261112"
C = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111"
OUT = sys.argv[1]
SYM = "X H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn".split()
con = duckdb.connect(); con.execute("PRAGMA threads=4; PRAGMA memory_limit='16GB'")
R = {"reader_catalog": getattr(RD, "CATALOG", None)}
rows = con.execute("SELECT item_id, src_record_id, append_text, base_sha256, n_heavy, anchor_value FROM read_parquet('%s/seg/qc_b3lyp/*.parquet') USING SAMPLE reservoir(400 ROWS) REPEATABLE (5)" % O).fetchall()
big = con.execute("SELECT item_id, src_record_id, append_text, base_sha256, n_heavy, anchor_value FROM read_parquet('%s/seg/qc_b3lyp/*.parquet') WHERE n_heavy>64 USING SAMPLE reservoir(100 ROWS) REPEATABLE (6)" % O).fetchall()
rows = rows + big
def f3(x, mode):
    d = Decimal(repr(float(x)))
    q = d.quantize(Decimal("0.001"), rounding=mode)
    s = format(q, "f")
    return "0.000" if s == "-0.000" else s
def f4(x): return "%.4f" % float(x)
def compose(d, mode=ROUND_HALF_EVEN):
    a = d["atoms"]; z = a["elements"]["number"]; xyz = a["coords"]["3d"]; n = len(z); p = d["properties"]
    heavy = [i for i, e in enumerate(z) if e != 1]
    ls = []
    for i in heavy[:64]:
        ls.append("%s %s %s %s" % (SYM[z[i]], *[f3(xyz[3 * i + k], mode) for k in range(3)]))
    e = p["energy"]
    t = "Quantum chemistry (PubChemQC B3LYP/6-31G*, geometry optimised; computed, not measured):\n"
    t += "Atoms: %d (%d heavy); charge %s; multiplicity %s; basis functions %s; optimisation converged: %s\n" % (n, len(heavy), p["charge"], p["multiplicity"], p["orbitals"]["basis number"], d["optimization"]["done"])
    t += "Total energy: %s eV; HOMO: %s eV; HOMO-LUMO gap: %s eV; total dipole moment: %s\n" % (f4(e["total"]), f4(e["alpha"]["homo"]), f4(e["alpha"]["gap"]), f4(p["total dipole moment"]))
    t += "Optimised heavy-atom coordinates (Angstrom; hydrogens omitted; element x y z):\n" + "".join(l + "\n" for l in ls)
    if len(heavy) > 64: t += "(%d more heavy atoms omitted)\n" % (len(heavy) - 64)
    return t, len(heavy)
ok = bad = tie = 0; badids = []; basebad = 0; basechk = 0; cidbad = 0; ikbad = 0
for iid, rid, txt, bsha, nh, anchor in rows:
    rec = RD.read_record(rid, columns=["payload"]); p = rec["payload"]
    if not isinstance(p, dict):
        import ast; p = ast.literal_eval(p)
    if str(p["cid"]) != anchor: cidbad += 1
    d = json.loads(p["data"])
    t, h = compose(d)
    t2, _ = compose(d, ROUND_HALF_UP)
    if t != t2: tie += 1
    if t == txt and hashlib.sha256(t.encode()).hexdigest() != "": ok += 1
    else: bad += 1; badids.append(iid)
R["replay"] = dict(n=len(rows), identical=ok, differ=bad, differ_ids=badids[:5], n_gt64=len(big), cid_field_ne_anchor=cidbad, half_up_vs_half_even_text_differs=tie)
# base body hash vs pack body store, 150 items
ids = [r[0] for r in rows[:150]]
meta = con.execute("SELECT item_id, content_sha256, l1_unit_id, n_chunks FROM read_parquet('%s/items/build3/*.parquet') WHERE item_id IN (%s)" % (C, ",".join("'%s'" % i for i in ids))).fetchall()
mp = {m[0]: m for m in meta}; R["base_meta_found"] = len(meta); R["base_n_chunks_gt1"] = sum(1 for m in meta if (m[3] or 1) > 1)
files = glob.glob(C + "/bodies/*/*.parquet"); R["body_files"] = len(files)
byu = {os.path.basename(f)[:-8]: f for f in files}
found = 0; hok = 0; miss_unit = 0
for iid, ch, unit, nc in meta:
    fu = byu.get("u" + str(unit)) or byu.get(str(unit))
    if not fu:
        miss_unit += 1; continue
    r = con.execute("SELECT body FROM read_parquet(?) WHERE item_id=?", [fu, iid]).fetchone()
    if r:
        found += 1; hok += int(hashlib.sha256(r[0].encode()).hexdigest() == ch)
R["base_body_check"] = dict(tested=len(meta), found_body=found, sha_equals_content_sha256=hok, unit_file_not_found=miss_unit)
json.dump(R, open(OUT, "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
