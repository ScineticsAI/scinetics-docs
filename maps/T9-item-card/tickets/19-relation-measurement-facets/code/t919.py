"""T9-19 shared helpers. Read-only inputs: v2 L1 catalog (explicit path) and the packs of earlier tickets. Outputs only under OUT (nas6)."""
import glob, hashlib, json, os
import pyarrow as pa, pyarrow.parquet as pq

SEED = 20261112
CATDIR = "/nas/nas8/users/wzc/datasets/_catalog/l1-20261101"            # v2 catalog; none of the four groups is in the v3 draft (checked: 0 rows)
V3_CATALOG = "/nas/nas3/users/wzc/datasets/_catalog-v3-draft"
OUT = os.environ.get("T919_OUT", "/nas/nas6/users/wzc/datasets/training-items-v1/t9-19-relmeas-20261112")
BUILD_ID = "t9-19-relmeas-20261112"
REL = os.environ.get("T919_REL") == "1"      # released segment: records the isolation register used to hold (additive, own output root)
MAIN = os.environ.get("T919_MAIN", "/nas/nas6/users/wzc/datasets/training-items-v1/t9-19-relmeas-20261112")
HOLD_STATES = ("protected_sequence", "protected_molecule", "isolation_hold_item")
PY = "/nas/nas8/users/wzc/envs/scinetics-data/bin/python"
CPD = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111"
BDB = "/nas/nas5/users/wzc/datasets/bindingdb/l1/20261102-schema-v2-scale-slim-v1/input-dd2f84a99f8e94f5b248"
PROT_PACK = "/nas/nas3/users/wzc/datasets/training-items-v1/prot-pack-s20261111"
B0, B1 = "<|prot_aa_start|>", "<|prot_aa_end|>"


def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode("utf-8")).hexdigest()


def catalog(group):
    return pq.read_table(f"{CATDIR}/{group}.parquet", columns=["key", "source_uri", "output", "records"]).to_pylist()


def part_files(o):
    fs = sorted(glob.glob(o + "/records/part-*.parquet"))
    return fs or sorted(glob.glob(o + "/**/records/*.parquet", recursive=True))


def fields_of(p):
    """row dict of a table record payload (jglaser/aseq: payload itself; epistasis csv: payload['fields'] when present)"""
    if isinstance(p, dict) and isinstance(p.get("fields"), dict):
        return p["fields"]
    return p


def write_atomic(table, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    tmp = dst + ".tmp%d" % os.getpid()
    pq.write_table(table, tmp, compression="zstd")
    os.replace(tmp, dst)


def write_json(obj, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    tmp = dst + ".tmp%d" % os.getpid()
    json.dump(obj, open(tmp, "w"), indent=1, default=str)
    os.replace(tmp, dst)


def wrapped_sha(seq):
    """sha256 of the rendered protein-sequence line as the T9-04 registry hashes it"""
    d = hashlib.sha256((B0 + seq + B1).encode()).digest()
    return d.hex()


def split_of(ns, value):
    b = int(sha("item-split|%s:%s" % (ns, value))[:8], 16) % 10000
    return "test" if b < 50 else "dev" if b < 100 else "train"


_RD = None


def smiles_key(smi):
    global _RD
    if _RD is None:
        from rdkit import Chem, RDLogger
        from rdkit.Chem import inchi
        RDLogger.DisableLog("rdApp.*")
        _RD = (Chem, inchi)
    if not smi:
        return ""
    Chem, inchi = _RD
    try:
        m = Chem.MolFromSmiles(smi)
        return (inchi.MolToInchiKey(m) or "") if m is not None else ""
    except Exception:
        return ""


def is_protein_seq_col(name):
    n = name.lower()
    return "seq" in n and "dna" not in n and "ordinal" not in n and "header" not in n and "start" not in n and "end" not in n


NB_KB = 64
KB = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-09-zinc20-20261111/kb"        # ZINC20 key table (hashed full InChIKey), read-only


def h128(key):
    d = hashlib.blake2b(key.encode(), digest_size=16).digest()
    return int.from_bytes(d[:8], "little"), int.from_bytes(d[8:], "little")


import re as _re
DOMAIN_COLS = ["WT_name", "pdb_id", "pdb_name", "PDB_ID", "name", "dboule_mut_name", "description"]


def domain_key(fields):
    """protein-domain key of a stability-table row: first non-empty of DOMAIN_COLS; text before '.pdb' when present; 4-character PDB codes upper-cased"""
    for c in DOMAIN_COLS:
        v = fields.get(c)
        if v is None or str(v).strip() == "": continue
        v = str(v).strip()
        if ".pdb" in v: v = v.split(".pdb")[0]
        if _re.fullmatch(r"[0-9][A-Za-z0-9]{3}", v): v = v.upper()
        if v: return v
    return ""
