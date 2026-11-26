#!/usr/bin/env python3
"""T9-10 Phase B: render prot-pack recipe 3 (base body + external sections) per UniProt-part bucket.
For every item with at least one external candidate row: base facets/body exactly as T9-04 (recipe 1, or recipe 2 for protected-seq items), external facets from the
Phase A candidate tables, selection + budget, protected screens (text13, PDB ids, line floor), content hash. Items without candidates are not written (v1/v2 rows stay).
usage: build_b.py PROCS [--buckets a,b,c] [--tok-mod N] [--facet-mod N]"""
import os, sys
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable, "-s"] + sys.argv)
import argparse, glob, hashlib, json, multiprocessing as mp, time, traceback
from pathlib import Path
HERE = os.path.dirname(os.path.abspath(__file__))
P4 = HERE + "/../../04-build-protein-pack/code"
sys.path.insert(0, HERE); sys.path.insert(0, P4); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
import common as C, extlib as X, render_ext as RX
import protpack as PP, render_v2 as R2, build_part as BP
from ops.pool_mvp_v1 import screen_v1 as S
pa.set_cpu_count(1); pa.set_io_thread_count(2)
G = {}
KINDS = {"go": "go_goa", "ipr": "domain_match", "pfam": "pfam_region", "ixn": "interaction", "pw": "pathway", "lig": "ligand"}
RECIPE_SHA = hashlib.sha256(open(HERE + "/render_ext.py", "rb").read()).hexdigest()
V2_SHA = R2.SELF_SHA256
S_NOITEM = 17
S_LICENSE = 18
PRIO = {10: 7, 11: 6, 12: 5, 13: 4, 18: 3, 14: 2, 17: 1}

SI = pa.string(); II = pa.int64(); BB = pa.bool_()
ITEM_TYPES = dict(BP.ITEM_TYPES, seq_withheld=BB, base_recipe_version=II, base_content_sha256=SI, base_n_bytes=II, ext_n_bytes=II, ext_total_by_kind=SI, ext_kept_by_kind=SI,
                  ext_dropped_by_reason=SI, ext_raw_rows_by_kind=SI, n_tokens_base=II, ext_withheld_protected=II, base_matches_released=BB)
ITEM_COLS = list(ITEM_TYPES)
FAC_TYPES = dict(item_id=SI, facet_idx=II, facet_kind=SI, facet_key=SI, l1_dataset=SI, src_refs=pa.list_(SI), render_key=SI, evidence_level=II, license_id=SI, state=SI,
                 fragment_sha256=SI, n_src_rows=II)
FAC_COLS = list(FAC_TYPES)
LICMAP = None


def init(cfg):
    G["cfg"] = cfg
    G["goterm"], _ = X.obo_terms()
    G["pfn"], _ = X.pfam_names()
    G["SC"] = S.Screener(S.B + "/screen-v1")
    G["pdb"] = {x.upper() for x in G["SC"].pdb}
    G["protA"] = set(json.load(open(C.PACK + "/protected/seqA_sha256.json")))
    G["protB"] = np.load(C.PACK + "/protected/seqB_prefix.npy", mmap_mode="r")
    G["override"] = {}
    from tokenizers import Tokenizer
    G["tok"] = Tokenizer.from_file(BP.TOK)
    nos = {}
    for f in sorted(glob.glob(C.PACK + "/items/B/prot-pack-v2-nosec/*.parquet")):
        t = pq.read_table(f, columns=["item_id", "content_sha256"])
        nos.update(zip(t["item_id"].to_pylist(), t["content_sha256"].to_pylist()))
    G["nosec"] = nos
    G["lic"] = json.load(open(HERE + "/../item-license-registry.json"))["registry"]
    G["hold"] = frozenset([k for k, v in G["lic"].items() if v["verdict"] != "ALLOW"] + [x for x in cfg.get("hold_extra", "").split(",") if x])


def tokcount(s):
    return len(G["tok"].encode(s).ids)


def load_bucket(b):
    """candidate tables of bucket b -> {kind: (part ndarray, akey ndarray, table)} sorted by (part, akey, src, ord)"""
    out = {}
    for k in KINDS:
        fs = sorted(glob.glob("%s/cand/%s/b%03d/g*.parquet" % (C.OUT, k, b)))
        if not fs:
            continue
        t = pa.concat_tables([pq.read_table(f) for f in fs])
        part = t["part"].to_numpy(); ak = t["akey"].to_numpy(); sr = t["src"].to_numpy(); od = t["ord"].to_numpy()
        o = np.lexsort((od, sr, ak, part))
        t = t.take(pa.array(o))
        out[k] = (t["part"].to_numpy(), t["akey"].to_numpy(), t)
    return out


def rows_of(k, tbl, lo, hi):
    return tbl.slice(lo, hi - lo).to_pylist()


def process_part(pid, partrow, cand, cfg, acc):
    """-> (items rows, facet rows, outcome list, hits list, stats)"""
    dataset, unit, part = partrow
    seed = cfg["seed"]
    rec = pq.read_table(unit + "/records/" + part, columns=["record_id", "ordinal", "accession", "entry_name", "description", "organism", "taxid", "sequence", "length",
                                                           "src_status", "src_gene_names", "src_keywords"])
    py = rec.to_pydict(); n = rec.num_rows
    # candidate groups of this part: kind -> {akey: [row dicts]}
    groups = {}
    for k, (parr, akarr, tbl) in cand.items():
        lo = int(np.searchsorted(parr, pid, "left")); hi = int(np.searchsorted(parr, pid, "right"))
        if hi == lo:
            continue
        rows = rows_of(k, tbl, lo, hi)
        g = {}
        for r in rows:
            g.setdefault(r["akey"], []).append(r)
        groups[k] = g
    st = dict(items=0, ext_items=0, no_item=0)
    items = {c: [] for c in ITEM_COLS}; fac = {c: [] for c in FAC_COLS}; outc = []; hits = []
    if not groups:
        return items, fac, outc, hits, st
    need = set()
    for g in groups.values():
        need |= set(g)
    ids_need = [i for i in range(n) if py["accession"][i] and C.enc(py["accession"][i]) in need]
    seen_keys = set()
    if ids_need:
        ids = [py["record_id"][i] for i in ids_need]
        ords = [py["ordinal"][i] for i in ids_need]
        lo = (min(ords), min(ids)); hi = (max(ords), max(ids))
        feats = BP.group(BP.read_children(unit, "features", lo, hi, ["record_id", "key", "location", "qualifiers"]), ["key", "location", "qualifiers"])
        xrefs = BP.group(BP.read_children(unit, "xrefs", lo, hi, ["record_id", "database", "id", "rest"]), ["database", "id", "rest"])
        lines = BP.group(BP.read_children(unit, "lines", lo, hi, ["record_id", "tag", "text"], ["CC", "RN", "RX", "RT"]), ["tag", "text"])
    # released base hashes for the cross-check
    stem = "%s__%s__%s" % (dataset, Path(unit).name[:40].replace("/", "_"), part.replace(".parquet", ""))
    rel = {}
    f1 = C.PACK + "/items/B/prot-pack-v1/" + stem + ".parquet"
    if os.path.exists(f1):
        t = pq.read_table(f1, columns=["item_id", "content_sha256"]); rel = dict(zip(t["item_id"].to_pylist(), t["content_sha256"].to_pylist()))
    for i in ids_need:
        r = {k: py[k][i] for k in py}
        acc_s = r["accession"]; ak = C.enc(acc_s); item_id = "B:uniprot:" + acc_s; rid = r["record_id"]
        cands = {k: g[ak] for k, g in groups.items() if ak in g}
        seen_keys.add(ak)
        def no_item(reason):
            for k, rs in cands.items():
                for c in rs: outc.append((c["src"], c["ord"], S_NOITEM))
            st["no_item"] += 1
        if not acc_s or not r["sequence"]:
            no_item("no_seq"); continue
        ln = lines.get(rid, [])
        cc = PP.cc_blocks([t for tag, t in ln if tag == "CC"])
        refs = PP.refs_from_lines([(tag, t) for tag, t in ln if tag in ("RN", "RX", "RT")])
        F = PP.make_facets(r, feats.get(rid, []), cc, refs, xrefs.get(rid, []), dataset, G["override"])
        nosec = item_id in G["nosec"]
        if nosec:
            F[0]["state"] = "withheld_protected"
        if F[1]["state"] != "rendered":
            no_item("annot"); continue
        kept_b, total_b, keptn_b = PP.truncate(F, item_id, seed)
        base = R2.render({"anchor_value": acc_s}, kept_b) if nosec else PP.render({"anchor_value": acc_s}, kept_b)
        bsha = hashlib.sha256(base.encode()).hexdigest()
        match = (bsha == G["nosec"][item_id]) if nosec else (rel.get(item_id) == bsha)
        base_go = {f["key"] for f in F if f["facet_kind"] == "go"}
        # external facets
        facets = []
        raw = {}
        for k, rs in cands.items():
            raw[KINDS[k]] = len(rs)
            if k == "go": facets += RX.facets_go(rs, G["goterm"], base_go)
            elif k == "ipr": facets += RX.facets_ipr(rs)
            elif k == "pfam": facets += RX.facets_pfam(rs, G["pfn"])
            elif k == "ixn": facets += RX.facets_ixn(rs, ak)
            elif k == "pw": facets += RX.facets_pw(rs)
            elif k == "lig": facets += RX.facets_lig(rs, G["pdb"])
        kept, dropped, total = RX.select(facets, item_id, seed, G["hold"])
        # protected screens on the appended text; exact text hits drop lines (leave-one-out, section then row)
        ext = RX.render_ext(kept)
        SC = G["SC"]
        prot_events = []
        def hit_text(t):
            if not t: return False
            rr = SC.text(t)
            return rr is not None and rr[0] == "HIT_EXACT"
        guard = 0
        while kept and hit_text(RX.render_ext(kept)) and guard < 200:
            guard += 1
            ev = SC.text(RX.render_ext(kept))[1]
            drop = None
            for f in kept:
                if not hit_text(RX.render_ext([x for x in kept if x is not f])): drop = f; break
            if drop is None:
                drop = kept[-1]
            kept = [x for x in kept if x is not drop]; dropped.append((drop, "protected")); prot_events.append(("text13", drop["kind"], drop["key"], ev))
        ext = RX.render_ext(kept)
        for f, why in dropped:
            if why == "protected" and f.get("protected"):
                prot_events.append(("pdb_id", f["kind"], f["key"], f["frag"][:60]))
        # line floor against the protected sequence-line registry (lines >= 32 chars)
        for l in [x for x in ext.split("\n") if len(x) >= 32]:
            h = hashlib.sha256(l.encode()).digest(); p = np.uint64(int.from_bytes(h[:8], "big")); kk = np.searchsorted(G["protB"], p)
            st["floor_checks"] = st.get("floor_checks", 0) + 1
            if kk < len(G["protB"]) and G["protB"][kk] == p:
                st["floor_hits"] = st.get("floor_hits", 0) + 1; hits.append((item_id, "line_floor", "", h.hex()))
        for ev in prot_events:
            hits.append((item_id, ev[0], ev[1] + ":" + ev[2], ev[3]))
        kept_keys = {id(f) for f in kept}
        # outcomes
        for f in facets:
            if id(f) in kept_keys: stf = 10
            else:
                why = next(w for g_, w in dropped if g_ is f)
                stf = {"truncated": 11, "dupbase": 12, "protected": 13, "license": 18}[why]
            if f["mode"] == "all":
                for s_, o_ in f["src"]: outc.append((s_, o_, stf))
            else:
                for s_, o_ in f["src"]:
                    if (s_, o_) == f["best"] or stf == 12: outc.append((s_, o_, stf))
                    else: outc.append((s_, o_, 14))
        st["items"] += 1
        for kd in raw: st["cand_items_" + kd] = st.get("cand_items_" + kd, 0) + 1
        for kd in {f["kind"] for f in facets}: st["facet_items_" + kd] = st.get("facet_items_" + kd, 0) + 1
        if not kept:
            st["items_all_dropped"] = st.get("items_all_dropped", 0) + 1
            continue
        body = base + ext
        b = body.encode("utf-8"); ch = hashlib.sha256(b).hexdigest()
        evs = [f["ev"] for f in kept_b] + [f["ev"] for f in kept]
        lics = {f["lic"][0] for f in kept_b}
        for f in kept:
            for lid in f["lic"]: lics.add("PERMITTED_INTERNAL_NONCOMMERCIAL:" + lid)
        # strictest: ext ids have strictness 2, base cc-by-4.0 has 1
        strict = min("PERMITTED_INTERNAL_NONCOMMERCIAL:" + lid for f in kept for lid in f["lic"])
        ext_total = dict(total); ext_kept = {}
        for f in kept: ext_kept[f["kind"]] = ext_kept.get(f["kind"], 0) + 1
        reasons = {}
        for f, why in dropped: reasons[why] = reasons.get(why, 0) + 1
        tot_all = dict(total_b); tot_all.update(ext_total); kept_all = dict(keptn_b); kept_all.update(ext_kept)
        ntok = nbase = None
        if int(hashlib.sha256(("tok|" + item_id).encode()).hexdigest()[:8], 16) % (cfg["tok_mod_sp"] if dataset == "uniprot-swiss-prot" else cfg["tok_mod"]) == 0:
            ntok = tokcount(body); nbase = tokcount(base); st["tok_items"] = st.get("tok_items", 0) + 1; st["tokens_v3"] = st.get("tokens_v3", 0) + ntok; st["tokens_base"] = st.get("tokens_base", 0) + nbase
        row = dict(item_id=item_id, logical_id=item_id, item_type="B", anchor_ns="uniprot", anchor_value=acc_s, chunk_idx=None, n_chunks=None, provenance="rendered",
                   recipe_id="prot-pack", recipe_version=3, recipe_code_sha256=RECIPE_SHA, content_sha256=ch, n_chars=len(body), n_bytes=len(b), n_tokens_text=ntok,
                   facets_total_by_kind=json.dumps(tot_all, sort_keys=True), facets_kept_by_kind=json.dumps(kept_all, sort_keys=True),
                   facets_truncated=any(tot_all.get(k_, 0) > kept_all.get(k_, 0) for k_ in tot_all), withheld_protected=(1 if nosec else 0) + sum(1 for g_, w in dropped if w == "protected"),
                   withheld_license=sum(1 for f in F if f["state"] == "withheld_license") + sum(1 for g_, w in dropped if w == "license"), evidence_best=min(evs), evidence_worst=max(evs), license_id=strict,
                   license_ids=sorted(lics, key=str), split=PP.split_of("uniprot", acc_s), exposure_group="ent:uniprot:" + acc_s,
                   parent_ids=["uniprot:" + acc_s] + ["pdb:" + f["payload"]["id"].lower() for f in kept_b if f["facet_kind"] == "structure"] + sorted({"pdb:" + f["key"].split("|")[0].lower() for f in kept if f["kind"] == "ligand"}),
                   build_id=cfg["build_id"], build_seed=seed, l1_dataset=dataset, l1_key=rid.split(":")[0], l1_ordinal=int(r["ordinal"]), reviewed=(r["src_status"] == "Reviewed"),
                   seq_withheld=nosec, base_recipe_version=2 if nosec else 1, base_content_sha256=bsha, base_n_bytes=len(base.encode()), ext_n_bytes=len(ext.encode()),
                   ext_total_by_kind=json.dumps(ext_total, sort_keys=True), ext_kept_by_kind=json.dumps(ext_kept, sort_keys=True), ext_dropped_by_reason=json.dumps(reasons, sort_keys=True),
                   ext_raw_rows_by_kind=json.dumps(raw, sort_keys=True), n_tokens_base=nbase, ext_withheld_protected=sum(1 for g_, w in dropped if w == "protected"), base_matches_released=bool(match))
        for c in ITEM_COLS: items[c].append(row[c])
        st["ext_items"] += 1; st["base_mismatch"] = st.get("base_mismatch", 0) + (0 if match else 1)
        for kd, v in ext_kept.items(): st["kept_" + kd] = st.get("kept_" + kd, 0) + 1
        for kd in raw: st["cand_" + kd] = st.get("cand_" + kd, 0) + 1
        if dataset in cfg["facets_all"] or int(hashlib.sha256(("fac|" + item_id).encode()).hexdigest()[:8], 16) % cfg["facet_mod"] == 0:
            idx = len(kept_b)
            for f in kept:
                vals = dict(item_id=item_id, facet_idx=idx, facet_kind=f["kind"], facet_key=f["key"], l1_dataset="seven-source-groups", src_refs=["%d:%d" % x for x in f["src"]],
                            render_key=f["rk"], evidence_level=f["ev"], license_id="PERMITTED_INTERNAL_NONCOMMERCIAL:" + f["lic"][0], state="rendered",
                            fragment_sha256=hashlib.sha256(f["frag"].encode()).hexdigest(), n_src_rows=len(f["src"]))
                idx += 1
                for c in FAC_COLS: fac[c].append(vals[c])
            for f, why in dropped:
                vals = dict(item_id=item_id, facet_idx=-1, facet_kind=f["kind"], facet_key=f["key"], l1_dataset="seven-source-groups", src_refs=["%d:%d" % x for x in f["src"]],
                            render_key=f["rk"], evidence_level=f["ev"], license_id="PERMITTED_INTERNAL_NONCOMMERCIAL:" + f["lic"][0], state={"truncated": "truncated", "dupbase": "duplicate_of_base", "protected": "withheld_protected", "license": "withheld_license"}[why],
                            fragment_sha256=None, n_src_rows=len(f["src"]))
                for c in FAC_COLS: fac[c].append(vals[c])
    # candidate rows of accessions that have no record in this part (cannot happen: part id came from the same file) are reported
    st["akeys_unmatched"] = len(need - seen_keys)
    return items, fac, outc, hits, st


def run_bucket(b):
    cfg = G["cfg"]; out = Path(C.OUT) / cfg["sub"]
    mark = out / "stats" / ("b%03d.json" % b)
    if mark.exists():
        return b, None
    t0 = time.time()
    parts = pq.read_table(C.OUT + "/parts.parquet").to_pylist()
    pids = [p["part_id"] for p in parts if int(X.bucket_of([p["part_id"]])[0]) == b]
    if cfg.get("limit_parts"): pids = pids[:cfg["limit_parts"]]
    cand = load_bucket(b)
    I = {c: [] for c in ITEM_COLS}; F = {c: [] for c in FAC_COLS}; O = []; H = []; ST = {}
    for pid in pids:
        p = parts[pid]
        it, fa, oc, hi, st = process_part(pid, (p["dataset"], p["unit"], p["part"]), cand, cfg, None)
        for c in ITEM_COLS: I[c] += it[c]
        for c in FAC_COLS: F[c] += fa[c]
        O += oc; H += hi
        for k, v in st.items(): ST[k] = ST.get(k, 0) + v
    for d in ("items", "facets", "outcome", "hits", "stats"):
        (out / d).mkdir(parents=True, exist_ok=True)
    order = sorted(range(len(I["item_id"])), key=lambda j: I["item_id"][j])
    C.atomic_write(pa.table({c: pa.array([I[c][j] for j in order], type=ITEM_TYPES[c]) for c in ITEM_COLS}), "%s/items/b%03d.parquet" % (out, b), compression_level=6)
    C.atomic_write(pa.table({c: pa.array(F[c], type=FAC_TYPES[c]) for c in FAC_COLS}), "%s/facets/b%03d.parquet" % (out, b), compression_level=6)
    if O:
        oa = np.array(O, dtype=np.int64)
        o = np.lexsort((-np.vectorize(lambda x: PRIO.get(x, 0))(oa[:, 2]), oa[:, 1], oa[:, 0]))
        oa = oa[o]
        C.atomic_write(pa.table({"src": oa[:, 0].astype(np.int16), "ord": oa[:, 1].astype(np.int32), "state": oa[:, 2].astype(np.int8)}), "%s/outcome/b%03d.parquet" % (out, b), row_group_size=200_000)
    else:
        C.atomic_write(pa.table({"src": np.zeros(0, np.int16), "ord": np.zeros(0, np.int32), "state": np.zeros(0, np.int8)}), "%s/outcome/b%03d.parquet" % (out, b))
    C.atomic_write(pa.table({"item_id": [h[0] for h in H], "channel": [h[1] for h in H], "facet": [h[2] for h in H], "evidence": [h[3] for h in H]}), "%s/hits/b%03d.parquet" % (out, b))
    ST.update(bucket=b, parts=len(pids), seconds=round(time.time() - t0, 1), cand_rows={k: int(v[2].num_rows) for k, v in cand.items()})
    tmp = str(mark) + ".tmp%d" % os.getpid(); json.dump(ST, open(tmp, "w")); os.replace(tmp, mark)
    return b, ST


def safe(b):
    try:
        return run_bucket(b)
    except Exception:
        return b, {"error": traceback.format_exc()[-2000:]}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("procs", type=int); ap.add_argument("--buckets", default=""); ap.add_argument("--tok-mod", type=int, default=200); ap.add_argument("--tok-mod-sp", type=int, default=10)
    ap.add_argument("--facet-mod", type=int, default=200); ap.add_argument("--build-id", default="t9-10-prot-facets-20261111"); ap.add_argument("--sub", default="build"); ap.add_argument("--limit-parts", type=int, default=0); ap.add_argument("--seed", type=int, default=C.SEED); ap.add_argument("--hold-extra", default="")
    a = ap.parse_args()
    cfg = dict(seed=a.seed, sub=a.sub, limit_parts=a.limit_parts, hold_extra=a.hold_extra, build_id=a.build_id, tok_mod=a.tok_mod, tok_mod_sp=a.tok_mod_sp, facet_mod=a.facet_mod, facets_all=["uniprot-swiss-prot"])
    bs = [int(x) for x in a.buckets.split(",")] if a.buckets else list(range(X.NB))
    si, sc = C.shard()
    bs = [b for k, b in enumerate(bs) if k % sc == si]
    print("shard %d/%d buckets=%d" % (si, sc, len(bs)), flush=True)
    t0 = time.time(); err = 0
    with mp.get_context("fork").Pool(a.procs, initializer=init, initargs=(cfg,)) as pool:
        for b, st in pool.imap_unordered(safe, bs):
            if st and "error" in st: err += 1; print("ERROR", b, st["error"], flush=True)
            else: print("bucket", b, "skipped" if st is None else "items=%d ext_items=%d %.0fs" % (st["items"], st["ext_items"], st["seconds"]), flush=True)
    print("done", len(bs), "errors", err, round(time.time() - t0, 1), flush=True); sys.exit(1 if err else 0)
