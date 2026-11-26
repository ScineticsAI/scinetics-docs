"""T9-19 replay on an independent read path: for a random sample of appended rows / own-entry pages, fetch each line's source record through ops/l1_v3/reader.read_record(record_id)
(not the working tables), render with relib's rules, and compare sha256 / bytes / line hashes with the built tables. Sample: N per kind (default 400), random.Random(seed).
Shares the rendering rules (relib) with the builder: it proves the read path, the field handling and determinism, not an independently written renderer.
usage: c2_replay.py [N] [SEED]; T919_OUT selects the build; catalog: L1_V3_CATALOG explicit (the four groups are v2 units, the reader falls back to v2)."""
import glob, json, os, random, sys
os.environ.setdefault("L1_V3_CATALOG", "/nas/nas3/users/wzc/datasets/_catalog-v3-draft")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import pyarrow.parquet as pq
import t919 as T, relib as L
from ops.l1_v3 import reader
N = int(sys.argv[1]) if len(sys.argv) > 1 else 400; rng = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 20261114); O = T.OUT
R = {}
def rec_of(rid):
    # catalog-agnostic: payload via reader.payload (v2 row or v3 view), source_uri from the core row; works on a v3 typed unit whose default row has no payload
    return {"payload": reader.payload(rid), "source_uri": reader.read_record(rid, columns=["source_uri"])["source_uri"]}


def fields(rec):
    p = rec["payload"]; return p["fields"] if isinstance(p.get("fields"), dict) else p
def epi_fields(rec):
    d = {}
    for k, v in fields(rec).items():
        if v is None or v == "": continue
        if isinstance(v, str) and len(v) > 120: continue
        d[k] = v if isinstance(v, str) else repr(v)
    return d
def bdb_row(rec):
    f = fields(rec); g = lambda c: (f.get(c) or "").strip() if isinstance(f.get(c), str) or f.get(c) is None else str(f.get(c))
    return {c: g(c) for c in ("Target Name", "Target Source Organism According to Curator or DataSource", "Ki (nM)", "IC50 (nM)", "Kd (nM)", "EC50 (nM)", "kon (M-1-s-1)", "koff (s-1)", "pH", "Temp (C)", "PMID", "Article DOI",
                              "Number of Protein Chains in Target (>1 implies a multichain complex)", "UniProt (SwissProt) Primary ID of Target Chain 1")}
for kind in ("ligand_affinity", "bdb_measure"):
    segs = [r for f in glob.glob(f"{O}/seg/{kind}/*.parquet") for r in pq.read_table(f, columns=["item_id", "append_sha256", "n_bytes"]).to_pylist()]
    pick = rng.sample(segs, min(N, len(segs))); ids = {r["item_id"] for r in pick}
    fac = {}
    for f in glob.glob(f"{O}/facets/{kind}/*.parquet"):
        t = pq.read_table(f).to_pylist()
        for r in t:
            if r["item_id"] in ids: fac.setdefault(r["item_id"], []).append(r)
    bad = []
    for r in pick:
        rows = sorted(fac[r["item_id"]], key=lambda x: x["line_idx"]); kept = []
        for x in rows:
            rec = rec_of(x["record_id"])
            if kind == "ligand_affinity":
                f = fields(rec); ln = L.line_ligand(f["seq"], f["affinity_uM"], f["neg_log10_affinity_M"])
            else: ln = L.line_bdb(bdb_row(rec), x["match_level"])
            if L.sha(ln) != x["line_sha256"]: bad.append((r["item_id"], "line"))
            kept.append((x["record_id"], ln))
        txt = L.render_append(kind, kept)
        if L.sha(txt) != r["append_sha256"] or len(txt.encode()) != r["n_bytes"]: bad.append((r["item_id"], "section"))
    R[kind] = dict(n=len(pick), lines=sum(len(fac[i["item_id"]]) for i in pick), mismatches=len(bad), examples=bad[:3])
for kind in ("aseq", "stab"):
    its = [r for f in glob.glob(f"{O}/items/B/rel-pack-v1/{kind}/*.parquet") for r in pq.read_table(f, columns=["item_id", "anchor_value", "chunk_idx", "n_chunks", "content_sha256", "n_bytes"]).to_pylist()]
    pick = rng.sample(its, min(N, len(its))); ids = {r["item_id"] for r in pick}; fac = {}
    for f in glob.glob(f"{O}/facets/{kind}/*.parquet"):
        for r in pq.read_table(f).to_pylist():
            if r["item_id"] in ids: fac.setdefault(r["item_id"], []).append(r)
    bad = []; nl = 0
    for r in pick:
        rows = sorted(fac[r["item_id"]], key=lambda x: x["line_idx"]); lines = []; mseq = ""
        for x in rows:
            rec = rec_of(x["record_id"]); f = fields(rec); nl += 1
            if kind == "aseq":
                row = dict(mata_desc=f.get("mata_description"), matalpha_desc=f.get("matalpha_description"), matalpha_seq=f.get("matalpha_sequence") or "", affinity=f.get("alphaseq_affinity"), lower=f.get("affinity_lower_bound"),
                           upper=f.get("affinity_upper_bound"), normalized=f.get("normalized_affinity"), above_background=f.get("above_background"), sufficient=f.get("sufficient_replicate_observations"))
                ln = L.aseq_line(row, r["anchor_value"].startswith("seq:")); mseq = mseq or (f.get("mata_sequence") or "")
            else: ln = L.stab_line(os.path.basename(rec["source_uri"].split("megascale/")[-1]).rsplit(".", 1)[0], epi_fields(rec))
            if L.sha(ln) != x["line_sha256"]: bad.append((r["item_id"], "line"))
            lines.append(ln)
        hdr = L.aseq_header(r["anchor_value"], mseq, r["chunk_idx"], r["n_chunks"]) if kind == "aseq" else L.stab_header(r["anchor_value"], r["chunk_idx"], r["n_chunks"])
        body = hdr + "".join(l + "\n" for l in lines)
        if L.sha(body) != r["content_sha256"] or len(body.encode()) != r["n_bytes"]: bad.append((r["item_id"], "page"))
    R[kind] = dict(n=len(pick), lines=nl, mismatches=len(bad), examples=bad[:3])
T.write_json(R, os.path.dirname(os.path.abspath(__file__)) + "/../results/replay_%s_n%d.json" % ("rebuild" if "rebuild" in O else "main", N)); print(json.dumps(R, indent=1))
