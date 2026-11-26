"""T9-19 stage E1: read the v2 L1 records of the four groups (read-only; explicit catalog path in t919.py) and write compact working tables
OUT/rec/<grp>/<tag>.parquet. One task = one part file; shard by RESOURCE_SHARD_INDEX/COUNT, Pool over RESOURCE_CPU_CORES. Rerun-safe: an existing output is skipped,
outputs are written to a temporary name and renamed. Every process that reads L1 is single-threaded (pyarrow cpu/io threads 1).
Groups: jglaser (both copies), aseq (open-alphaseq), epi (protein-epistasis), bdb (bindingdb). Unit-level facts (record counts per part) are checked against the catalog by the ledger."""
import json, os, sys, time, hashlib
from multiprocessing import Pool
import pyarrow as pa, pyarrow.parquet as pq
pa.set_cpu_count(1); pa.set_io_thread_count(1)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t919 as T

LONG = 120
BDB_COLS = ["Ligand InChI Key", "PubChem CID", "BindingDB MonomerID", "BindingDB Ligand Name", "Target Name", "Target Source Organism According to Curator or DataSource",
            "Ki (nM)", "IC50 (nM)", "Kd (nM)", "EC50 (nM)", "kon (M-1-s-1)", "koff (s-1)", "pH", "Temp (C)", "PMID", "Article DOI", "Curation/DataSource",
            "Number of Protein Chains in Target (>1 implies a multichain complex)", "UniProt (SwissProt) Primary ID of Target Chain 1", "UniProt (TrEMBL) Primary ID of Target Chain 1"]


def tasks():
    Tk = []
    for r in T.catalog("jglaser-binding-affinity"):
        cp = "A" if "wzc-missing-hf-raw" in r["source_uri"] else "B"
        for f in T.part_files(r["output"]): Tk.append(("jglaser", cp, r["key"], f))
    for r in T.catalog("open-alphaseq"):
        cp = "A" if "wzc-missing-hf-raw" in r["source_uri"] else "B"
        src = r["source_uri"].split("/data/")[-1].replace("/", "_")
        for f in T.part_files(r["output"]): Tk.append(("aseq", cp + "|" + src, r["key"], f))
    for r in T.catalog("protein-epistasis"):
        if os.path.exists(r["output"]):
            for f in T.part_files(r["output"]): Tk.append(("epi", r["source_uri"].split("megascale/")[-1], r["key"], f))
    for r in T.catalog("bindingdb"):
        for f in T.part_files(r["output"]): Tk.append(("bdb", r["source_uri"].rsplit("/", 1)[-1], r["key"], f))
    return Tk


def do(t):
    grp, src, key, f = t
    tag = "%s-%s" % (key[:12], os.path.basename(f).replace(".parquet", ""))
    dst = f"{T.OUT}/rec/{grp}/{tag}.parquet"
    if os.path.exists(dst): return grp, 0, 0.0, "skip"
    t0 = time.time()
    pf = pq.ParquetFile(f); rids, ords, pls = [], [], []
    for g in range(pf.num_row_groups):
        tb = pf.read_row_group(g, columns=["record_id", "ordinal", "payload"])
        rids += tb["record_id"].to_pylist(); ords += tb["ordinal"].to_pylist(); pls += tb["payload"].to_pylist()
    n = len(rids); out = dict(record_id=rids, ordinal=[int(o) for o in ords], src=[src] * n)
    if grp == "jglaser":
        ck = {}; keys, h = [], []
        for p in pls:
            s = p.get("smiles_can")
            if s not in ck: ck[s] = T.smiles_key(s)
            keys.append(ck[s])
            h.append(hashlib.blake2b(("%r|%r|%r|%r|%r|%r" % (p.get("smiles"), p.get("smiles_can"), p.get("seq"), p.get("affinity_uM"), p.get("neg_log10_affinity_M"), p.get("affinity"))).encode(), digest_size=8).hexdigest())
        cache = {}
        shas = []
        for p in pls:
            q = p.get("seq")
            if q not in cache: cache[q] = T.wrapped_sha(q) if q else ""
            shas.append(cache[q])
        out.update(smiles_can=[p.get("smiles_can") or "" for p in pls], inchikey=keys, seq=[(p.get("seq") or "") if src == "A" else "" for p in pls], seq_len=[len(p.get("seq") or "") for p in pls],
                   seq_sha=shas, affinity_uM=[p.get("affinity_uM") for p in pls], neg_log10=[p.get("neg_log10_affinity_M") for p in pls], row_hash=h)
    elif grp == "aseq":
        cache = {}
        def sh(q):
            if not q: return ""
            if q not in cache: cache[q] = T.wrapped_sha(q)
            return cache[q]
        out.update(mata_desc=[p.get("mata_description") for p in pls], matalpha_desc=[p.get("matalpha_description") for p in pls],
                   mata_seq=[p.get("mata_sequence") or "" for p in pls], matalpha_seq=[p.get("matalpha_sequence") or "" for p in pls],
                   mata_sha=[sh(p.get("mata_sequence")) for p in pls], matalpha_sha=[sh(p.get("matalpha_sequence")) for p in pls],
                   affinity=[p.get("alphaseq_affinity") for p in pls], lower=[p.get("affinity_lower_bound") for p in pls], upper=[p.get("affinity_upper_bound") for p in pls],
                   normalized=[p.get("normalized_affinity") for p in pls], above_background=[p.get("above_background") for p in pls], sufficient=[p.get("sufficient_replicate_observations") for p in pls])
        out["row_hash"] = [hashlib.blake2b(("%r|%r|%r|%r|%r|%r|%r|%r|%r|%r" % (a, b, c, d, e, f_, g, h_, i, j)).encode(), digest_size=8).hexdigest() for a, b, c, d, e, f_, g, h_, i, j in
                           zip(out["mata_desc"], out["matalpha_desc"], out["mata_seq"], out["matalpha_seq"], out["affinity"], out["lower"], out["upper"], out["normalized"], out["above_background"], out["sufficient"])]
    elif grp == "epi":
        fj, kinds, shaj = [], [], []
        cache = {}
        for p in pls:
            fl = T.fields_of(p)
            if not isinstance(fl, dict) or p.get("artifact_kind") == "source-marker":
                fj.append(""); kinds.append(p.get("artifact_kind") or "other"); shaj.append("[]"); continue
            d = {}; sh = []
            for k, v in fl.items():
                if v is None or v == "": continue
                if isinstance(v, str) and T.is_protein_seq_col(k):
                    if v not in cache: cache[v] = T.wrapped_sha(v)
                    sh.append(cache[v])
                if isinstance(v, str) and len(v) > LONG: continue
                d[k] = v if isinstance(v, str) else repr(v)
            fj.append(json.dumps(d, ensure_ascii=False, separators=(",", ":"))); kinds.append("row"); shaj.append(json.dumps(sh))
        out.update(fields_json=fj, kind=kinds, seq_sha_json=shaj)
    elif grp == "bdb":
        fl = [T.fields_of(p) for p in pls]
        for c in BDB_COLS: out["c:" + c] = [(x.get(c) or "").strip() if isinstance(x.get(c), str) or x.get(c) is None else str(x.get(c)) for x in fl]
    T.write_atomic(pa.table(out), dst)
    return grp, n, time.time() - t0, "ok"


if __name__ == "__main__":
    si, sc = int(os.environ.get("RESOURCE_SHARD_INDEX", 0)), int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
    cores = int(float(os.environ.get("RESOURCE_CPU_CORES", 4)))
    Tk = tasks()
    if len(sys.argv) > 1 and sys.argv[1] == "list":
        import collections; c = collections.Counter(t[0] for t in Tk); print(len(Tk), dict(c)); sys.exit()
    only = os.environ.get("T919_GROUPS")
    if only: Tk = [t for t in Tk if t[0] in only.split(",")]
    lim = int(os.environ.get("T919_LIMIT", 0))
    mine = [t for i, t in enumerate(Tk) if i % sc == si]
    if lim: mine = mine[:lim]
    rd_ = os.environ.get("RESOURCE_RUN_DIR", "."); t0 = time.time(); done = rows = 0
    with Pool(min(cores, max(1, len(mine)))) as p:
        for g, n, s, st in p.imap_unordered(do, mine):
            done += 1; rows += n
            json.dump(dict(at=time.time(), completed=done, of=len(mine), rows=rows, elapsed=time.time() - t0, unit="part files", throughput=rows / max(1e-9, time.time() - t0)), open(rd_ + "/metrics.json.tmp", "w")); os.replace(rd_ + "/metrics.json.tmp", rd_ + "/metrics.json")
            print(g, n, round(s, 1), st, flush=True)
