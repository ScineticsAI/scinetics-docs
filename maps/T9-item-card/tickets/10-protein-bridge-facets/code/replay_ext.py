#!/usr/bin/env python3
"""T9-10 replay: rebuild sampled recipe-3 item bodies from L1 through the unified reader (ops/l1_v3/reader.py), independent of the bulk scanners and of the part reader.
Sample: N items (seeded sha256 order) from the facet sample of the build (Swiss-Prot: all items have facet rows; TrEMBL: the 1/facet_mod hash sample).
For each item: base body from the UniProt record (reader), external facets from the source records named in `src_refs` (reader, per-record parser), fragments and the
appended text rebuilt with render_ext; compare body hash, byte count and each fragment hash. Done twice per item (second pass clears the reader caches).
usage: replay_ext.py BUILD_SUB N SEED OUT_JSON"""
import glob, hashlib, json, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, HERE + "/../../04-build-protein-pack/code"); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data/ops"); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import numpy as np, pyarrow.parquet as pq
import common as C, extlib as X, render_ext as RX, protpack as PP, render_v2 as R2
import check_a as CA
from l1_v3 import reader


def base_rebuild(rid, dataset, seed, nosec):
    row = reader.read_record(rid, dataset=dataset, columns=None)
    feats = reader.children(rid, "features", columns=["key", "location", "qualifiers"]).to_pylist()
    xr = reader.children(rid, "xrefs", columns=["database", "id", "rest"]).to_pylist()
    ln = [(r["tag"], r["text"]) for r in reader.children(rid, "lines", columns=["tag", "text"]).to_pylist()]
    cc = PP.cc_blocks([t for tag, t in ln if tag == "CC"])
    refs = PP.refs_from_lines([(tag, t) for tag, t in ln if tag in ("RN", "RX", "RT")])
    r = {k: row.get(k) for k in ("accession", "entry_name", "description", "organism", "taxid", "sequence", "length", "src_status", "src_gene_names", "src_keywords")}
    F = PP.make_facets(r, [(f["key"], f["location"], f["qualifiers"]) for f in feats], cc, refs, [(x["database"], x["id"], x["rest"]) for x in xr], dataset, {})
    item_id = "B:uniprot:" + r["accession"]
    if nosec: F[0]["state"] = "withheld_protected"
    kept, total, keptn = PP.truncate(F, item_id, seed)
    body = R2.render({"anchor_value": r["accession"]}, kept) if nosec else PP.render({"anchor_value": r["accession"]}, kept)
    return item_id, body


def srcrow(su, sid, ordn):
    u = su[sid]; pre, w = X.rid_fmt(u["output"], u["layout"])
    rid = pre + (str(ordn).zfill(w) if w else str(ordn))
    rec = reader.read_record(rid, dataset=u["dataset"])
    if "payload" not in rec:   # agnostic: the default row of a v3 typed unit has no payload
        try: rec["payload"] = reader.payload(rid, dataset=u["dataset"])
        except NotImplementedError: pass   # flat sources (biolip3, pdb): no payload view, the rules read the flat row
    return u, rec


def cand_from_record(u, rec, ak, sid, ordn):
    """rows (dicts as the scanners write them) of one source record for anchor ak"""
    rule = u["rule"]; out = []
    if rule == "biolip":
        p = rec; toks = [x.strip() for x in (p["uniprot_id"] or "").split(",") if x.strip()]
        oks = {}
        for tk in toks:
            k, a, rr = CA.res1(tk)
            if k == "ok": oks[a] = rr
        if list(oks) == [ak]:
            out.append(dict(src=sid, ord=ordn, pdb=p["pdb_id"], chain=p["receptor_chain"], ccd=p["ligand_ccd_id"], res=p["resolution"], bs=p["binding_site_residues_pdb"], cs=p["catalytic_site_residues_pdb"],
                            ec=p["ec_number"], pmid=p["pubmed_id"], aff="; ".join(x for x in (("literature " + p["affinity_literature"]) if p["affinity_literature"] else "", ("BindingDB " + p["affinity_bindingdb"]) if p["affinity_bindingdb"] else "") if x),
                            serial=p["ligand_serial_number"] or 0, site=p["binding_site_code"]))
        return out
    p = rec["payload"]
    if rule == "gaf":
        k, a, rr = CA.res1(p["object_id"])
        if k == "ok" and a == ak: out.append(dict(src=sid, ord=ordn, go=int(p["go_id"][3:]), code=p["evidence_code"], aspect=p["aspect"], rel=p["qualifier"]))
    elif rule == "p2ipr":
        k, a, rr = CA.res1(p["protein_accession"])
        if k == "ok" and a == ak:
            out.append(dict(src=sid, ord=ordn, ipr=int(p["interpro_id"][3:]), name=p["interpro_name"], sig=p["signature_accession"],
                            s=int(p["start_position"]) if (p["start_position"] or "").isdigit() else -1, e=int(p["end_position"]) if (p["end_position"] or "").isdigit() else -1))
    elif rule == "pfam_regions":
        k, a, rr = CA.res1(p["pfamseq_acc"])
        if k == "ok" and a == ak: out.append(dict(src=sid, ord=ordn, pf=int(p["pfamA_acc"][2:]), s=int(p["seq_start"]), e=int(p["seq_end"])))
    elif rule in ("intact", "biogrid"):
        f = p["fields"]; sides = []
        for sd in ("A", "B"):
            if rule == "intact":
                v = f["#ID(s) interactor A" if sd == "A" else "ID(s) interactor B"] or ""
                toks = [x[len("uniprotkb:"):] for x in v.split("|") if x.startswith("uniprotkb:")][:1]
            else:
                v = f["Alt IDs Interactor A" if sd == "A" else "Alt IDs Interactor B"] or ""
                toks = [x.split(":", 1)[1] for x in v.split("|") if x.startswith("uniprot/swiss-prot:") or x.startswith("uniprot/trembl:")]
            oks = {}
            for tk in toks:
                k, a, rr = CA.res1(tk)
                if k == "ok": oks[a] = rr
            sides.append(next(iter(oks)) if len(oks) == 1 else None)
        for si in (0, 1):
            if sides[si] == ak:
                o = 1 - si; oa = sides[o]
                if rule == "intact":
                    ids = f["ID(s) interactor B" if o == 1 else "#ID(s) interactor A"] or ""; al = f["Alias(es) interactor B" if o == 1 else "Alias(es) interactor A"]
                    tk = ids.split("|")[0]
                    lab = ("UniProt " + C.dec(oa)) if oa is not None else (("UniProt " + tk[len("uniprotkb:"):]) if tk.startswith("uniprotkb:") else tk)
                    sym = __import__("extract").symbol(al); db = 0
                    meth, ty, pub, conf = f["Interaction detection method(s)"], f["Interaction type(s)"], f["Publication Identifier(s)"], f["Confidence value(s)"]
                else:
                    ids = f["ID Interactor B" if o == 1 else "#ID Interactor A"] or ""; alt = f["Alt IDs Interactor B" if o == 1 else "Alt IDs Interactor A"]
                    lab = ("UniProt " + C.dec(oa)) if oa is not None else (("NCBI Gene " + ids.split(":", 1)[1]) if ids.startswith("entrez gene/locuslink:") else ids)
                    sym = ""
                    for x in (alt or "").split("|"):
                        if x.startswith("entrez gene/locuslink:") and not x.split(":", 1)[1].isdigit(): sym = x.split(":", 1)[1]; break
                    db = 1; meth, ty, pub, conf = f["Interaction Detection Method"], f["Interaction Types"], f["Publication Identifiers"], f["Confidence Values"]
                E = __import__("extract")
                out.append(dict(src=sid, ord=ordn, db=db, pk=lab, pakey=oa if oa is not None else -1, sym=sym, method=E.mi_names(meth), itype=E.mi_names(ty), pmid=E.pmids(pub), score=conf or ""))
    elif rule == "react_sbml":
        nd = p["xml_nodes"] or []; stable = re.search(r"/(R-[A-Z]{3}-\d+)\.sbml$", rec["source_uri"] or ""); stable = stable.group(1) if stable else ""
        seen = set()
        for n_ in nd:
            for a_ in n_["attributes"] or []:
                v = a_["value"] or ""
                if a_["key"].endswith("}resource") and v.startswith("https://identifiers.org/uniprot:"):
                    acc = v.rsplit(":", 1)[1]
                    if acc in seen: continue
                    seen.add(acc); k, a, rr = CA.res1(acc)
                    if k == "ok" and a == ak: out.append(dict(src=sid, ord=ordn, stable=stable, pname=p["name"] or ""))
    return out


def main(sub, n, seed, outp, buckets=None):
    CA.init()
    su = pq.read_table(C.OUT + "/src_units.parquet").to_pylist()
    goterm, _ = X.obo_terms(); pfn, _ = X.pfam_names()
    from ops.pool_mvp_v1 import screen_v1 as S
    pdb = {x.upper() for x in S.Screener(S.B + "/screen-v1").pdb}
    fs = sorted(glob.glob("%s/%s/facets/b*.parquet" % (C.OUT, sub)))
    if buckets: fs = [f for f in fs if int(os.path.basename(f)[1:4]) in buckets]
    rng = random.Random(seed); items = []
    for f in rng.sample(fs, min(len(fs), max(1, n // 10))):
        t = pq.read_table(f)
        ids = sorted({x for x in t["item_id"].to_pylist()}, key=lambda x: hashlib.sha256(("replay|%d|%s" % (seed, x)).encode()).hexdigest())
        it = pq.read_table(f.replace("/facets/", "/items/")).to_pylist(); itd = {r["item_id"]: r for r in it}
        fac = {}
        for r in t.to_pylist(): fac.setdefault(r["item_id"], []).append(r)
        for i in ids[:max(1, n // max(1, min(len(fs), max(1, n // 10))))]:
            if i in itd: items.append((itd[i], fac[i]))
    items = items[:n]
    res = dict(sampled=len(items), ok=0, bad=[], frag_checked=0, frag_bad=0, by_dataset={})
    for row, frows in items:
        rid = "%s:%012d" % (row["l1_key"], row["l1_ordinal"]); ak = C.enc(row["anchor_value"])
        good = True
        for rep in range(2):
            if rep == 1: reader.clear_caches()
            item_id, base = base_rebuild(rid, row["l1_dataset"], row["build_seed"], row["seq_withheld"])
            kept = []
            for fr in sorted([x for x in frows if x["state"] == "rendered"], key=lambda x: x["facet_idx"]):
                rows = []
                for ref in fr["src_refs"]:
                    sid, o = map(int, ref.split(":")); u, rec = srcrow(su, sid, o)
                    rows += cand_from_record(u, rec, ak, sid, o)
                k = fr["facet_kind"]
                if k == "go_goa": fl = RX.facets_go(rows, goterm, set())
                elif k == "domain_match": fl = RX.facets_ipr(rows)
                elif k == "pfam_region": fl = RX.facets_pfam(rows, pfn)
                elif k == "interaction": fl = RX.facets_ixn(rows, ak)
                elif k == "pathway": fl = RX.facets_pw(rows)
                elif k == "ligand": fl = RX.facets_lig(rows, pdb)
                f2 = [f for f in fl if f["key"] == fr["facet_key"]]
                res["frag_checked"] += 1
                if len(f2) != 1 or hashlib.sha256(f2[0]["frag"].encode()).hexdigest() != fr["fragment_sha256"]:
                    res["frag_bad"] += 1; good = False; continue
                kept.append(f2[0])
            kept.sort(key=lambda f: (RX.EXT_ORDER.index(f["kind"]), f["rk"], f["key"]))
            body = base + RX.render_ext(kept); b = body.encode()
            if not (hashlib.sha256(b).hexdigest() == row["content_sha256"] and len(b) == row["n_bytes"] and item_id == row["item_id"]): good = False
        d = res["by_dataset"].setdefault(row["l1_dataset"], [0, 0]); d[0] += 1; d[1] += int(good)
        if good: res["ok"] += 1
        else: res["bad"].append(row["item_id"])
    res["bad"] = res["bad"][:20]
    json.dump(res, open(outp, "w"), indent=1); print(json.dumps(res))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], [int(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else None)
