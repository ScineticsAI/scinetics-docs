"""T9-09 ZINC20 helpers (pure functions + unit listing). Recipe zinc-pack v1 defined here."""
import glob, hashlib, os, re, sys
import pyarrow as pa, pyarrow.parquet as pq
C = "/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/zinc20-2d.parquet"
OUT = os.environ.get("T909_OUT", "/nas/nas6/users/wzc/datasets/training-items-v1/t9-09-zinc20-20261111")
SEED = 20261111
NB = 64          # key buckets
NG = 32          # tranche groups for status files
SMI_B, SMI_E = "<|mol_smi_start|>", "<|mol_smi_end|>"
RECIPE_ID, RECIPE_VERSION = "zinc-pack", 1


def tranches():
    """list of dict(tid, base, tranche, smi_out, txt_out, txt_key, smi_n, txt_n) sorted by base; tid = index."""
    rows = pq.read_table(C, columns=["key", "source_uri", "output", "records"]).to_pylist()
    m = {}
    for r in rows:
        b, e = r["source_uri"].rsplit(".", 1)
        m.setdefault(b, {})[e] = r
    out = []
    for tid, b in enumerate(sorted(m)):
        s, t = m[b]["smi"], m[b]["txt"]
        out.append(dict(tid=tid, base=b, tranche=b.split("/raw/2D/")[1], smi_out=s["output"], txt_out=t["output"], txt_key=t["key"], smi_key=s["key"], smi_n=int(s["records"]), txt_n=int(t["records"])))
    return out


def parts(o):
    return sorted(glob.glob(o + "/records/part-*.parquet"))


def read_txt(o):
    """-> dict of lists (ordinal, zinc_id, smiles, inchikey, mwt, logp, reactive, purchasable, tranche_name, features) in file order."""
    cols = {k: [] for k in ["ordinal", "zinc_id", "smiles", "inchikey", "mwt", "logp", "reactive", "purchasable", "tranche_name", "features"]}
    for fp in parts(o):
        t = pq.read_table(fp, columns=["ordinal", "payload"])
        f = t["payload"].combine_chunks().field("fields")
        cols["ordinal"] += t["ordinal"].to_pylist()
        for k in cols:
            if k != "ordinal":
                cols[k] += f.field(k).to_pylist()
    return cols


def read_smi(o):
    ids, smi, ords = [], [], []
    for fp in parts(o):
        t = pq.read_table(fp, columns=["ordinal", "payload"])
        p = t["payload"].combine_chunks()
        ords += t["ordinal"].to_pylist(); ids += p.field("source_record_id").to_pylist(); smi += p.field("smiles").to_pylist()
    return ords, ids, smi


def h128(key):
    d = hashlib.blake2b(key.encode(), digest_size=16).digest()
    return int.from_bytes(d[:8], "little"), int.from_bytes(d[8:], "little")


def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode("utf-8")).hexdigest()


def split_of(key):
    b = int(sha("item-split|inchikey:%s" % key)[:8], 16) % 10000
    return "test" if b < 50 else "dev" if b < 100 else "train"


def fmt_num(x):
    return "" if x is None else repr(x) if isinstance(x, float) else str(x)


def render(zinc_id, key, smiles, mwt, logp, reactive, purchasable, tranche_name, features):
    """recipe zinc-pack v1; B body ends with one newline."""
    L = ["Compound: ZINC" + str(zinc_id), "ZINC ID: " + str(zinc_id), "InChIKey: " + key]
    if tranche_name: L.append("ZINC tranche: " + tranche_name)
    props = []
    if mwt is not None: props.append("molecular weight %s" % fmt_num(mwt))
    if logp is not None: props.append("logP %s" % fmt_num(logp))
    if reactive not in (None, ""): props.append("reactive code %s" % reactive)
    if purchasable not in (None, ""): props.append("purchasable code %s" % purchasable)
    if props: L.append("Library properties (ZINC20): " + "; ".join(props) + ".")
    if features: L.append("Features: " + re.sub(r"\s+", " ", features).strip())
    L.append("SMILES:")
    L.append(SMI_B + smiles + SMI_E)
    return "\n".join(L) + "\n"
