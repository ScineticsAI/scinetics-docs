#!/usr/bin/env python3
"""T9-06 REPLAY SET: re-render sampled items of every T9 line from L1 through ops/l1_v3/reader.py and compare with the item tables' content_sha256.
NO catalog path is hard-coded: the reader tree and the catalog are arguments. One PROCESS per worker, each single-threaded (no threads around reader calls).

usage: replay_set.py --reader-ops DIR_CONTAINING_l1_v3 --catalog CATALOG_DIR --out OUT_PREFIX [--seed 910001] [--workers 8] [--lines A,pmc_oa,protein,compound,rna,struct,zinc,small,gene] [--n-scale 1.0] [--per-ds 1000] [--tiny]
  --reader-ops   the directory that contains the package `l1_v3` (e.g. /nas/nas8/users/wzc/code/scinetics-data/ops or T2's fixed-ops/ops); put first on sys.path
  --catalog      value for L1_V3_CATALOG (e.g. /nas/nas3/users/wzc/datasets/_catalog-v3-draft or _catalog-v3-candidate-20261112)
  --out          writes OUT_PREFIX.csv (per item: line,dataset,item_id,record_id,ok,got_sha256,error) and OUT_PREFIX.summary.json
  --tiny         a handful of items per line (dry run)
Default sizes (n-scale 1): A text 2,000 global + per-ds (1,000) x 10 datasets = 12,000; pmc-oa 1,500; protein 1,000 + 150 truncated + 300 patch; compound ~1,850; rna 2,000 + silva 300; struct ~1,170; zinc 3,000; small 2,000 (read-level only); gene: builder's replay.py (400)."""
import argparse, bisect, collections, csv, glob, hashlib, json, multiprocessing as mp, os, random, re, subprocess, sys, time
ap = argparse.ArgumentParser()
ap.add_argument("--reader-ops", default=None); ap.add_argument("--catalog", default=None); ap.add_argument("--out", required=True)
ap.add_argument("--seed", type=int, default=910001); ap.add_argument("--workers", type=int, default=8); ap.add_argument("--lines", default="A,pmc_oa,protein,compound,rna,struct,zinc,small,gene")
ap.add_argument("--n-scale", type=float, default=1.0); ap.add_argument("--per-ds", type=int, default=1000); ap.add_argument("--tiny", action="store_true")
ap.add_argument("--units-catalog", default="/nas/nas3/users/wzc/datasets/_catalog/l1-v3/units.parquet", help="unit list used by the compound/zinc item locators (not the reader catalog)")
ap.add_argument("--f12-n", type=int, default=120, help="records per dataset for the f12 group (candidate2 consumers)"); ap.add_argument("--f12-ds", default=None, help="comma list to restrict the f12 datasets")
ap.add_argument("--v2-catalog", default="/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/", help="v2 catalog dir: where the f12 group takes its sample of record ids (all datasets are in it)")
ap.add_argument("--t12-units", default="/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/12-cell-level-aggregation/out/units.parquet", help="T9-12 unit table (the one s5_checks uses): source of the nas4-supplemental fastq/mtx record ids")
ap.add_argument("--ledger", default=None, help="ledger-sample.jsonl: re-read every row (see ledger_compare doc in README)")
ARGS = ap.parse_args()
if ARGS.catalog: os.environ["L1_V3_CATALOG"] = ARGS.catalog          # set BEFORE the reader is imported
else: os.environ.pop("L1_V3_CATALOG", None)          # LIVE DEFAULT mode: no env override, the reader uses its own default catalog
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "RAYON_NUM_THREADS", "TOKENIZERS_PARALLELISM"):
    os.environ[k] = "1" if k != "TOKENIZERS_PARALLELISM" else "false"
SC = "/nas/nas8/users/wzc/code/scinetics-data"
if ARGS.reader_ops: sys.path.insert(0, ARGS.reader_ops)
else: sys.path.insert(0, SC + "/ops")                 # default mode: the normal (live) reader tree, as every builder imports it
sys.path.append(SC)                                   # other packages only AFTER the chosen reader tree
import pyarrow as pa, pyarrow.parquet as pq
pa.set_cpu_count(1); pa.set_io_thread_count(1)
from l1_v3 import reader                              # preloaded: the builders' modules below find it in sys.modules and do not re-import another tree
R = "/nas/nas6/users/wzc/datasets/training-items-v1/"; N3 = "/nas/nas3/users/wzc/datasets/training-items-v1/"
TK = "/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets"
SIZES = dict(A_global=2000, pmc_oa=1500, protein=1000, protein_trunc=150, protein_patch=300, compound=1400, compound_patch=300, compound_trunc=150, rna=2000, silva=300, struct=900, struct_patch=300, zinc=3000, small=2000)
if ARGS.tiny:
    SIZES = {k: 3 for k in SIZES}; ARGS.per_ds = 2
else:
    SIZES = {k: max(1, int(v * ARGS.n_scale)) for k, v in SIZES.items()}; ARGS.per_ds = max(1, int(ARGS.per_ds * ARGS.n_scale))
W = {}

def sha(b): return hashlib.sha256(b).hexdigest()

def pick_rows(files, n, rng):
    meta = [pq.ParquetFile(f).metadata.num_rows for f in files]; cum = []; s = 0
    for m in meta: s += m; cum.append(s)
    out = collections.defaultdict(list)
    for p in sorted(rng.sample(range(s), min(n, s))):
        k = bisect.bisect_right(cum, p); out[files[k]].append(p - (cum[k - 1] if k else 0))
    return out

# ------------------------------------------------------------------ per-line replays (each returns a list of result dicts)
def rec_ok(line, ds, item_id, rid, ok, got, err=""): return dict(line=line, dataset=ds, item_id=item_id, record_id=rid, ok=bool(ok), got_sha256=got, error=err)

def replay_A(f, rows, line):
    sys.path.insert(0, TK + "/03-build-a-text"); import a_render as R_, build_a as B
    t = pq.read_table(f, columns=["item_id", "l1_dataset", "l1_record_id", "span_start", "span_end", "content_sha256", "n_bytes"]); out = []
    for i in rows:
        r = {c: t[c][i].as_py() for c in t.column_names}; ds = r["l1_dataset"]; fields = B.CFG.get(ds, (["text"],))[0]
        try:
            got = []
            for rep in range(2):
                row = reader.read_record(r["l1_record_id"], dataset=ds, columns=fields)      # exactly the builders'/checkers' A call: record id, dataset, columns=<recipe fields>
                pay = row.get("payload") if isinstance(row.get("payload"), dict) else None
                vals = [(pay.get(c) if pay is not None else row.get(c)) for c in fields]
                got.append(R_.compose(vals)[r["span_start"]:r["span_end"]].encode("utf-8"))
                if rep == 0:
                    try: reader.clear_caches()
                    except Exception: pass
            g = sha(got[0]); out.append(rec_ok(line, ds, r["item_id"], r["l1_record_id"], got[0] == got[1] and g == r["content_sha256"] and len(got[0]) == r["n_bytes"], g))
        except Exception as e:
            out.append(rec_ok(line, ds, r["item_id"], r["l1_record_id"], False, "", "%s(%s)" % (type(e).__name__, str(e)[:240])))
    return out

def replay_protein(f, rows, seg):
    sys.path.insert(0, TK + "/04-build-protein-pack/code"); import replay as RP
    cols = ["item_id", "content_sha256", "n_bytes", "l1_dataset", "l1_key", "l1_ordinal", "build_seed"]; t = pq.read_table(f, columns=cols); out = []
    for i in rows:
        r = {c: t[c][i].as_py() for c in cols}; rid = "%s:%012d" % (r["l1_key"], r["l1_ordinal"])
        try:
            # T9-04 replay.rebuild: reader.read_record(rid, dataset=ds, columns=None) + reader.children(rid, 'features'|'xrefs'|'lines', columns=[...])
            a = RP.rebuild(rid, r["l1_dataset"], r["build_seed"], nosec=(seg != "v1")); b = RP.rebuild(rid, r["l1_dataset"], r["build_seed"], nosec=(seg != "v1"))
            ba, bb = a[1].encode(), b[1].encode(); g = sha(ba)
            out.append(rec_ok("protein", r["l1_dataset"], r["item_id"], rid, ba == bb and g == r["content_sha256"] and len(ba) == r["n_bytes"], g))
        except Exception as e:
            out.append(rec_ok("protein", r["l1_dataset"], r["item_id"], rid, False, "", "%s(%s)" % (type(e).__name__, str(e)[:240])))
    return out

def replay_compound(f, rows, seg):
    sys.path.insert(0, TK + "/05-build-compound-pack/code"); import cpdlib as L, cpdlib_v3 as L3, units as U
    import numpy as np
    U.CATALOG = ARGS.units_catalog
    if "S" not in W:
        S = {}
        for k in ("activity", "reaction", "protein_link", "literature", "crossref"):
            t = pq.read_table("%st9-05-cpd-20261111/side/%s.parquet" % (N3, k))
            S[k] = dict(cid=np.asarray(t["cid"]), key=t["facet_key"], payload=t["payload"], n=np.asarray(t["n_total"]), lev=np.asarray(t["evidence_level"]))
        W["S"] = S; W["unitpath"] = {u[0]: u[1] for u in U.list_units()}; W["rid"] = {}
    S = W["S"]; cols = ["item_id", "content_sha256", "n_bytes", "recipe_version", "l1_unit_id", "l1_unit_row", "anchor_value"]; t = pq.read_table(f, columns=cols); out = []
    NAMETAGS = [("PUBCHEM_IUPAC_NAME", "a_iupac"), ("PUBCHEM_IUPAC_SYSTEMATIC_NAME", "b_systematic"), ("PUBCHEM_IUPAC_OPENEYE_NAME", "c_openeye"), ("PUBCHEM_IUPAC_CAS_NAME", "d_cas"), ("PUBCHEM_IUPAC_TRADITIONAL_NAME", "e_traditional")]
    if "held" not in W:
        W["held"] = set()
        for hf in glob.glob(N3 + "t9-05-cpd-20261111/patch/isolation_hold/held_outcome/*.parquet") + glob.glob(N3 + "t9-05-cpd-20261111/patch/isolation_hold/held_outcome/*/*.parquet"):
            W["held"].update(pq.read_table(hf, columns=["item_id"])["item_id"].to_pylist())
    for i in rows:
        r = {c: t[c][i].as_py() for c in cols}
        if seg == "build3" and r["item_id"] in W["held"]:
            continue                      # superseded by the isolation patch rows
        try:
            uid, ur = r["l1_unit_id"], r["l1_unit_row"]
            if uid not in W["rid"]:
                idx = pq.read_table(os.path.join(W["unitpath"][uid], "index.parquet"), columns=["record_id", "unit_row"]); ridl = [None] * idx.num_rows
                for a_, b_ in zip(idx["record_id"].to_pylist(), idx["unit_row"].to_pylist()): ridl[b_] = a_
                W["rid"][uid] = ridl
            rid = W["rid"][uid][ur]
            row = reader.read_record(rid, dataset="pubchem-2d-sdf")                       # T9-05 call: record id + dataset, full row (properties list)
            p = {x["tag"]: x["value"] for x in row["properties"] if x["tag"] in U.TAGSET}; cid = p.get("PUBCHEM_COMPOUND_CID"); held = r["recipe_version"] == 3; item_id = "B:pubchem_cid:" + cid; C = []
            if not held:
                C.append(dict(facet_kind="structure", facet_key="smiles", evidence_level=3, render_key="", payload={"smiles": p.get("PUBCHEM_SMILES")}))
                seen = set()
                for tag, rk in NAMETAGS:
                    v = L.ws(p.get(tag) or "")
                    if v and v not in seen: seen.add(v); C.append(dict(facet_kind="names", facet_key=tag, evidence_level=3, render_key=rk, payload={"name": v, "kind": tag}))
                C.append(dict(facet_kind="identifiers", facet_key="inchikey", evidence_level=3, render_key="", payload={"inchikey": p.get("PUBCHEM_IUPAC_INCHIKEY"), "formula": p.get("PUBCHEM_MOLECULAR_FORMULA"), "mw": p.get("PUBCHEM_MOLECULAR_WEIGHT")}))
                pr = {}; x = p.get("PUBCHEM_XLOGP3_AA") or p.get("PUBCHEM_XLOGP3")
                for key, tg in (("XLogP3", None), ("TPSA", "PUBCHEM_CACTVS_TPSA"), ("heavy atoms", "PUBCHEM_HEAVY_ATOM_COUNT"), ("H-bond donors", "PUBCHEM_CACTVS_HBOND_DONOR"), ("H-bond acceptors", "PUBCHEM_CACTVS_HBOND_ACCEPTOR"), ("rotatable bonds", "PUBCHEM_CACTVS_ROTATABLE_BOND"), ("net charge", "PUBCHEM_TOTAL_CHARGE")):
                    v = x if tg is None else p.get(tg)
                    if v not in (None, ""): pr[key] = v
                if pr: C.append(dict(facet_kind="properties", facet_key="computed", evidence_level=3, render_key="", payload=pr))
            extra = {}; c = np.array([int(cid)], dtype=np.int64)
            for k, s in S.items():
                a_ = int(np.searchsorted(s["cid"], c, "left")[0]); b_ = int(np.searchsorted(s["cid"], c, "right")[0])
                if b_ > a_:
                    extra[k] = int(s["n"][a_]); keys = s["key"].slice(a_, b_ - a_).to_pylist(); pls = s["payload"].slice(a_, b_ - a_).to_pylist()
                    for j in range(b_ - a_):
                        pl = json.loads(pls[j]); C.append(dict(facet_kind=k, facet_key=keys[j], evidence_level=int(s["lev"][a_ + j]), render_key=pl.get("rhea", pl.get("pmid", pl.get("uniprot", pl.get("db", "")))) + ("|" + pl.get("side", pl.get("type", "")) if k in ("reaction", "activity") else ""), payload=pl))
            kept, tot, kby, trunc = L.select(item_id, C)
            for k, v in extra.items(): tot[k] = max(tot.get(k, 0), v)
            for j, cc in enumerate(kept): cc["facet_idx"] = j
            body = (L3.render_v3 if held else L.render_v2)(cid, kept); b = body.encode(); g = sha(b)
            out.append(rec_ok("compound", "pubchem-2d-sdf", r["item_id"], rid, g == r["content_sha256"] and len(b) == r["n_bytes"], g))
        except Exception as e:
            out.append(rec_ok("compound", "pubchem-2d-sdf", r["item_id"], "", False, "", "%s(%s)" % (type(e).__name__, str(e)[:240])))
    return out

def replay_rna(f, rows, line):
    sys.path.insert(0, TK + "/07-build-gene-rna-pack/code"); import genelib as GL
    cols = ["item_id", "anchor_ns", "content_sha256", "n_bytes", "l1_key", "l1_ordinal"]; t = pq.read_table(f, columns=cols); out = []
    for i in rows:
        r = {c: t[c][i].as_py() for c in cols}; rid = "%s:%012d" % (r["l1_key"], r["l1_ordinal"])
        try:
            rec = reader.read_record(rid, dataset="nas4-supplemental", columns=None)         # T9-07 call: record id + dataset, full row; fasta in raw_record
            raw = rec["raw_record"]; txt = (raw.decode("utf-8") if isinstance(raw, (bytes, bytearray)) else raw).split("\n"); h = txt[0].lstrip(">"); seq = "".join(x.strip() for x in txt[1:])
            if r["anchor_ns"] == "rnacentral": acc, rest = h.split(" ", 1); sub = None
            else: acc = h.split(" ", 1)[0]; rest = h[len(acc):].strip(); sub = "SSU " if "SSURef" in rec["source_uri"] else "LSU "
            body = GL.render_rna_pack_v1({"ns": r["anchor_ns"], "accession": acc, "header_rest": rest, "length": len(seq), "sequence": seq, "subunit": sub}); b = body.encode(); g = sha(b)
            out.append(rec_ok(line, "nas4-supplemental", r["item_id"], rid, g == r["content_sha256"] and len(b) == r["n_bytes"], g))
        except Exception as e:
            out.append(rec_ok(line, "nas4-supplemental", r["item_id"], rid, False, "", "%s(%s)" % (type(e).__name__, str(e)[:240])))
    return out

def replay_struct(f, rows, seg):
    sys.path.insert(0, TK + "/08-build-wwpdb-structure-pack/code"); import structlib as S, build_struct as B
    cols = ["item_id", "l1_record_id", "content_sha256", "n_bytes", "recipe_version", "build_seed", "drop_line_sha256_json"]; t = pq.read_table(f, columns=cols); out = []
    for i in rows:
        r = {c: t[c][i].as_py() for c in cols}
        try:
            m = reader.read_record(r["l1_record_id"]); a = reader.children(r["l1_record_id"], "atoms")                  # T9-08 calls: read_record(record id) and children(record id, 'atoms')
            ad = B.atoms_dict([S.filter_atoms(a)] if a is not None and a.num_rows else [])
            b = B.build_item(m, m["src_rest_text"], ad, r["build_seed"], r["recipe_version"], drop=frozenset(json.loads(r["drop_line_sha256_json"] or "[]")))["body"].encode(); g = sha(b)
            out.append(rec_ok("struct", "wwpdb-mmcif", r["item_id"], r["l1_record_id"], g == r["content_sha256"] and len(b) == r["n_bytes"], g))
        except Exception as e:
            out.append(rec_ok("struct", "wwpdb-mmcif", r["item_id"], r["l1_record_id"], False, "", "%s(%s)" % (type(e).__name__, str(e)[:240])))
    return out

def replay_zinc(arg, rows_unused, seg):
    tid, js = arg
    sys.path.insert(0, TK + "/09-build-long-tail/code"); import zinclib as Z
    if "T" not in W: W["T"] = Z.tranches()
    T = W["T"]; fs = sorted(glob.glob("%st9-09-zinc20-20261111/items/t%04d/p*.parquet" % (R, tid))); out = []
    tb = pa.concat_tables([pq.read_table(x, columns=["anchor_value", "l1_unit_row", "content_sha256", "n_bytes", "zinc_id"]) for x in fs])
    for j in js:
        key = tb["anchor_value"][j].as_py(); row = tb["l1_unit_row"][j].as_py(); want = tb["content_sha256"][j].as_py(); nb = tb["n_bytes"][j].as_py(); zid = tb["zinc_id"][j].as_py(); rid = "%s:v2:%012d" % (T[tid]["txt_key"], row)
        try:
            rr = reader.read_record(rid, dataset="zinc20-2d", columns=["payload"])                                   # T9-09 call: record id + dataset, payload.fields
            f = rr["payload"]["fields"] if isinstance(rr["payload"], dict) else json.loads(rr["payload"])["fields"]
            b = Z.render(f["zinc_id"], f["inchikey"], f["smiles"], f["mwt"], f["logp"], f["reactive"], f["purchasable"], f["tranche_name"], f["features"]).encode()
            out.append(rec_ok("zinc", "zinc20-2d", "zinc:%s" % zid, rid, hashlib.sha256(b).digest() == want and len(b) == nb and f["inchikey"] == key, sha(b)))
        except Exception as e:
            out.append(rec_ok("zinc", "zinc20-2d", "zinc:%s" % zid, rid, False, "", "%s(%s)" % (type(e).__name__, str(e)[:240])))
    return out

def replay_small(f, rows, seg):
    """READ-LEVEL ONLY: the small-molecule bodies need the RDKit/lookup tables of T9-11; here the record is read through the same call and a digest of its properties is stored so draft and candidate outputs can be compared."""
    cols = ["item_id", "l1_dataset", "l1_key", "l1_ordinal"]; t = pq.read_table(f, columns=cols); out = []
    for i in rows:
        r = {c: t[c][i].as_py() for c in cols}; rid = "%s:v2:%012d" % (r["l1_key"], r["l1_ordinal"])           # lbdd / MoleculeNet are v2 units: key:v2:ordinal
        try:
            try:
                row = reader.read_record(rid, dataset=r["l1_dataset"], columns=None)
            except KeyError:                                   # MoleculeNet (source-42887feb0c12) records use the plain form key:ordinal
                rid = "%s:%012d" % (r["l1_key"], r["l1_ordinal"]); row = reader.read_record(rid, dataset=r["l1_dataset"], columns=None)
            d = json.dumps({k: str(v)[:4000] for k, v in sorted(row.items()) if not k.startswith("_") and k != "raw_record"}, sort_keys=True)
            out.append(rec_ok("small", r["l1_dataset"], r["item_id"], rid, True, sha(d.encode()), "read-level digest only"))
        except Exception as e:
            out.append(rec_ok("small", r["l1_dataset"], r["item_id"], rid, False, "", "%s(%s)" % (type(e).__name__, str(e)[:240])))
    return out


# ------------------------------------------------------------------ f12: datasets of the f1 (table) and f2 (FASTQ/MTX) families that T2 registers in candidate2
# Call patterns are the ones T9 builders use: read_record(rid, dataset=ds) [T9-10 replay_ext], read_record(rid, dataset=ds, columns=<source names>) [the A-text pattern; the 08:35Z regression mode:
# KeyError 'unknown columns'], read_batch(rids, columns=["payload","ordinal"], dataset=ds) [T9-12 s5_checks mtx_reader], read_many(rids, dataset=ds, with_raw=False) [T10 style].
# ok = all four paths return the same payload and no error; got_sha256 = digest of the payload (compare across runs: control = live default via the v2 fallback, later candidate2). shortcut: scan() is not exercised (no T9 builder calls it), add when T2 pins its signature.
F12_DS = ["jglaser-binding-affinity", "open-alphaseq", "protein-epistasis", "stitch", "bindingdb", "pubchem-cid", "w1-nonprotein", "proteina-training-index", "source-3361f6950cf1", "source-1b5a15586ce7", "source-0975d15c28a0",
          "source-545bc49813eb", "source-1fd0ec1af2eb", "source-10e11a844d41", "source-d5915ab673d7", "source-42887feb0c12", "lbdd", "nas4-supplemental:mtx", "nas4-supplemental:fastq"]

def dg(x): return sha(json.dumps(x, sort_keys=True, default=str).encode())

def f12_tasks(rng):
    out = []; want = ARGS.f12_ds.split(",") if ARGS.f12_ds else None
    for key in F12_DS:
        ds, _, kind = key.partition(":")
        if want and key not in want and ds not in want: continue
        if kind:   # nas4-supplemental: ids from the T9-12 unit table (kind fastq: one id in each of the 996 fastq keys T9-12 cites; kind mtx: --f12-n keys); rid as s5_checks.rid_of: '<read_key>:v2:<ordinal:012d>'
            tu = [u for u in pq.read_table(ARGS.t12_units).to_pylist() if u["kind"] == kind and u["read_key"]]; tu.sort(key=lambda u: u["key"])
            if kind == "mtx": tu = rng.sample(tu, min(3 if ARGS.tiny else ARGS.f12_n, len(tu)))
            elif ARGS.tiny: tu = tu[:3]
            rids = [("%s:v2:%012d" if u["schema_version"].endswith("v2") else "%s:%012d") % (u["read_key"], rng.randrange(u["records"])) for u in tu]
            out.append(("f12", (key, rids), None, "f12")); continue
        t = pq.read_table(ARGS.v2_catalog + ds + ".parquet").to_pylist()   # dedup_class is missing in some v2 catalog files: u.get
        t = [u for u in t if u.get("dedup_class") in (None, "None") and u["records"] and (not kind or re.search({"mtx": r"mtx|expression-atlas|matrix", "fastq": r"fastq"}[kind], u["source_uri"] or "", re.I))]
        t = [u for u in t if os.path.isdir(u["output"] + "/records")]
        if not t: out.append(("f12", (key, []), None, "f12")); continue
        w = [u["records"] for u in t]; picks = collections.Counter(rng.choices(range(len(t)), weights=w, k=3 if ARGS.tiny else ARGS.f12_n))
        rids = []
        for i, c in sorted(picks.items()):
            u = t[i]; f = sorted(glob.glob(u["output"] + "/records/*.parquet"))[0]
            x = pq.ParquetFile(f).read_row_group(0, columns=["record_id", "ordinal"]).slice(0, 1).to_pylist()[0]
            pre, _, tail = x["record_id"].rpartition(":"); wd = len(tail) if len(tail) > 1 else 0
            if not pre.startswith(u["key"]): pre = u["key"] + (":v2" if str(u.get("schema_version")).endswith("v2") else "")   # packed output dirs hold the records of several keys: take this unit's own key (found in the first n150 draft control: 5 w1-nonprotein ids built from another key's prefix)   # prefix and zero-pad width of this unit (as T9-10 extlib.rid_fmt)
            for o in sorted(rng.sample(range(u["records"]), min(c, u["records"]))): rids.append("%s:%s" % (pre, str(o).zfill(wd) if wd else str(o)))
        out.append(("f12", (key, rids), None, "f12"))
    return out

def replay_f12(arg, rows_unused, seg):
    # each call pattern runs and fails on its own; ok = no pattern failed and all payloads equal the reference payload.
    # reference payload = pattern 1 (default read_record row) payload; if that row has no 'payload' key (default row of a v3 FASTQ unit, T2 known gap) it is the payload of pattern 3 (read_batch columns payload,ordinal).
    # got_sha256 (compared with the control) = digest of the reference payload (or of the reader.payload() retry when pattern 3 failed and there is no pattern-1 payload).
    # note column: 'P1_NO_PAYLOAD' = pattern 1 returned no payload (counted separately, not a failure); 'MANY_NO_PAYLOAD' = read_many default row without payload.
    key, rids = arg; ds = key.partition(":")[0]; out = []
    if not rids: return [rec_ok("f12", key, "-", "-", False, "", "no usable unit in the v2 catalog for this dataset")]
    skip = ("payload", "raw_record", "ordinal", "record_id", "_payload_source")
    for rid in rids:
        errs = []; notes = []; base = ""
        def run(name, fn):
            try: return fn()
            except Exception as e: errs.append("%s: %s %s" % (name, type(e).__name__, str(e)[:160])); return None
        r1 = run("read_record", lambda: reader.read_record(rid, dataset=ds))
        p1 = r1.get("payload") if isinstance(r1, dict) else None
        if r1 is not None and p1 is None: notes.append("P1_NO_PAYLOAD")
        r4 = run("read_batch(payload,ordinal)", lambda: next(iter(reader.read_batch([rid], columns=["payload", "ordinal"], dataset=ds)))[1])   # T9-12 s5_checks mtx_reader pattern
        p4 = r4.get("payload") if isinstance(r4, dict) else None
        ref = p1 if p1 is not None else p4
        if p1 is not None and p4 is not None and dg(p4) != dg(p1): errs.append("read_batch(payload,ordinal): payload differs")
        if r4 is not None and p4 is None: errs.append("read_batch(payload,ordinal): returned no payload")
        if r1 is not None:
            names = [k for k in sorted(ref) if not str(k).startswith("_")][:8] if isinstance(ref, dict) else [k for k in sorted(r1) if k not in skip][:8]   # source names ('_'-prefixed payload keys are reader metadata)
            r3 = run("read_record(columns=names)", lambda: reader.read_record(rid, dataset=ds, columns=names) if names else r1)
            if r3 is not None and isinstance(ref, dict) and not all(dg((r3.get("payload") or {}).get(k)) == dg(ref.get(k)) for k in names): errs.append("read_record(columns=names): values differ")
        if ds == "nas4-supplemental":   # T9-12 tab_replay/fastq_replay pattern, separate from the one above
            r6 = run("read_batch(ordinal,payload,raw_record)", lambda: next(iter(reader.read_batch([rid], columns=["ordinal", "payload", "raw_record"], dataset=ds)))[1])
            p6 = r6.get("payload") if isinstance(r6, dict) else None
            if r6 is not None and (p6 is None or (ref is not None and dg(p6) != dg(ref))): errs.append("read_batch(ordinal,payload,raw_record): payload missing or differs")
            if r4 is None or r6 is None:   # one retry through reader.payload(), reported separately
                pp = run("RETRY reader.payload()", lambda: reader.payload(rid, dataset=ds))
                if pp is not None:
                    if ref is None: ref = pp
                    errs.append("RETRY reader.payload() returned; " + ("equal to the reference payload" if dg(pp) == dg(ref) else "differs from the reference payload"))
        r5 = run("read_many", lambda: next(iter(reader.read_many([rid], dataset=ds, with_raw=False)))[1])
        if r5 is not None and ref is not None:
            p5 = r5.get("payload")
            if p5 is None: notes.append("MANY_NO_PAYLOAD")
            elif dg(p5) != dg(ref): errs.append("read_many: payload differs")
        base = dg(ref) if ref is not None else (dg({k: r1.get(k) for k in sorted(r1) if k not in skip}) if r1 is not None else "")
        fails = [e for e in errs if not e.startswith("RETRY")]
        out.append(rec_ok("f12", key, rid, rid, not fails and r1 is not None, base, "; ".join(notes + errs)[:600]))
    return out

def run_task(task):
    kind, arg, rows, seg = task
    try: reader.clear_caches()
    except Exception: pass
    return dict(A=replay_A, pmc_oa=replay_A, protein=replay_protein, compound=replay_compound, rna=replay_rna, silva=replay_rna, struct=replay_struct, zinc=replay_zinc, small=replay_small, f12=replay_f12)[kind](arg, rows, seg if kind not in ("A", "pmc_oa", "rna", "silva") else kind)

def build_tasks(lines):
    rng = random.Random(ARGS.seed); tasks = []
    ds_A = ["pubmed", "biorxiv-abstracts-api-partial", "biorxiv-europe-pmc", "pes2o-v3", "pmc-common-pile", "finefineweb", "fineweb-edu-sample-10bt", "moltextnet", "source-ccf889fe6089", "uspto-rxn-interleaved"]
    nz = lambda files: [f for f in files if pq.ParquetFile(f).metadata.num_rows > 0]
    if "A" in lines:
        per = {ds: nz(sorted(glob.glob("%sa-20261111-r1/items/%s/*.parquet" % (R, ds)))) for ds in ds_A}
        allf = [f for ds in ds_A for f in per[ds]]
        for f, rs in pick_rows(allf, SIZES["A_global"], rng).items(): tasks.append(("A", f, rs, "A"))
        for ds in ds_A:
            for f, rs in pick_rows(per[ds], ARGS.per_ds, rng).items(): tasks.append(("A", f, rs, "A"))
    if "pmc_oa" in lines:
        for f, rs in pick_rows(nz(sorted(glob.glob(R + "t9-09-pmc-oa-20261111/items/*.parquet"))), SIZES["pmc_oa"], rng).items(): tasks.append(("pmc_oa", f, rs, "pmc_oa"))
    if "protein" in lines:
        v1 = sorted(glob.glob(N3 + "prot-pack-s20261111/items/B/prot-pack-v1/*.parquet")); v2 = sorted(glob.glob(N3 + "prot-pack-s20261111/items/B/prot-pack-v2-nosec/*.parquet"))
        for f, rs in pick_rows(v1, SIZES["protein"], rng).items(): tasks.append(("protein", f, rs, "v1"))
        for f, rs in pick_rows(v2, SIZES["protein_patch"], rng).items(): tasks.append(("protein", f, rs, "v2"))
    if "compound" in lines:
        b3 = sorted(glob.glob(N3 + "t9-05-cpd-20261111/items/build3/u*.parquet")); pat = sorted(glob.glob(N3 + "t9-05-cpd-20261111/patch/isolation_hold/items/*/u*.parquet"))
        for f, rs in pick_rows(b3, SIZES["compound"], rng).items(): tasks.append(("compound", f, rs, "build3"))
        for f, rs in pick_rows(pat, SIZES["compound_patch"], rng).items(): tasks.append(("compound", f, rs, "patch"))
    if "rna" in lines:
        fs = sorted(glob.glob(R + "t9-07-gene-rna-20261111/items-main/B/rna-pack-v1/rnacentral__*.parquet")); sv = sorted(glob.glob(R + "t9-07-gene-rna-20261111/items-main/B/rna-pack-v1/silva*.parquet"))
        for f, rs in pick_rows(fs, SIZES["rna"], rng).items(): tasks.append(("rna", f, rs, "rna"))
        for f, rs in pick_rows(sv, SIZES["silva"], rng).items(): tasks.append(("silva", f, rs, "silva"))
    if "struct" in lines:
        v1 = sorted(glob.glob(R + "struct-pack-s20261111/items/B/struct-pack-v1/*.parquet")); pt = sorted(glob.glob(R + "struct-pack-s20261111/patch/items/B/struct-pack-v2-protected/*.parquet"))
        for f, rs in pick_rows(v1, SIZES["struct"], rng).items(): tasks.append(("struct", f, rs, "v1"))
        for f, rs in pick_rows(pt, SIZES["struct_patch"], rng).items(): tasks.append(("struct", f, rs, "patch"))
    if "zinc" in lines:
        sys.path.insert(0, TK + "/09-build-long-tail/code"); import zinc_check as ZC, zinclib as Z
        T, picks, tot = ZC.pick_items(SIZES["zinc"], ARGS.seed)
        by = collections.defaultdict(list)
        for tid, j in picks: by[tid].append(j)
        for tid, js in by.items(): tasks.append(("zinc", (tid, js), None, "zinc"))
    if "small" in lines:
        fs = nz(sorted(glob.glob(R + "t9-11-small-20261111/items/B/small-mol-v1/*.parquet")) + sorted(glob.glob(R + "t9-11-small-20261111/patch/small-mol-qm9/items/**/*.parquet", recursive=True)))
        for f, rs in pick_rows(fs, SIZES["small"], rng).items(): tasks.append(("small", f, rs, "small"))
    if "f12" in lines: tasks += f12_tasks(random.Random(ARGS.seed + 12))
    return tasks

H = os.path.dirname(os.path.abspath(__file__))
def find_row(files, item_col, item_id):
    for f in files:
        try: t = pq.read_table(f, columns=[item_col])
        except Exception: continue
        col = t[item_col].to_pylist()
        if item_id in col: return f, col.index(item_id)
    return None, None
def one(o):
    ds = o["dataset"]; base = dict(dataset=ds, item_id=o["item_id"], hash_of=o["hash_of"], want=o["sha256"])
    try: reader.clear_caches()
    except Exception: pass
    try:
        if o["hash_of"] == "A_text_item":
            sys.path.insert(0, TK + "/03-build-a-text"); import a_render as R_
            row = reader.read_record(o["record_id"], dataset=ds, columns=o["columns"])
            pay = row.get("payload") if isinstance(row.get("payload"), dict) else None
            vals = [(pay.get(c) if pay is not None else row.get(c)) for c in o["columns"]]
            g = hashlib.sha256(R_.compose(vals)[o["span"][0]:o["span"][1]].encode("utf-8")).hexdigest()
            return dict(base, ok=g == o["sha256"], got=g, err="" if g == o["sha256"] else "hash mismatch")
        if ds == "zinc20-2d":
            tid = int(o["tranche"].lstrip("t")); zid = o["item_id"].split(":", 1)[1]
            fs = sorted(glob.glob("%st9-09-zinc20-20261111/items/t%04d/p*.parquet" % (R, tid)))
            import pyarrow as pa
            tb = pa.concat_tables([pq.read_table(x, columns=["zinc_id"]) for x in fs]).column("zinc_id").to_pylist(); j = [str(v) for v in tb].index(zid)
            r = replay_zinc((tid, [j]), None, "zinc")[0]
        else:
            if ds in ("uniprot-trembl", "uniprot-swiss-prot"):
                v1 = sorted(glob.glob(N3 + "prot-pack-s20261111/items/B/prot-pack-v1/*.parquet")); f, i = find_row(v1, "item_id", o["item_id"]); fn, seg = replay_protein, "v1"
            elif ds == "pubchem-2d-sdf":
                f, i = find_row(sorted(glob.glob(N3 + "t9-05-cpd-20261111/items/build3/u*.parquet")), "item_id", o["item_id"]); fn, seg = replay_compound, "build3"
            elif ds == "wwpdb-mmcif":
                f, i = find_row(sorted(glob.glob(R + "struct-pack-s20261111/items/B/struct-pack-v1/*.parquet")), "item_id", o["item_id"]); fn, seg = replay_struct, "v1"
            else:
                f, i = find_row(sorted(glob.glob(R + "t9-07-gene-rna-20261111/items-main/B/rna-pack-v1/*.parquet")), "item_id", o["item_id"]); fn, seg = replay_rna, "rna"
            if f is None: return dict(base, ok=False, got="", err="item_id not found in item table")
            r = fn(f, [i], seg)[0]
        # replay_* compares against the item table's own content_sha256 (== ledger sha256 by construction)
        return dict(base, ok=r["ok"], got=r["got_sha256"], err=r["error"])
    except Exception as e:
        return dict(base, ok=False, got="", err="%s(%s)" % (type(e).__name__, str(e)[:240]))

def main_ledger():
    t0 = time.time(); rows = [json.loads(l) for l in open(ARGS.ledger)]
    with mp.get_context("fork").Pool(ARGS.workers) as p: res = p.map(one, rows, chunksize=1)
    json.dump(dict(reader_module=reader.__file__, reader_sha256=hashlib.sha256(open(reader.__file__, "rb").read()).hexdigest(), reader_CATALOG=reader.CATALOG, env_L1_V3_CATALOG=os.environ.get("L1_V3_CATALOG"), n=len(res), seconds=round(time.time() - t0, 1), results=res), open(ARGS.out + ".json", "w"), indent=1)
    by = collections.defaultdict(lambda: [0, 0])
    for x in res: k = ("BINDING A-text" if x["hash_of"] == "A_text_item" else "informational") + "|" + x["dataset"]; by[k][0] += 1; by[k][1] += (not x["ok"])
    for k, v in sorted(by.items()): print(k, "n", v[0], "failed", v[1])
    print(reader.__file__, reader.CATALOG, flush=True); sys.stdout.flush(); os._exit(0)

def main():
    if ARGS.ledger: return main_ledger()
    lines = [x for x in ARGS.lines.split(",") if x]; t0 = time.time(); res = []
    tl = [l for l in lines if l != "gene"]
    tasks = build_tasks(tl)
    nitems = sum(len(t[2]) if t[2] is not None else len(t[1][1]) for t in tasks)
    print("tasks", len(tasks), "items", nitems, "workers", ARGS.workers, "catalog", ARGS.catalog, "reader", ARGS.reader_ops, flush=True)
    ctx = mp.get_context("fork")
    with ctx.Pool(ARGS.workers) as p:
        for out in p.imap_unordered(run_task, tasks, chunksize=1): res += out
    gene = None
    if "gene" in lines:
        gj = ARGS.out + ".gene.builder.json"
        cmd = [sys.executable, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "run_builder_replay.py")] + (["--reader-ops", ARGS.reader_ops] if ARGS.reader_ops else []) + (["--catalog", ARGS.catalog] if ARGS.catalog else []) + ["--",
               TK + "/07-build-gene-rna-pack/code/replay.py", "--out", R + "t9-07-gene-rna-20261111", "--tag", "main", "--kind", "gene", "--n", str(3 if ARGS.tiny else 400), "--seed", str(ARGS.seed + 5), "--procs", str(ARGS.workers), "--json", gj]
        r = subprocess.run(cmd, capture_output=True, text=True); gene = json.load(open(gj)) if os.path.exists(gj) else dict(error=(r.stdout + r.stderr)[-500:])
    os.makedirs(os.path.dirname(os.path.abspath(ARGS.out)), exist_ok=True)
    with open(ARGS.out + ".csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["line", "dataset", "item_id", "record_id", "ok", "got_sha256", "error"]); w.writeheader(); w.writerows(sorted(res, key=lambda x: (x["line"], x["dataset"], x["item_id"])))
    by = collections.defaultdict(lambda: [0, 0, collections.Counter()])
    for x in res:
        k = (x["line"], x["dataset"]); by[k][0] += 1; by[k][1] += (not x["ok"])
        if not x["ok"]: by[k][2][x["error"][:120]] += 1
    summ = dict(catalog=ARGS.catalog, reader_ops=ARGS.reader_ops, reader_module=reader.__file__, reader_sha256=hashlib.sha256(open(reader.__file__, "rb").read()).hexdigest(), reader_CATALOG=reader.CATALOG, seed=ARGS.seed, workers=ARGS.workers, threads="none: one process per worker, pyarrow cpu/io threads = 1",
                items=len(res), failed=sum(1 for x in res if not x["ok"]), seconds=round(time.time() - t0, 1), gene_builder_replay=gene,
                by_group={"%s|%s" % k: dict(n=v[0], failed=v[1], errors=dict(v[2])) for k, v in sorted(by.items())})
    json.dump(summ, open(ARGS.out + ".summary.json", "w"), indent=1); print(json.dumps({k: summ[k] for k in ("catalog", "reader_module", "reader_CATALOG", "items", "failed", "seconds")}), flush=True)
    sys.stdout.flush(); os._exit(0)      # the pool/reader state can keep the process alive after the work is done (seen twice); exit explicitly so the lease is released

if __name__ == "__main__":
    main()
