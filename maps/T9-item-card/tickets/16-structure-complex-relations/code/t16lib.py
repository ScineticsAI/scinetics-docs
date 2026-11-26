"""T9-16 shared helpers: constants, the coordinate formatting rule (SQL macro and the Python reference), hashing.

Recipe of every facet kind written here is a section APPENDED to the released body of the base item (base body ends with
"\\n"; a section is a block of full lines each ending with "\\n"). Sections never change the base; several sections are
concatenated in the kind order SECTION_ORDER."""
import hashlib, os

SEED = 20261112
OUT = os.environ.get("T916_OUT", "/nas/nas6/users/wzc/datasets/training-items-v1/t9-16-facets-20261112")
BUILD_ID = "t9-16-facets-20261112"
PY = "/nas/nas8/users/wzc/envs/scinetics-data/bin/python"

CPD = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111"
ZINC = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-09-zinc20-20261111"
STRUCT = "/nas/nas6/users/wzc/datasets/training-items-v1/struct-pack-s20261111"
PROT_B = "/nas/nas3/users/wzc/datasets/training-items-v1/prot-pack-s20261111"
PROTECTED = "/nas/nas3/users/wzc/datasets/three-pools-v1/screen-v1/protected"
CATALOG = "/nas/nas3/users/wzc/datasets/_catalog-v3-draft/units.parquet"

# order of the appended sections after the base body (spec: kind order); the numbers are the caps of the recipe
SECTION_ORDER = ["afdb_train", "ppi_interface", "plinder_system", "conformer3d", "qc_b3lyp"]
MAX_HEAVY = 64          # coordinate cap: heavy atoms per conformer section
NB = 256                # anchor buckets for joins


def sha256_hex(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode("utf-8")).hexdigest()


def hash_u32(*parts):
    """deterministic 32-bit hash of the pipe-joined parts (used for the coordinate budget subset and for bucketing)"""
    return int(sha256_hex("|".join(str(p) for p in parts))[:8], 16)


def bucket(key):
    return hash_u32("bucket", key) % NB


# ---- coordinate rule: L1 integer coordinates with `dec` decimals (4 in pubchem-3d and zinc20-3d) -> 3 decimals, half away
# from zero, no negative zero. Pure integer arithmetic so SQL and Python give identical text.
def fx_py(v, dec=4):
    assert dec == 4
    q = (abs(v) + 5) // 10
    return ("-" if v < 0 and q > 0 else "") + "%d.%03d" % (q // 1000, q % 1000)


SQL_MACROS = """
CREATE OR REPLACE MACRO fx(v) AS
  (CASE WHEN v < 0 AND (abs(v) + 5) // 10 > 0 THEN '-' ELSE '' END)
  || (((abs(v) + 5) // 10) // 1000)::VARCHAR || '.' || lpad((((abs(v) + 5) // 10) % 1000)::VARCHAR, 3, '0');
"""


def conformer_lines_py(atoms, cap=MAX_HEAVY):
    """atoms: list of (element, x, y, z) in L1 order, integers with 4 decimals. Returns (lines, n_atoms, n_heavy, n_kept)."""
    heavy = [a for a in atoms if a[0] != "H"]
    kept = heavy[:cap]
    lines = ["%s %s %s %s" % (e, fx_py(x), fx_py(y), fx_py(z)) for e, x, y, z in kept]
    return lines, len(atoms), len(heavy), len(kept)


def conformer_block(header, lines, n_heavy, cap=MAX_HEAVY):
    """header: str (full line without newline). Returns the section text."""
    t = header + "\n" + "".join(l + "\n" for l in lines)
    if n_heavy > cap:
        t += "(%d more heavy atoms omitted)\n" % (n_heavy - cap)
    return t
