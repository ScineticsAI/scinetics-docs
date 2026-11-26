"""T9-11 shared helpers. Output dir OUT on nas6. Read-only inputs: L1 v2 output dirs named in the L1 catalog, T9-05 / T9-09 key tables."""
import glob, hashlib, json, os
import numpy as np
import pyarrow as pa, pyarrow.parquet as pq

CATDIR = "/nas/nas8/users/wzc/datasets/_catalog/l1-20261101"
OUT = os.environ.get("T911_OUT", "/nas/nas6/users/wzc/datasets/training-items-v1/t9-11-small-20261111")
PC = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-09-zinc20-20261111/pc"      # PubChem pack keys: h1,h2,cid (128-bit digest of full InChIKey), 64 buckets
KB = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-09-zinc20-20261111/kb"      # ZINC20 .txt keys: h1,h2,tid,ord, 64 buckets
PROT = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111/patch/isolation_hold/protected_keys.parquet"   # T1-18 molecules, RDKit full InChIKeys
SEED = 20261111
NB = 64


def h128(key):
    d = hashlib.blake2b(key.encode(), digest_size=16).digest()
    return int.from_bytes(d[:8], "little"), int.from_bytes(d[8:], "little")


def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode("utf-8")).hexdigest()


def split_of(key):
    b = int(sha("item-split|inchikey:%s" % key)[:8], 16) % 10000
    return "test" if b < 50 else "dev" if b < 100 else "train"


def catalog(group):
    return pq.read_table(f"{CATDIR}/{group}.parquet", columns=["key", "source_uri", "output", "records"]).to_pylist()


def part_files(o):
    fs = sorted(glob.glob(o + "/records/part-*.parquet"))
    return fs or sorted(glob.glob(o + "/**/records/*.parquet", recursive=True))


_RD = None


def rd():
    global _RD
    if _RD is None:
        from rdkit import Chem, RDLogger
        from rdkit.Chem import inchi
        RDLogger.DisableLog("rdApp.*")
        _RD = (Chem, inchi)
    return _RD


def smiles_key(smi):
    """full InChIKey of a SMILES (RDKit) or '' when it does not parse / has no key."""
    if not smi:
        return ""
    Chem, inchi = rd()
    try:
        m = Chem.MolFromSmiles(smi)
        if m is None:
            return ""
        return inchi.MolToInchiKey(m) or ""
    except Exception:
        return ""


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
