"""T9-20 shared helpers. Reuses the T9-16 conformer row format (t9-16 code/t16lib.py: fx_py, caps, hashing) without copying it."""
import os, sys
T16 = "/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/16-structure-complex-relations/code"
sys.path.insert(0, T16)
import t16lib as L16
from decimal import Decimal, ROUND_HALF_UP

SEED = 20261112
BUILD_ID = "t9-20-qm-facets-20261112"
OUT = os.environ.get("T920_OUT", "/nas/nas6/users/wzc/datasets/training-items-v1/t9-20-qm-facets-20261112")
WORK = os.environ.get("T920_WORK", "/nas/nas5/users/wzc/datasets/_t9-20-work")
PY = "/nas/nas8/users/wzc/envs/scinetics-data/bin/python"
MAX_HEAVY = L16.MAX_HEAVY
CAT = "/nas/nas3/users/wzc/datasets/_catalog-v3-draft"
CAT2 = "/nas/nas8/users/wzc/datasets/_catalog/l1-20261101"
PCQ_KEY = "f9a5cda936297aad567b03853211f6696cf5fa7f5f8481fd31bc25fe7cd9c39f"
PCQ_TOTAL = 3378606
BOHR_TO_A = Decimal("0.529177210903")      # CODATA 2018, bohr -> Angstrom (SPICE coordinates are stored in bohr: record attrs)
SRCRANK = {"pcqm4mv2": 1, "spice": 2, "lbdd": 3}
SRCLABEL = {"pcqm4mv2": "PCQM4Mv2", "spice": "SPICE 2.0.1", "lbdd": "LBDD"}
HYD = ("H", "D", "T")
STATES = {1: "rendered", 2: "no_item_full_key", 3: "conn_only_not_attached", 4: "held_item", 5: "has_geometry", 6: "duplicate_anchor",
          7: "screen_text13", 8: "screen_secret", 9: "protected_key", 11: "bad_record", 12: "multi_component"}
fx_py = L16.fx_py
sha256_hex = L16.sha256_hex


def c4(s):
    """coordinate text -> integer with 4 decimals; error if the text has more than 4 decimals"""
    q = Decimal(s.strip()).scaleb(4)
    if q != q.to_integral_value():
        raise ValueError("more than 4 decimals: " + s)
    return int(q)


def parse_molblock(txt):
    """V2000 mol block text -> (n_atoms, n_bonds, [(element, xi, yi, zi)]) with 4-decimal integer coordinates"""
    lines = txt.replace("\r\n", "\n").split("\n")
    cl = lines[3]
    if "V2000" not in cl:
        raise ValueError("not V2000")
    na, nb = int(cl[0:3]), int(cl[3:6])
    atoms = []
    for ln in lines[4:4 + na]:
        atoms.append((ln[31:34].strip(), c4(ln[0:10]), c4(ln[10:20]), c4(ln[20:30])))
    if len(atoms) != na:
        raise ValueError("atom count")
    return na, nb, atoms


def section_text(label, atoms, extra_header, cap=MAX_HEAVY):
    """atoms: [(element, x4, y4, z4)] in record order. Returns (text, n_atoms, n_heavy, n_kept)."""
    heavy = [a for a in atoms if a[0] not in HYD]
    kept = heavy[:cap]
    t = "3D conformer (%s; computed, not measured):\n%s\nHeavy-atom coordinates (Angstrom; hydrogens omitted; element x y z):\n" % (label, extra_header)
    t += "".join("%s %s %s %s\n" % (e, fx_py(x), fx_py(y), fx_py(z)) for e, x, y, z in kept)
    if len(heavy) > cap:
        t += "(%d more heavy atoms omitted)\n" % (len(heavy) - cap)
    return t, len(atoms), len(heavy), len(kept)


def fx_bohr(v):
    """float (bohr, from float32 storage) -> Angstrom text with 3 decimals, half away from zero, no negative zero. Exact Decimal arithmetic."""
    q = (Decimal(float(v)) * BOHR_TO_A).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)
    s = format(q, "f")
    return "0.000" if s in ("-0.000",) else s
