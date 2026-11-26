"""T9-19 token estimate: Qwen3.5 tokenizer of T9-04 (not the L4-bound one); sample of N sections/pages per kind (random.Random(seed)); tokens per byte x total bytes = ESTIMATE.
Appended sections are read from seg/ (append_text); own-entry pages are rebuilt from the L1 records named in facets/ with the same code as c2_replay.py (bodies are not stored).
usage: c3_tokens.py [N] [SEED]"""
import glob, json, os, random, sys
os.environ.setdefault("L1_V3_CATALOG", "/nas/nas3/users/wzc/datasets/_catalog-v3-draft")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import pyarrow.parquet as pq
from tokenizers import Tokenizer
import t919 as T, relib as L
from ops.l1_v3 import reader
N = int(sys.argv[1]) if len(sys.argv) > 1 else 300; rng = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 20261115); O = T.OUT
tok = Tokenizer.from_file("/nas/nas8/users/wzc/models/Qwen3.5-27B-h100-replica-20261023-replica/tokenizer.json") if False else Tokenizer.from_file("/nas/nas8/users/wzc/models/Qwen3.5-27B-h100-replica-20261023/tokenizer.json")
R = {}
def rec_of(rid):
    # catalog-agnostic: payload via reader.payload (v2 row or v3 view), source_uri from the core row; works on a v3 typed unit whose default row has no payload
    return {"payload": reader.payload(rid), "source_uri": reader.read_record(rid, columns=["source_uri"])["source_uri"]}


def fields(rec):
    p = rec["payload"]; return p["fields"] if isinstance(p.get("fields"), dict) else p
for kind in ("ligand_affinity", "bdb_measure"):
    rows = [r for f in glob.glob(f"{O}/seg/{kind}/*.parquet") for r in (pq.read_table(f, columns=["append_text", "n_bytes"]).to_pylist() if pq.read_schema(f).get_field_index("append_text") >= 0 else [])]
    if not rows: continue   # released root has no aseq kind
    tot = sum(r["n_bytes"] for r in rows); s = rng.sample(rows, min(N, len(rows))); tk = sum(len(tok.encode(r["append_text"]).ids) for r in s); by = sum(r["n_bytes"] for r in s)
    R[kind] = dict(sections=len(rows), bytes=tot, sample_n=len(s), tokens_per_byte=tk / by, tokens_estimate=int(tk / by * tot))
for kind in ("aseq", "stab"):
    its = [r for f in glob.glob(f"{O}/items/B/rel-pack-v1/{kind}/*.parquet") for r in (pq.read_table(f, columns=["item_id", "anchor_value", "chunk_idx", "n_chunks", "n_bytes"]).to_pylist() if pq.read_schema(f).get_field_index("anchor_value") >= 0 else [])]
    if not its: continue
    tot = sum(r["n_bytes"] for r in its); s = rng.sample(its, min(N, len(its))); ids = {r["item_id"] for r in s}; fac = {}
    for f in glob.glob(f"{O}/facets/{kind}/*.parquet"):
        for r in pq.read_table(f).to_pylist():
            if r["item_id"] in ids: fac.setdefault(r["item_id"], []).append(r)
    tk = by = 0
    for r in s:
        lines = []; mseq = ""
        for x in sorted(fac[r["item_id"]], key=lambda x: x["line_idx"]):
            rec = rec_of(x["record_id"]); f = fields(rec)
            if kind == "aseq":
                row = dict(mata_desc=f.get("mata_description"), matalpha_desc=f.get("matalpha_description"), matalpha_seq=f.get("matalpha_sequence") or "", affinity=f.get("alphaseq_affinity"), lower=f.get("affinity_lower_bound"), upper=f.get("affinity_upper_bound"),
                           normalized=f.get("normalized_affinity"), above_background=f.get("above_background"), sufficient=f.get("sufficient_replicate_observations"))
                lines.append(L.aseq_line(row, r["anchor_value"].startswith("seq:"))); mseq = mseq or (f.get("mata_sequence") or "")
            else:
                d = {k: (v if isinstance(v, str) else repr(v)) for k, v in f.items() if v not in (None, "") and not (isinstance(v, str) and len(v) > 120)}
                lines.append(L.stab_line(os.path.basename(rec["source_uri"].split("megascale/")[-1]).rsplit(".", 1)[0], d))
        hdr = L.aseq_header(r["anchor_value"], mseq, r["chunk_idx"], r["n_chunks"]) if kind == "aseq" else L.stab_header(r["anchor_value"], r["chunk_idx"], r["n_chunks"])
        body = hdr + "".join(l + "\n" for l in lines); tk += len(tok.encode(body).ids); by += len(body.encode())
    R[kind] = dict(items=len(its), bytes=tot, sample_n=len(s), tokens_per_byte=tk / by, tokens_estimate=int(tk / by * tot))
T.write_json(R, os.path.dirname(os.path.abspath(__file__)) + "/../results/tokens_%s_n%d.json" % ("rebuild" if "rebuild" in O else "released" if "released" in O else "main", N)); print(json.dumps(R, indent=1))
