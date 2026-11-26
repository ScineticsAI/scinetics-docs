#!/usr/bin/env python3
"""T9-10 Phase A: scan L1 units of the seven source groups, resolve identifiers explicitly (primary accession, else unique declared secondary),
write candidate facet rows by UniProt-part bucket and a per-record state array. Re-run safe: a task group whose done-marker exists is skipped.
usage: extract.py PROCS            (executor shard env selects the unit groups of this shard)
Output: OUT/cand/<kind>/b###/g#####.parquet, OUT/state/<src_id>.npy (int8 per record), OUT/cand-ambig/<kind>/g#####.parquet, OUT/astats/g#####.json"""
import glob, json, multiprocessing as mp, os, re, sys, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
import common as C, extlib as X
pa.set_cpu_count(1); pa.set_io_thread_count(2)
G = {}
GROUP_ROWS = 6_000_000            # units are grouped to about this many records per task group
GO_EXP = {"EXP", "IDA", "IPI", "IMP", "IGI", "IEP", "HTP", "HDA", "HMP", "HGI", "HEP"}


def groups():
    su = pq.read_table(C.OUT + "/src_units.parquet").to_pylist()
    gs, cur, n = [], [], 0
    for r in su:
        if r["rule"].startswith("out:") or r["rule"].startswith("lookup"):
            continue
        if cur and (n + r["records"] > GROUP_ROWS or r["rule"] != cur[0]["rule"] or r["layout"] != cur[0]["layout"]):
            gs.append(cur); cur, n = [], 0
        cur.append(r); n += r["records"]
    if cur:
        gs.append(cur)
    return gs


def init():
    G["maps"] = X.Maps()
    G["go"], _ = X.obo_terms()
    G["pf"], _ = X.pfam_names()


def tab_to_buckets(kind, tbl, gid):
    """sort a candidate table by bucket and write one file per bucket"""
    if tbl is None or tbl.num_rows == 0:
        return 0
    b = X.bucket_of(tbl["part"].to_numpy())
    o = np.argsort(b, kind="stable"); tbl = tbl.take(pa.array(o)); b = b[o]
    cuts = np.nonzero(np.diff(b))[0] + 1
    lo = np.concatenate([[0], cuts]); hi = np.concatenate([cuts, [len(b)]])
    for l, h in zip(lo, hi):
        C.atomic_write(tbl.slice(int(l), int(h - l)), "%s/cand/%s/b%03d/g%05d.parquet" % (C.OUT, kind, int(b[l]), gid))
    return tbl.num_rows


def cat(tabs):
    tabs = [t for t in tabs if t is not None and t.num_rows]
    return pa.concat_tables(tabs) if tabs else None


def mk(cols):
    return pa.table(cols)


# ---------------------------------------------------------------- per-rule unit scanners; each returns (dict kind->table list, state array, stats)
def scan_gaf(u, st, out, ST):
    M = G["maps"]; go = G["go"]
    for f in X.unit_files(u["output"]):
        pf = pq.ParquetFile(f)
        for g in range(pf.metadata.num_row_groups):
            t = pf.read_row_group(g, columns=["ordinal", "payload.row_kind", "payload.database", "payload.object_id", "payload.qualifier", "payload.go_id", "payload.evidence_code", "payload.aspect"], use_threads=False)
            p = t.column("payload").combine_chunks(); ords = t["ordinal"].to_numpy()
            n = len(ords)
            rk = p.field("row_kind").to_pylist(); db = p.field("database").to_pylist(); oid = p.field("object_id").to_pylist()
            ql = p.field("qualifier").to_pylist(); gid = p.field("go_id").to_pylist(); ec = p.field("evidence_code").to_pylist(); asp = p.field("aspect").to_pylist()
            rule, akey, part = M.resolve([oid[i] if (rk[i] == "annotation" and db[i] == "UniProtKB") else None for i in range(n)])
            s = np.full(n, X.S_CAND, np.int8)
            keep = []
            for i in range(n):
                if rk[i] != "annotation": s[i] = X.S_NOT_DATA; continue
                if db[i] != "UniProtKB": s[i] = X.S_NO_ID; continue
                r = rule[i]
                if r == X.R_NOID: s[i] = X.S_NO_ID; continue
                if r == X.R_ISO: s[i] = X.S_ISOFORM; continue
                if r == X.R_NOTFOUND: s[i] = X.S_NOTFOUND; continue
                if r == X.R_AMBIG: s[i] = X.S_AMBIG; continue
                if (ql[i] or "").startswith("NOT"): s[i] = X.S_NEGATED; continue
                gi = gid[i]
                try:
                    gn = int(gi[3:]) if gi and gi.startswith("GO:") else -1
                except ValueError:
                    gn = -1
                te = go.get(gn)
                if te is None or te[2]: s[i] = X.S_UNKNOWN_TERM; continue
                keep.append(i)
            st[ords] = s
            if keep:
                k = np.array(keep)
                out["go"].append(mk(dict(akey=akey[k], part=part[k], src=np.full(len(k), u["src_id"], np.int16), ord=ords[k].astype(np.int32),
                                         mrule=rule[k], go=np.array([int(gid[i][3:]) for i in keep], np.int32), code=pa.array([ec[i] for i in keep], pa.string()),
                                         aspect=pa.array([asp[i] for i in keep], pa.string()), rel=pa.array([ql[i] for i in keep], pa.string()))))
            ST["tok_primary"] += int((rule[st[ords] == X.S_CAND] == X.R_PRIM).sum()); ST["tok_secondary"] += int((rule[st[ords] == X.S_CAND] == X.R_SEC).sum())


def scan_p2ipr(u, st, out, ST):
    M = G["maps"]
    for f in X.unit_files(u["output"]):
        pf = pq.ParquetFile(f)
        for g in range(pf.metadata.num_row_groups):
            t = pf.read_row_group(g, columns=["ordinal", "payload.row_kind", "payload.protein_accession", "payload.interpro_id", "payload.interpro_name", "payload.signature_accession", "payload.start_position", "payload.end_position"], use_threads=False)
            p = t.column("payload").combine_chunks(); ords = t["ordinal"].to_numpy(); n = len(ords)
            rk = p.field("row_kind").to_pylist()
            isd = np.array([x == "annotation" for x in rk])
            acc = p.field("protein_accession").to_pylist()
            rule, akey, part = M.resolve([acc[i] if isd[i] else None for i in range(n)])
            s = np.full(n, X.S_NO_ID, np.int8)
            s[~isd] = X.S_NOT_DATA
            s[rule == X.R_ISO] = X.S_ISOFORM; s[rule == X.R_NOTFOUND] = X.S_NOTFOUND; s[rule == X.R_AMBIG] = X.S_AMBIG
            ok = (rule == X.R_PRIM) | (rule == X.R_SEC)
            ipr = p.field("interpro_id").to_pylist()
            good = np.array([bool(ok[i]) and bool(ipr[i]) and ipr[i].startswith("IPR") and ipr[i][3:].isdigit() for i in range(n)])
            s[ok & ~good] = X.S_UNKNOWN_TERM
            s[good] = X.S_CAND
            st[ords] = s
            if good.any():
                k = np.nonzero(good)[0]
                def col(name): return p.field(name).take(pa.array(k))
                sp = col("start_position").to_pylist(); ep = col("end_position").to_pylist()
                out["ipr"].append(mk(dict(akey=akey[k], part=part[k], src=np.full(len(k), u["src_id"], np.int16), ord=ords[k].astype(np.int32), mrule=rule[k],
                                          ipr=np.array([int(ipr[i][3:]) for i in k], np.int32), name=col("interpro_name").cast(pa.string()), sig=col("signature_accession").cast(pa.string()),
                                          s=np.array([int(x) if x and x.isdigit() else -1 for x in sp], np.int32), e=np.array([int(x) if x and x.isdigit() else -1 for x in ep], np.int32))))
            ST["tok_primary"] += int((rule[good] == X.R_PRIM).sum()); ST["tok_secondary"] += int((rule[good] == X.R_SEC).sum())


def scan_pfam(u, st, out, ST):
    M = G["maps"]; pfn = G["pf"]
    for f in X.unit_files(u["output"]):
        pf = pq.ParquetFile(f)
        for g in range(pf.metadata.num_row_groups):
            t = pf.read_row_group(g, columns=["ordinal", "payload.pfamseq_acc", "payload.pfamA_acc", "payload.seq_start", "payload.seq_end"], use_threads=False)
            p = t.column("payload").combine_chunks(); ords = t["ordinal"].to_numpy(); n = len(ords)
            acc = p.field("pfamseq_acc").to_pylist(); pa_ = p.field("pfamA_acc").to_pylist(); s0 = p.field("seq_start").to_pylist(); e0 = p.field("seq_end").to_pylist()
            rule, akey, part = M.resolve(acc)
            s = np.full(n, X.S_NO_ID, np.int8)
            s[rule == X.R_ISO] = X.S_ISOFORM; s[rule == X.R_NOTFOUND] = X.S_NOTFOUND; s[rule == X.R_AMBIG] = X.S_AMBIG
            ok = (rule == X.R_PRIM) | (rule == X.R_SEC)
            pn = np.array([int(x[2:]) if (x and x.startswith("PF") and x[2:].isdigit()) else -1 for x in pa_], np.int64)
            known = np.array([int(x) in pfn for x in pn])
            good = ok & known
            s[ok & ~known] = X.S_UNKNOWN_TERM; s[good] = X.S_CAND
            st[ords] = s
            if good.any():
                k = np.nonzero(good)[0]
                out["pfam"].append(mk(dict(akey=akey[k], part=part[k], src=np.full(len(k), u["src_id"], np.int16), ord=ords[k].astype(np.int32), mrule=rule[k],
                                           pf=pn[k].astype(np.int32), s=np.array([int(s0[i]) for i in k], np.int32), e=np.array([int(e0[i]) for i in k], np.int32))))
            ST["tok_primary"] += int((rule[good] == X.R_PRIM).sum()); ST["tok_secondary"] += int((rule[good] == X.R_SEC).sum())


MI = re.compile(r'\((.*)\)\s*$')


def mi_names(s, maxn=40):
    """'psi-mi:"MI:0084"(phage display)|psi-mi:"MI:0007"(anti tag coimmunoprecipitation)' -> 'phage display|anti tag coimmunoprecipitation'"""
    out = []
    for x in (s or "").split("|"):
        m = MI.search(x)
        out.append((m.group(1) if m else x.split(":", 1)[-1]).strip())
    return "|".join(out)


def pmids(s):
    return "|".join(x[7:] for x in (s or "").split("|") if x.startswith("pubmed:"))


def symbol(alias):
    g = d = None
    for x in (alias or "").split("|"):
        if x.endswith("(gene name)") and g is None: g = x.split(":", 1)[-1][:-len("(gene name)")]
        if x.endswith("(display_short)") and d is None: d = x.split(":", 1)[-1][:-len("(display_short)")]
    return g or d or ""


def _ixn_rows(u, st, out, ST, srcdb, cols, main_tokens, partner_label):
    """generic two-sided interaction scanner; cols maps logical names to payload.fields.<col>"""
    M = G["maps"]
    for f in X.unit_files(u["output"]):
        pf = pq.ParquetFile(f)
        for g in range(pf.metadata.num_row_groups):
            t = pf.read_row_group(g, columns=["ordinal"] + ["payload.fields." + c for c in cols.values()], use_threads=False)
            ords = t["ordinal"].to_numpy(); n = len(ords)
            fl = t.column("payload").combine_chunks().field("fields")
            C_ = {k: fl.field(v).to_pylist() for k, v in cols.items()}
            res = []
            for side in ("A", "B"):
                toks = main_tokens(C_, side, n)           # list of list[str] (candidate accession tokens of the side)
                flat, own = [], []
                for i, ts in enumerate(toks):
                    for tk in ts: flat.append(tk); own.append(i)
                rule, akey, part = M.resolve(flat) if flat else (np.zeros(0, np.int8), np.zeros(0, np.int64), np.zeros(0, np.int32))
                own = np.array(own, np.int64)
                # per row: distinct resolved anchors on the side
                side_rule = np.full(n, X.R_NOID, np.int8); side_ak = np.full(n, -1, np.int64); side_pt = np.full(n, -1, np.int32); side_mr = np.zeros(n, np.int8)
                best = {}
                for j in range(len(flat)):
                    i = own[j]; r = rule[j]
                    if r in (X.R_PRIM, X.R_SEC):
                        s_ = best.setdefault(i, {}); s_[int(akey[j])] = (int(part[j]), int(r))
                    else:
                        if r in (X.R_ISO, X.R_AMBIG, X.R_NOTFOUND) and side_rule[i] in (X.R_NOID,) or (r == X.R_ISO and side_rule[i] in (X.R_NOTFOUND,)) or (r == X.R_AMBIG):
                            side_rule[i] = r
                for i, d in best.items():
                    if len(d) == 1:
                        k_, (p_, r_) = next(iter(d.items())); side_rule[i] = X.R_PRIM if r_ == X.R_PRIM else X.R_SEC; side_ak[i] = k_; side_pt[i] = p_
                    else:
                        side_rule[i] = X.R_AMBIG
                res.append((side_rule, side_ak, side_pt))
            (ra, aa, pa_), (rb, ab, pb) = res
            s = np.full(n, X.S_NO_ID, np.int8)
            okA = (ra == X.R_PRIM) | (ra == X.R_SEC); okB = (rb == X.R_PRIM) | (rb == X.R_SEC)
            allr = np.stack([ra, rb])
            s[(allr == X.R_NOTFOUND).any(0)] = X.S_NOTFOUND
            s[(allr == X.R_ISO).any(0)] = X.S_ISOFORM
            s[(allr == X.R_AMBIG).any(0)] = X.S_AMBIG
            s[okA | okB] = X.S_CAND
            st[ords] = s
            ST["rows_two_sided"] += int((okA & okB).sum())
            for side, (ok, ak, pt, mr, oak, ort) in enumerate(((okA, aa, pa_, ra, ab, rb), (okB, ab, pb, rb, aa, ra))):
                if not ok.any(): continue
                k = np.nonzero(ok)[0]
                other = "B" if side == 0 else "A"
                lab, sym = partner_label(C_, other, k, oak[k], ort[k])
                out["ixn"].append(mk(dict(akey=ak[k], part=pt[k], src=np.full(len(k), u["src_id"], np.int16), ord=ords[k].astype(np.int32), mrule=mr[k],
                                          db=np.full(len(k), srcdb, np.int8), pk=pa.array(lab, pa.string()), pakey=oak[k], sym=pa.array(sym, pa.string()),
                                          method=pa.array([mi_names(C_["method"][i]) for i in k], pa.string()), itype=pa.array([mi_names(C_["itype"][i]) for i in k], pa.string()),
                                          pmid=pa.array([pmids(C_["pub"][i]) for i in k], pa.string()), score=pa.array([C_["conf"][i] or "" for i in k], pa.string()))))
            ST["tok_primary"] += int((okA & (ra == X.R_PRIM)).sum() + (okB & (rb == X.R_PRIM)).sum()); ST["tok_secondary"] += int((okA & (ra == X.R_SEC)).sum() + (okB & (rb == X.R_SEC)).sum())


def scan_intact(u, st, out, ST):
    cols = dict(ida="#ID(s) interactor A", idb="ID(s) interactor B", ala="Alias(es) interactor A", alb="Alias(es) interactor B", method="Interaction detection method(s)",
                itype="Interaction type(s)", pub="Publication Identifier(s)", conf="Confidence value(s)", neg="Negative")

    def toks(C_, side, n):
        v = C_["ida" if side == "A" else "idb"]
        return [[x[len("uniprotkb:"):] for x in (v[i] or "").split("|") if x.startswith("uniprotkb:")][:1] for i in range(n)]

    def label(C_, other, k, oak, ort):
        ids = C_["ida" if other == "A" else "idb"]; al = C_["ala" if other == "A" else "alb"]
        lab, sym = [], []
        for j, i in enumerate(k):
            tk = (ids[i] or "").split("|")[0]
            if ort[j] in (X.R_PRIM, X.R_SEC):
                lab.append("UniProt " + C.dec(oak[j]))
            elif tk.startswith("uniprotkb:"):
                lab.append("UniProt " + tk[len("uniprotkb:"):])
            else:
                lab.append(tk)
            sym.append(symbol(al[i]))
        return lab, sym
    _ixn_rows(u, st, out, ST, 0, cols, toks, label)


def scan_biogrid(u, st, out, ST):
    cols = dict(ida="#ID Interactor A", idb="ID Interactor B", alta="Alt IDs Interactor A", altb="Alt IDs Interactor B", method="Interaction Detection Method",
                itype="Interaction Types", pub="Publication Identifiers", conf="Confidence Values")

    def toks(C_, side, n):
        v = C_["alta" if side == "A" else "altb"]
        return [[x.split(":", 1)[1] for x in (v[i] or "").split("|") if x.startswith("uniprot/swiss-prot:") or x.startswith("uniprot/trembl:")] for i in range(n)]

    def label(C_, other, k, oak, ort):
        ids = C_["ida" if other == "A" else "idb"]; alt = C_["alta" if other == "A" else "altb"]
        lab, sym = [], []
        for j, i in enumerate(k):
            if ort[j] in (X.R_PRIM, X.R_SEC):
                lab.append("UniProt " + C.dec(oak[j]))
            else:
                tk = ids[i] or ""
                lab.append("NCBI Gene " + tk.split(":", 1)[1] if tk.startswith("entrez gene/locuslink:") else tk)
            s = ""
            for x in (alt[i] or "").split("|"):
                if x.startswith("entrez gene/locuslink:") and not x.split(":", 1)[1].isdigit(): s = x.split(":", 1)[1]; break
            sym.append(s)
        return lab, sym
    _ixn_rows(u, st, out, ST, 1, cols, toks, label)


SBML = "{http://www.sbml.org/sbml/level3/version1/core}"


def scan_sbml(u, st, out, ST):
    M = G["maps"]
    for f in X.unit_files(u["output"]):
        pf = pq.ParquetFile(f)
        for g in range(pf.metadata.num_row_groups):
            t = pf.read_row_group(g, columns=["ordinal", "source_uri", "payload.name", "payload.xml_nodes"], use_threads=False)
            ords = t["ordinal"].to_pylist(); uris = t["source_uri"].to_pylist(); nm = t.column("payload").combine_chunks().field("name").to_pylist()
            nodes = t.column("payload").combine_chunks().field("xml_nodes").to_pylist()
            for r in range(len(ords)):
                toks, spn, seen = [], [], set()
                nd = nodes[r] or []
                for n_ in nd:
                    for a in n_["attributes"] or []:
                        v = a["value"] or ""
                        if a["key"].endswith("}resource") and v.startswith("https://identifiers.org/uniprot:"):
                            acc = v.rsplit(":", 1)[1]
                            if acc in seen: continue
                            seen.add(acc)
                            par = n_["parent"]; sp = ""
                            while par is not None and par >= 0:
                                pn = nd[par]
                                if pn["tag"] == SBML + "species":
                                    sp = next((x["value"] for x in pn["attributes"] if x["key"] == "name"), ""); break
                                par = pn["parent"]
                            toks.append(acc); spn.append(sp)
                stable = re.search(r"/(R-[A-Z]{3}-\d+)\.sbml$", uris[r] or "")
                stable = stable.group(1) if stable else ""
                if not toks: st[ords[r]] = X.S_NO_ID; continue
                rule, akey, part = M.resolve(toks)
                ok = (rule == X.R_PRIM) | (rule == X.R_SEC)
                if ok.any():
                    st[ords[r]] = X.S_CAND
                    k = np.nonzero(ok)[0]
                    out["pw"].append(mk(dict(akey=akey[k], part=part[k], src=np.full(len(k), u["src_id"], np.int16), ord=np.full(len(k), ords[r], np.int32), mrule=rule[k],
                                             stable=pa.array([stable] * len(k), pa.string()), pname=pa.array([nm[r] or ""] * len(k), pa.string()), species=pa.array([spn[i] for i in k], pa.string()))))
                    ST["tok_primary"] += int((rule[k] == X.R_PRIM).sum()); ST["tok_secondary"] += int((rule[k] == X.R_SEC).sum())
                else:
                    st[ords[r]] = X.S_AMBIG if (rule == X.R_AMBIG).any() else (X.S_ISOFORM if (rule == X.R_ISO).any() else X.S_NOTFOUND)


def scan_biolip(u, st, out, ST):
    M = G["maps"]
    for f in X.unit_files(u["output"]):
        pf = pq.ParquetFile(f)
        for g in range(pf.metadata.num_row_groups):
            t = pf.read_row_group(g, columns=["ordinal", "pdb_id", "receptor_chain", "resolution", "binding_site_code", "ligand_ccd_id", "binding_site_residues_pdb", "catalytic_site_residues_pdb",
                                              "ec_number", "uniprot_id", "pubmed_id", "affinity_literature", "affinity_bindingdb", "ligand_serial_number"], use_threads=False)
            ords = t["ordinal"].to_numpy(); n = len(ords); D = {c: t[c].to_pylist() for c in t.column_names}
            toks = [[x.strip() for x in (D["uniprot_id"][i] or "").split(",") if x.strip()] for i in range(n)]
            flat = [x for ts in toks for x in ts]; own = np.array([i for i, ts in enumerate(toks) for _ in ts], np.int64)
            rule, akey, part = M.resolve(flat) if flat else (np.zeros(0, np.int8), np.zeros(0, np.int64), np.zeros(0, np.int32))
            s = np.full(n, X.S_NO_ID, np.int8); ak = np.full(n, -1, np.int64); pt = np.full(n, -1, np.int32); mr = np.zeros(n, np.int8)
            best = {}
            for j in range(len(flat)):
                i = own[j]; r = rule[j]
                if r in (X.R_PRIM, X.R_SEC): best.setdefault(i, {})[int(akey[j])] = (int(part[j]), int(r))
                else:
                    rank = {X.R_AMBIG: 5, X.R_ISO: 4, X.R_NOTFOUND: 3}.get(int(r), 0)
                    cur = {X.S_AMBIG: 5, X.S_ISOFORM: 4, X.S_NOTFOUND: 3, X.S_NO_ID: 0}.get(int(s[i]), 0)
                    if rank > cur: s[i] = {5: X.S_AMBIG, 4: X.S_ISOFORM, 3: X.S_NOTFOUND}[rank]
            for i, d in best.items():
                if len(d) == 1:
                    k_, (p_, r_) = next(iter(d.items())); s[i] = X.S_CAND; ak[i] = k_; pt[i] = p_; mr[i] = r_
                else:
                    s[i] = X.S_AMBIG
            st[ords] = s
            k = np.nonzero(s == X.S_CAND)[0]
            if len(k):
                out["lig"].append(mk(dict(akey=ak[k], part=pt[k], src=np.full(len(k), u["src_id"], np.int16), ord=ords[k].astype(np.int32), mrule=mr[k],
                                          pdb=pa.array([D["pdb_id"][i] for i in k], pa.string()), chain=pa.array([D["receptor_chain"][i] for i in k], pa.string()),
                                          ccd=pa.array([D["ligand_ccd_id"][i] for i in k], pa.string()), res=pa.array([D["resolution"][i] for i in k], pa.string()),
                                          bs=pa.array([D["binding_site_residues_pdb"][i] for i in k], pa.string()), cs=pa.array([D["catalytic_site_residues_pdb"][i] for i in k], pa.string()),
                                          ec=pa.array([D["ec_number"][i] for i in k], pa.string()), pmid=pa.array([D["pubmed_id"][i] for i in k], pa.string()),
                                          aff=pa.array(["; ".join(x for x in (("literature " + D["affinity_literature"][i]) if D["affinity_literature"][i] else "", ("BindingDB " + D["affinity_bindingdb"][i]) if D["affinity_bindingdb"][i] else "") if x) for i in k], pa.string()),
                                          serial=np.array([D["ligand_serial_number"][i] or 0 for i in k], np.int32), site=pa.array([D["binding_site_code"][i] for i in k], pa.string()))))
            ST["tok_primary"] += int((mr[k] == X.R_PRIM).sum()); ST["tok_secondary"] += int((mr[k] == X.R_SEC).sum())


SCAN = {"gaf": ("go", scan_gaf), "p2ipr": ("ipr", scan_p2ipr), "pfam_regions": ("pfam", scan_pfam), "intact": ("ixn", scan_intact), "biogrid": ("ixn", scan_biogrid),
        "react_sbml": ("pw", scan_sbml), "biolip": ("lig", scan_biolip)}


def do_group(a):
    gid, units = a
    mark = "%s/astats/g%05d.json" % (C.OUT, gid)
    if os.path.exists(mark):
        return gid, None
    t0 = time.time()
    rule = units[0]["rule"]; kind, fn = SCAN[rule]
    out = {kind: []}; ST = dict(tok_primary=0, tok_secondary=0, rows_two_sided=0)
    states = {}
    for u in units:
        st = np.zeros(u["records"], np.int8)
        fn(u, st, out, ST)
        states[u["src_id"]] = st
    nc = tab_to_buckets(kind, cat(out[kind]), gid)
    cnt = {}
    for sid, st in states.items():
        unset = int((st == X.S_UNSET).sum())
        assert unset == 0, ("unset records", sid, unset)
        C.atomic_write(pa.table({"s": st}), "%s/state/%05d.parquet" % (C.OUT, sid))
        cnt[sid] = {int(k): int(v) for k, v in zip(*np.unique(st, return_counts=True))}
    res = dict(gid=gid, rule=rule, units=[u["src_id"] for u in units], records=sum(u["records"] for u in units), cand_rows=nc, states=cnt, seconds=round(time.time() - t0, 1), **ST)
    os.makedirs(os.path.dirname(mark), exist_ok=True)
    tmp = mark + ".tmp%d" % os.getpid(); json.dump(res, open(tmp, "w")); os.replace(tmp, mark)
    return gid, res


def safe(a):
    try:
        return do_group(a)
    except Exception:
        return a[0], {"error": traceback.format_exc()[-1500:]}


if __name__ == "__main__":
    procs = int(sys.argv[1]); only = sys.argv[2] if len(sys.argv) > 2 else ""
    gs = groups()
    si, sc = C.shard()
    jobs = [(i, g) for i, g in enumerate(gs) if i % sc == si and (not only or g[0]["rule"] in only.split(","))]
    print("shard %d/%d groups=%d of %d" % (si, sc, len(jobs), len(gs)), flush=True)
    t0 = time.time(); err = 0
    with mp.get_context("fork").Pool(procs, initializer=init) as pool:
        for gid, res in pool.imap_unordered(safe, jobs):
            if res and "error" in res: err += 1; print("ERROR", gid, res["error"], flush=True)
            else: print("group", gid, "skipped" if res is None else "%d recs %.0fs" % (res["records"], res["seconds"]), flush=True)
    print("done", len(jobs), "errors", err, round(time.time() - t0, 1), flush=True)
    sys.exit(1 if err else 0)
