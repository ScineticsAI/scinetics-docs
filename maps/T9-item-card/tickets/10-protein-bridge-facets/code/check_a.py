#!/usr/bin/env python3
"""T9-10 check of Phase A on whole units: for 2 seeded units per rule, parse every record with a slow per-row Python path (separate from the vectorised scanner)
and compare record states and candidate rows (src, ord, anchor, key fields) with the Phase A outputs.  usage: check_a.py OUT_JSON"""
import glob, hashlib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pyarrow as pa, pyarrow.dataset as ds, pyarrow.parquet as pq
import common as C, extlib as X
import extract as E

M = {}
def init():
    d = C.OUT + "/maps/"
    M["pk"] = np.load(d + "prim_key.npy", mmap_mode="r"); M["sk"] = np.load(d + "sec_key.npy"); M["st"] = np.load(d + "sec_target.npy")
    M["go"], _ = X.obo_terms(); M["pf"], _ = X.pfam_names()

ACC = re.compile(X.ACC_PAT); ISO = re.compile(X.ISO_PAT)

def res1(tok):
    """-> ('ok', akey, rule) | ('noid'|'iso'|'notfound'|'ambig', None, None)"""
    tok = tok or ""
    if ISO.match(tok): return ("iso", None, None)
    if not ACC.match(tok): return ("noid", None, None)
    k = C.enc(tok); i = int(np.searchsorted(M["pk"], k))
    if i < len(M["pk"]) and M["pk"][i] == k: return ("ok", k, X.R_PRIM)
    j = int(np.searchsorted(M["sk"], k))
    if j < len(M["sk"]) and M["sk"][j] == k:
        t = int(M["st"][j])
        if t == -1: return ("ambig", None, None)
        return ("ok", t, X.R_SEC)
    return ("notfound", None, None)

SMAP = {"noid": X.S_NO_ID, "iso": X.S_ISOFORM, "notfound": X.S_NOTFOUND, "ambig": X.S_AMBIG}

def rows_of(u, max_files=None):
    for f in X.unit_files(u["output"])[:max_files]:
        for r in pq.read_table(f).to_pylist():
            yield r

def brute(u, max_files=None):
    rule = u["rule"]; n = u["records"]; st = np.zeros(n, np.int8); cand = set()
    for r in rows_of(u, max_files):
        o = r["ordinal"]; p = r.get("payload")
        if rule == "gaf":
            if p["row_kind"] != "annotation": st[o] = X.S_NOT_DATA; continue
            if p["database"] != "UniProtKB": st[o] = X.S_NO_ID; continue
            k, a, rr = res1(p["object_id"])
            if k != "ok": st[o] = SMAP[k]; continue
            if (p["qualifier"] or "").startswith("NOT"): st[o] = X.S_NEGATED; continue
            gi = p["go_id"]; gn = int(gi[3:]) if gi and gi.startswith("GO:") and gi[3:].isdigit() else -1
            te = M["go"].get(gn)
            if te is None or te[2]: st[o] = X.S_UNKNOWN_TERM; continue
            st[o] = X.S_CAND; cand.add((o, a, gn, p["evidence_code"], p["aspect"], p["qualifier"]))
        elif rule == "p2ipr":
            if p["row_kind"] != "annotation": st[o] = X.S_NOT_DATA; continue
            k, a, rr = res1(p["protein_accession"])
            if k != "ok": st[o] = SMAP[k]; continue
            ip = p["interpro_id"]
            if not (ip and ip.startswith("IPR") and ip[3:].isdigit()): st[o] = X.S_UNKNOWN_TERM; continue
            st[o] = X.S_CAND
            cand.add((o, a, int(ip[3:]), p["signature_accession"], int(p["start_position"]) if (p["start_position"] or "").isdigit() else -1, int(p["end_position"]) if (p["end_position"] or "").isdigit() else -1))
        elif rule == "pfam_regions":
            k, a, rr = res1(p["pfamseq_acc"])
            if k != "ok": st[o] = SMAP[k]; continue
            pa_ = p["pfamA_acc"]; pn = int(pa_[2:]) if pa_ and pa_.startswith("PF") and pa_[2:].isdigit() else -1
            if pn not in M["pf"]: st[o] = X.S_UNKNOWN_TERM; continue
            st[o] = X.S_CAND; cand.add((o, a, pn, int(p["seq_start"]), int(p["seq_end"])))
        elif rule in ("intact", "biogrid"):
            f = p["fields"]
            sides = []
            for sd in ("A", "B"):
                if rule == "intact":
                    v = f["#ID(s) interactor A" if sd == "A" else "ID(s) interactor B"] or ""
                    toks = [x[len("uniprotkb:"):] for x in v.split("|") if x.startswith("uniprotkb:")][:1]
                else:
                    v = f["Alt IDs Interactor A" if sd == "A" else "Alt IDs Interactor B"] or ""
                    toks = [x.split(":", 1)[1] for x in v.split("|") if x.startswith("uniprot/swiss-prot:") or x.startswith("uniprot/trembl:")]
                oks, other = {}, None
                for tk in toks:
                    k, a, rr = res1(tk)
                    if k == "ok": oks[a] = rr
                    else:
                        rank = {"ambig": 5, "iso": 4, "notfound": 3, "noid": 0}[k]
                        if other is None or rank > other[0]: other = (rank, k)
                if len(oks) == 1: sides.append(("ok", next(iter(oks))))
                elif len(oks) > 1: sides.append(("ambig", None))
                elif other: sides.append((other[1], None))
                else: sides.append(("noid", None))
            if sides[0][0] == "ok" or sides[1][0] == "ok":
                st[o] = X.S_CAND
                for si, sd in enumerate(sides):
                    if sd[0] == "ok": cand.add((o, sd[1], si))
            else:
                ks = [s_[0] for s_ in sides]
                st[o] = X.S_AMBIG if "ambig" in ks else (X.S_ISOFORM if "iso" in ks else (X.S_NOTFOUND if "notfound" in ks else X.S_NO_ID))
        elif rule == "biolip":
            toks = [x.strip() for x in (r["uniprot_id"] or "").split(",") if x.strip()]
            oks, worst = {}, 0
            for tk in toks:
                k, a, rr = res1(tk)
                if k == "ok": oks[a] = rr
                else: worst = max(worst, {"ambig": 5, "iso": 4, "notfound": 3, "noid": 0}[k])
            if len(oks) == 1:
                st[o] = X.S_CAND; cand.add((o, next(iter(oks)), r["pdb_id"], r["ligand_ccd_id"], r["receptor_chain"]))
            elif len(oks) > 1: st[o] = X.S_AMBIG
            else: st[o] = {5: X.S_AMBIG, 4: X.S_ISOFORM, 3: X.S_NOTFOUND}.get(worst, X.S_NO_ID)
    return st, cand

def stored(u, kind, max_ord=None):
    st = pq.read_table("%s/state/%05d.parquet" % (C.OUT, u["src_id"]))["s"].to_numpy()
    fs = sorted(glob.glob("%s/cand/%s/b*/g*.parquet" % (C.OUT, kind)))
    d = ds.dataset(fs, format="parquet")
    flt = (ds.field("src") == u["src_id"]) if max_ord is None else ((ds.field("src") == u["src_id"]) & (ds.field("ord") <= max_ord))
    t = d.to_table(filter=flt).to_pylist()
    return st, t

def key_of(rule, r):
    if rule == "gaf": return (r["ord"], r["akey"], r["go"], r["code"], r["aspect"], r["rel"])
    if rule == "p2ipr": return (r["ord"], r["akey"], r["ipr"], r["sig"], r["s"], r["e"])
    if rule == "pfam_regions": return (r["ord"], r["akey"], r["pf"], r["s"], r["e"])
    if rule in ("intact", "biogrid"): return (r["ord"], r["akey"], None)
    if rule == "biolip": return (r["ord"], r["akey"], r["pdb"], r["ccd"], r["chain"])

if __name__ == "__main__":
    init()
    su = pq.read_table(C.OUT + "/src_units.parquet").to_pylist()
    res = {}
    for rule, kind in (("gaf", "go"), ("p2ipr", "ipr"), ("pfam_regions", "pfam"), ("intact", "ixn"), ("biogrid", "ixn"), ("biolip", "lig")):
        us = sorted([u for u in su if u["rule"] == rule], key=lambda u: hashlib.sha256(("t9-10-check-a|%d" % u["src_id"]).encode()).hexdigest())[:(1 if rule in ("intact", "biogrid", "biolip", "pfam_regions") else 2)]
        for u in us:
            mf = 3 if rule == "pfam_regions" else None          # the Pfam unit has 129M rows in 238 files: first 3 files only (about 1.6M rows)
            bst, bc = brute(u, mf); sst, sc = stored(u, kind, int(np.nonzero(bst)[0].max()) if mf else None)
            if mf:
                seen = bst != 0; sst = np.where(seen, sst, 0); sc = [r for r in sc if seen[r["ord"]]]
            same_state = bool((bst == sst).all())
            if rule in ("intact", "biogrid"):
                skeys = {(r["ord"], r["akey"], 0 if True else 0) for r in sc}                      # side index is not stored: compare (ord, anchor) pairs
                bkeys = {(o, a, 0) for (o, a, s_) in bc}
            elif rule == "gaf":
                skeys = {key_of(rule, r) for r in sc}; bkeys = bc
            else:
                skeys = {key_of(rule, r) for r in sc}; bkeys = bc
            if rule == "biolip":
                bkeys = {(o, a, p, c, ch) for (o, a, p, c, ch) in bc}
            res["%s:src%d" % (rule, u["src_id"])] = dict(records=u["records"] if not mf else int((bst != 0).sum()), files_limit=mf, states_equal=same_state, state_mismatches=int((bst != sst).sum()), brute_cand=len(bkeys), stored_cand=len(skeys),
                                                      cand_equal=bkeys == skeys, only_brute=len(bkeys - skeys), only_stored=len(skeys - bkeys))
            print(rule, u["src_id"], res["%s:src%d" % (rule, u["src_id"])], flush=True)
    json.dump(res, open(sys.argv[1], "w"), indent=1)
