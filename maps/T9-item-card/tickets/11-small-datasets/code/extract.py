"""T9-11 stage E: read the small groups' L1 v2 records (read-only), compute RDKit full InChIKey for SMILES-bearing rows and sequence hashes,
write OUT/rec/<group>/<tag>.parquet (rerun-safe: existing outputs skipped). Shards by RESOURCE_SHARD_INDEX/COUNT over the task list, Pool over RESOURCE_CPU_CORES.
Groups: lbdd (the 3 MOSES csv; molblock files only counted), mnet (source-42887feb0c12, 15 csv), jglaser (both copies; ligand key + protein sequence-line hash),
        epi (protein-epistasis csv members with sequence columns), aseq (open-alphaseq: sequence columns)."""
import hashlib, json, os, sys, time
from multiprocessing import Pool
import numpy as np
import pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

B0, B1 = "<|prot_aa_start|>", "<|prot_aa_end|>"
MNET_SMI = ["smiles", "mol", "smile", "canonical_smiles"]


def tasks():
    T = []
    for r in C.catalog("lbdd"):
        b = os.path.basename(r["source_uri"])
        if b in ("moses-test-scaffolds.csv.gz", "moses-test.csv.gz", "moses-train.csv.gz") and r["output"].find("recovered") < 0 and b != "moses-train.csv.gz" or (b == "moses-train.csv.gz" and "recovered-sources" in r["source_uri"]):
            for f in C.part_files(r["output"]):
                T.append(("lbdd", b, r["key"], f))
    for r in C.catalog("source-42887feb0c12"):
        for f in C.part_files(r["output"]):
            T.append(("mnet", os.path.basename(r["source_uri"]), r["key"], f))
    for r in C.catalog("jglaser-binding-affinity"):
        cp = "A" if "wzc-missing-hf-raw" in r["source_uri"] else "B"
        for f in C.part_files(r["output"]):
            T.append(("jglaser", "all.parquet#" + cp, r["key"], f))
    for r in C.catalog("protein-epistasis"):
        if int(r["records"]) > 1:
            for f in C.part_files(r["output"]):
                T.append(("epi", r["source_uri"].split("megascale/")[-1], r["key"], f))
    for r in C.catalog("open-alphaseq"):
        cp = "A" if "wzc-missing-hf-raw" in r["source_uri"] else "B"
        for f in C.part_files(r["output"]):
            T.append(("aseq", r["source_uri"].split("/data/")[-1].replace("/", "_") + "#" + cp, r["key"], f))
    return T


def seq_h(s):
    d = hashlib.sha256((B0 + s + B1).encode()).digest()
    return int.from_bytes(d[:8], "big"), d.hex()


def do(t):
    grp, src, key, f = t
    tag = "%s-%s" % (key[:10], os.path.basename(f).replace(".parquet", ""))
    dst = f"{C.OUT}/rec/{grp}/{tag}.parquet"
    if os.path.exists(dst):
        return t[0], 0, 0.0, "skip"
    t0 = time.time()
    tab = pq.read_table(f, columns=["record_id", "ordinal", "payload"])
    pl = tab["payload"].combine_chunks()
    rid = tab["record_id"].to_pylist(); od = tab["ordinal"].to_pylist(); n = len(rid)
    out = dict(group=[grp] * n, src=[src] * n, record_id=rid, ordinal=od)
    if grp in ("lbdd", "mnet"):
        fl = pl.field("fields") if "fields" in [pl.type.field(i).name for i in range(pl.type.num_fields)] else pl
        names = [fl.type.field(i).name for i in range(fl.type.num_fields)]
        col = next((c for c in names if c.lower() in MNET_SMI), None) if grp == "mnet" else "SMILES"
        smi = fl.field(col).to_pylist() if col in names else [None] * n
        cache = {}; keys = []
        for s in smi:
            if s not in cache: cache[s] = C.smiles_key(s)
            keys.append(cache[s])
        out.update(smiles=[s or "" for s in smi], inchikey=keys, smiles_col=[col or ""] * n)
        if grp == "mnet":
            others = [c for c in names if c != col]
            ft = fl.to_pylist()
            out["fields_json"] = [json.dumps({c: x.get(c) for c in others}, ensure_ascii=False, separators=(",", ":")) for x in ft]
    elif grp == "jglaser":
        smi = pl.field("smiles_can").to_pylist(); raw = pl.field("smiles").to_pylist(); sq = pl.field("seq").to_pylist()
        aff = pl.field("affinity_uM").to_pylist()
        ck, cs = {}, {}; keys, h64, hx = [], [], []
        for s, q in zip(smi, sq):
            if s not in ck: ck[s] = C.smiles_key(s)
            keys.append(ck[s])
            if q not in cs: cs[q] = seq_h(q) if q else (0, "")
            h64.append(cs[q][0]); hx.append(cs[q][1])
        rh = [hashlib.blake2b(("%s|%s|%s|%s" % (a, b, c, d)).encode(), digest_size=8).hexdigest() for a, b, c, d in zip(raw, smi, sq, aff)]
        out.update(smiles=[s or "" for s in smi], inchikey=keys, seq_len=[len(q or "") for q in sq], seq_h64=np.array(h64, np.uint64), seq_sha=hx, row_hash=rh, affinity_uM=aff)
    elif grp == "epi":
        fl = pl.field("fields") if "fields" in [pl.type.field(i).name for i in range(pl.type.num_fields)] else pl
        names = [fl.type.field(i).name for i in range(fl.type.num_fields)]
        sc = [c for c in ("aa_seq", "mut_seq", "wt_seq") if c in names]
        out["seq_cols"] = [",".join(sc)] * n
        for c in ("aa_seq", "mut_seq", "wt_seq"):
            vals = fl.field(c).to_pylist() if c in names else [None] * n
            cache = {}; h64 = []; hx = []
            for q in vals:
                if q not in cache: cache[q] = seq_h(q) if q else (0, "")
                h64.append(cache[q][0]); hx.append(cache[q][1])
            out[c + "_len"] = [len(q or "") for q in vals]; out[c + "_h64"] = np.array(h64, np.uint64); out[c + "_sha"] = hx
        for c in ("WT_name", "pdb_id", "mut_type", "mut_info"):
            out[c] = fl.field(c).to_pylist() if c in names else [None] * n
    elif grp == "aseq":
        for c in ("mata_sequence", "matalpha_sequence"):
            vals = pl.field(c).to_pylist()
            cache = {}; h64 = []; hx = []
            for q in vals:
                if q not in cache: cache[q] = seq_h(q) if q else (0, "")
                h64.append(cache[q][0]); hx.append(cache[q][1])
            out[c + "_len"] = [len(q or "") for q in vals]; out[c + "_h64"] = np.array(h64, np.uint64); out[c + "_sha"] = hx
        out["mata_description"] = pl.field("mata_description").to_pylist(); out["matalpha_description"] = pl.field("matalpha_description").to_pylist()
    C.write_atomic(pa.table(out), dst)
    return grp, n, time.time() - t0, "ok"


if __name__ == "__main__":
    si, sc = int(os.environ.get("RESOURCE_SHARD_INDEX", 0)), int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
    cores = int(float(os.environ.get("RESOURCE_CPU_CORES", 4)))
    T = tasks()
    if len(sys.argv) > 1 and sys.argv[1] == "list":
        import collections; c = collections.Counter(t[0] for t in T); print(len(T), dict(c)); sys.exit()
    mine = [t for i, t in enumerate(T) if i % sc == si]
    rd_ = os.environ.get("RESOURCE_RUN_DIR", "."); t0 = time.time(); done = rows = 0
    with Pool(min(cores, len(mine))) as p:
        for g, n, s, st in p.imap_unordered(do, mine):
            done += 1; rows += n
            json.dump(dict(at=time.time(), completed=done, of=len(mine), rows=rows, elapsed=time.time() - t0, unit="part files"), open(rd_ + "/metrics.json.tmp", "w")); os.replace(rd_ + "/metrics.json.tmp", rd_ + "/metrics.json")
            print(g, n, round(s, 1), st, flush=True)
