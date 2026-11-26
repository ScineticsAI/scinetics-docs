"""T9-12 shared library: inputs of the render stage and the recipes `expr-pack` v1 (anchor ae_exp), `expr-gene` v1 (anchor ae_gene), `run-qc` v1 (anchor sra_run).
All text is produced by the functions below from the stage-1/2 summaries; nothing is typed by hand. Seed enters only through the split-independent tie-break hash."""
import os, re, sys, json, glob, hashlib, collections
import numpy as np, pyarrow as pa, pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 20261112
BUILD_ID = "t9-12-cell-agg-20261112"
DATASET = "nas4-supplemental"
R_EXP, R_GENE, R_RUN = ("expr-pack", 1), ("expr-gene", 1), ("run-qc", 1)
FACET_CHAR_BUDGET = 24576
PREF_MTX = ["aggregated_filtered_normalised_counts", "aggregated_filtered_counts", "aggregated_counts", "expression_tpm"]
MIN_CELLS_GENE_LIST = 200
LICENSES = {"expression-atlas": "PERMITTED_INTERNAL_NONCOMMERCIAL:expression-atlas", "change-seq": "PERMITTED_INTERNAL_NONCOMMERCIAL:ena-change-seq"}


def sha(b): return hashlib.sha256(b if isinstance(b, bytes) else b.encode("utf-8")).hexdigest()
def tie(item, kind, key): return sha(f"{SEED}|{item}|{kind}|{key}")
def split_of(ns, val):
    b = int(sha(f"item-split|{ns}:{val}")[:8], 16) % 10000
    return "test" if b < 50 else "dev" if b < 100 else "train"
def n(x): return f"{int(x):,}"
def g3(x):
    if x is None: return "NA"
    return f"{x:.3g}"
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
TAG = re.compile(r"<[^>]+>")
def clean(s, cap=None):
    s = EMAIL.sub("[email removed]", TAG.sub(" ", s)); s = re.sub(r"\s+", " ", s).strip().strip('"').strip()
    return s if cap is None or len(s) <= cap else s[:cap].rstrip() + " ..."
ENSG = re.compile(r"^ENSG\d{11}$")


class Inputs:
    def __init__(self, out):
        self.out = out
        sys.path.insert(0, HERE); sys.argv = [sys.argv[0], out]
        import s1_tab as T
        self.T = T
        self.U = T.U
        self.ubykey = {u["key"]: u for u in self.U}
        self.E = collections.defaultdict(lambda: dict(mode=None, idf=None, sdrf={}, cellmeta=None, mtx={}, marker=[], markergenes=[], analytics=[], bulkexpr=[], methods=[]))
        self.gene_stats = {}
        self.missing = collections.Counter()
        sp = f"{out}/s2/symbols.parquet"
        self.sym = {}
        if os.path.exists(sp):
            d = pq.read_table(sp, columns=["gene", "name"]).to_pydict(); self.sym = dict(zip(d["gene"], d["name"]))
        else: self.missing["symbols"] += 1
        for u in self.U:
            if u["group"] == "change-seq": continue
            kind = u["kind"]; e = self.E[u["exp"]]
            if e["mode"] is None: e["mode"] = "single_cell" if u["group"].endswith("single_cell") else "bulk"
            if kind in T.FN and T.sel(u) and not (kind == "methods" and u["alias_of"] is not None):
                p = f"{out}/s1/tab/{kind}/{u['key'][:16]}.json"
                if not os.path.exists(p): self.missing[kind] += 1; continue
                j = json.load(open(p)); j["unit"] = u["key"]; j["records_u"] = u["records"]; j["bytes_u"] = u["bytes"]
                if kind == "idf": e["idf"] = j
                elif kind == "sdrf": e["sdrf"][u["variant"]] = j
                elif kind == "cellmeta": e["cellmeta"] = j
                elif kind == "marker": e["marker"].append(j)
                elif kind == "markergenes": e["markergenes"].append(j)
                elif kind == "analytics": e["analytics"].append(j)
                elif kind == "bulkexpr": e["bulkexpr"].append(j)
                elif kind == "methods": e["methods"].append(j)
            elif kind == "mtx":
                p = f"{out}/s2/mtx_unit/{u['key'][:16]}.json"
                if not os.path.exists(p): self.missing["mtx"] += 1; continue
                j = json.load(open(p)); j["unit"] = u["key"]; j["bytes_u"] = u["bytes"]; e["mtx"][u["variant"]] = j

    def symbol(self, g, fb=None):
        return self.sym.get(g) or (fb if fb and fb != g else None)

    def gstats(self, unit):
        if unit not in self.gene_stats:
            self.gene_stats[unit] = pq.read_table(f"{self.out}/s2/gene_stats/{unit[:16]}.parquet").to_pydict()
        return self.gene_stats[unit]


# ------------------------------------------------------------------ facet helpers
class Facet:
    __slots__ = ("kind", "key", "text", "refs", "evidence", "shown", "rule")
    def __init__(self, kind, key, text, refs, evidence, shown=None, rule=""):
        self.kind, self.key, self.text, self.refs, self.evidence, self.shown, self.rule = kind, key, text, refs, evidence, shown or [], rule
def ref(unit, records, role, read_key=None, lo=0, hi=None):
    return dict(unit=unit, read_key=read_key or unit, row_lo=lo, row_hi=records if hi is None else hi, role=role)
def lab(sym, gid): return f"{sym} ({gid})" if sym and sym != gid else gid
def vtxt(vals, k=8):
    return ", ".join(f"{v if v != '' else '(empty)'} ({n(c)})" for v, c in vals[:k])


# ------------------------------------------------------------------ expr-pack v1
def design_lines(j, unit_records):
    cols = []
    for c in j["columns"]:
        nm = c.get("column")
        nrows = c.get("n_rows", j["n_rows"])
        cols.append((c["n_distinct"], nm, c, nrows))
    cols.sort(key=lambda x: (x[0], x[1]))
    out = []
    for nd, nm, c, nrows in cols[:12]:
        if nd > 0.5 * nrows and nd > 20: out.append(f"- {nm}: {n(nd)} distinct values over {n(nrows)} rows")
        else: out.append(f"- {nm}: {vtxt(c['top'])}" + (f"; {n(nd)} distinct" if nd > len(c["top"]) else ""))
    return out, len(cols)


def render_exp(acc, e, inp, drop=()):
    """-> (body, facets, totals). drop: facet kinds removed (isolation patch)."""
    F = []
    sc = e["mode"] == "single_cell"
    idf = e["idf"]
    if idf:
        L = idf["lines"]
        if "Investigation Title" in L:
            F.append(Facet("title", "title", "Title: " + clean(" ".join(L["Investigation Title"]["values"]), 400), [ref(idf["unit"], idf["records"], "idf")], 2, [L["Investigation Title"]["ordinal"]], "idf-title"))
        if "Experiment Description" in L:
            F.append(Facet("description", "description", "Description: " + clean(" ".join(L["Experiment Description"]["values"]), 1500), [ref(idf["unit"], idf["records"], "idf")], 2, [L["Experiment Description"]["ordinal"]], "idf-description"))
        if "Experimental Factor Name" in L:
            names = L["Experimental Factor Name"]["values"]; types = L.get("Experimental Factor Type", {}).get("values", [])
            F.append(Facet("factors", "factors", "Experimental factors: " + ", ".join(clean(x, 80) for x in names[:12]), [ref(idf["unit"], idf["records"], "idf")], 2, [L["Experimental Factor Name"]["ordinal"]], "idf-factors"))
        if "PubMed ID" in L:
            ids = [x for x in L["PubMed ID"]["values"] if re.fullmatch(r"\d{1,9}", x.strip())][:8]
            if ids: F.append(Facet("pubmed", "pubmed", "PubMed: " + ", ".join(ids), [ref(idf["unit"], idf["records"], "idf")], 2, [L["PubMed ID"]["ordinal"]], "idf-pubmed"))
    # design
    dj = e["cellmeta"] if sc and e["cellmeta"] else (e["sdrf"].get("condensed") or e["sdrf"].get("full"))
    if dj:
        lines, ncols = design_lines(dj, dj["records"])
        hdr = f"Design ({n(dj['n_rows'])} {'cells' if sc and e['cellmeta'] is dj else 'rows'}; {len(lines)} of {ncols} attributes listed):"
        F.append(Facet("design", "design", hdr + "\n" + "\n".join(lines), [ref(dj["unit"], dj["records"], "design")], 2, [], "design-top8"))
    # matrices
    mt = [(v, e["mtx"][v]) for v in PREF_MTX if v in e["mtx"]]
    mt += [(v, j) for v, j in sorted(e["mtx"].items()) if v not in PREF_MTX]
    if mt:
        ls = []
        for v, j in mt[:4]:
            dens = j["density"]
            ls.append(f"- {v}: {n(j['n_genes'])} genes x {n(j['n_cells'])} cells; {n(j['nnz_counted'])} non-zero entries (density {g3(dens*100) if dens is not None else 'NA'}%); cells with entries {n(j['cells_with_entries'])}; entries per cell median {g3(j['cell_nnz_median'])} (10th percentile {g3(j['cell_nnz_p10'])}, 90th {g3(j['cell_nnz_p90'])}); sum of values {g3(j['value_sum'])}")
        F.append(Facet("matrix", "matrix", "Single-cell matrices:\n" + "\n".join(ls), [ref(j["unit"], j["records"], "matrix") for v, j in mt[:4]], 3, [], "matrix-dims"))
        # top genes of the preferred matrix
        v, j = mt[0]
        if j["label_status"] == "ok":
            gs = inp.gstats(j["unit"])
            idx = sorted(range(len(gs["row_idx"])), key=lambda i: (-gs["sum"][i], gs["gene"][i]))[:20]
            rows = [f"- {lab(inp.symbol(gs['gene'][i], gs['symbol'][i]), gs['gene'][i])}: sum {g3(gs['sum'][i])}, non-zero in {g3(100 * gs['nnz_pos'][i] / j['n_cells'])}% of cells, mean per cell {g3(gs['sum'][i] / j['n_cells'])}" for i in idx]
            F.append(Facet("top_genes", "top_genes", f"Top 20 genes by summed value ({v}):\n" + "\n".join(rows),
                           [ref(j["unit"], j["records"], "matrix"), ref(j["rows_key"], inp.ubykey[j["rows_key"]]["records"], "gene_labels", j["rows_read_key"])] + ([ref(j["decorated_key"], inp.ubykey[j["decorated_key"]]["records"], "gene_symbols", j["decorated_read_key"])] if j["decorated_key"] else []), 3,
                           [], "top20-by-sum"))
    # markers
    mk = []
    for j in sorted(e["marker"], key=lambda j: j["variant"]):
        for k in j["keys"][:6]:
            cl = []
            for c in k["clusters"][:16]:
                cl.append(f"cluster {c['cluster']}: " + ", ".join(f"{lab(inp.symbol(t['gene']), t['gene'])}: p {g3(t['p'])}, mean {g3(t['mean'])}" for t in c["top"]))
            mk.append((j, f"- marker_stats {j['variant']}, grouping_where_marker {k['grouping']}, group_where_marker {k['group']} ({len(k['clusters'])} clusters, first {min(16, len(k['clusters']))} shown; top 3 genes per cluster by p ascending then mean descending): " + " | ".join(cl),
                       [t["ordinal"] for c in k["clusters"][:16] for t in c["top"]]))
    if mk:
        mk = mk[:6]
        F.append(Facet("markers", "markers", "Cluster markers:\n" + "\n".join(x[1] for x in mk), [ref(j["unit"], j["records"], "marker") for j in {x[0]["unit"]: x[0] for x in mk}.values()], 3, sorted(o for x in mk for o in x[2])[:200], "marker-top3"))
    mg = []
    for j in sorted(e["markergenes"], key=lambda j: (int(j["variant"]) if str(j["variant"]).isdigit() else 10**9, j["variant"]))[:3]:
        cl = [f"cluster {c['cluster']}: " + ", ".join(f"{lab(inp.symbol(t['gene']), t['gene'])}: score {t['score']}, logFC {t['logfc']}" for t in c["top"]) for c in j["clusters"][:16]]
        mg.append((j, f"- marker_genes_{j['variant']} ({len(j['clusters'])} clusters, first {min(16, len(j['clusters']))} shown; top 3 by rank): " + " | ".join(cl), [t["ordinal"] for c in j["clusters"][:16] for t in c["top"]]))
    if mg:
        F.append(Facet("markergenes", "markergenes", "Ranked marker genes:\n" + "\n".join(x[1] for x in mg), [ref(x[0]["unit"], x[0]["records"], "markergenes") for x in mg], 3, sorted(o for x in mg for o in x[2])[:200], "markergenes-top3"))
    # differential expression
    de = []
    for j in sorted(e["analytics"], key=lambda j: j["variant"]):
        arr = j["variant"].split("|")[0] or "NA"
        for c in j["contrasts"]:
            de.append((-c["n_sig"], arr, c["name"], j, c))
    de.sort(key=lambda x: (x[0], x[1], x[2]))
    if de:
        ls = []; refs = {}; shown = []
        for _, arr, nm, j, c in de[:16]:
            up = "; up: " + ", ".join(f"{lab(t['name'], t['gene'])} log2FC {g3(t['log2fc'])} p {g3(t['p'])}" for t in c.get("top_up", [])[:5]) if c.get("top_up") else ""
            dn = "; down: " + ", ".join(f"{lab(t['name'], t['gene'])} log2FC {g3(t['log2fc'])} p {g3(t['p'])}" for t in c.get("top_down", [])[:5]) if c.get("top_down") else ""
            ls.append(f"- {arr} contrast {nm}: {n(c['n_tested'])} rows tested, {n(c['n_sig'])} with p < 0.05{up}{dn}")
            refs[j["unit"]] = ref(j["unit"], j["records"], "analytics"); shown += [t["ordinal"] for t in c.get("top_up", [])[:5] + c.get("top_down", [])[:5]]
        F.append(Facet("de", "de", f"Differential expression ({len(de)} contrasts, {len(ls)} shown by number of p < 0.05 rows):\n" + "\n".join(ls), list(refs.values()), 3, sorted(shown)[:400], "de-top5"))
    # bulk expression
    be = sorted(e["bulkexpr"], key=lambda j: j["variant"])[:4]
    if be:
        ls = []
        for j in be:
            ty = j["variant"].split("|")[0]
            ls.append(f"- {ty} (id column {j['id_column']}): {n(j['n_genes_rows'])} rows x {n(j['n_samples'])} samples; library size min {g3(j['lib_min'])}, median {g3(j['lib_median'])}, max {g3(j['lib_max'])}; detected rows per sample median {n(j['detected_median'])}; top by mean: " + ", ".join(f"{lab(t['name'], t['gene'])} {g3(t['mean'])}" for t in j["top_genes"][:10]))
        F.append(Facet("bulk_expr", "bulk_expr", "Bulk expression tables:\n" + "\n".join(ls), [ref(j["unit"], j["records"], "bulkexpr") for j in be], 3, [], "bulk-lib-top10"))
    # methods
    me = [m for m in e["methods"]][:1]
    if me:
        rows = me[0]["rows"][:4]
        F.append(Facet("methods", "methods", "Analysis methods:\n" + "\n".join(f"- {clean(r['key'], 80)}: {clean(r['text'], 600)}" for r in rows), [ref(me[0]["unit"], me[0]["records"], "methods")], 2, [r["ordinal"] for r in rows], "methods-first4"))
    # assemble with the character budget (the header and title/description/factors/pubmed are core)
    core_kinds = ("title", "description", "factors", "pubmed")
    kept = []; used = 0; totals = collections.Counter(); keptc = collections.Counter(); trunc = False
    for f in F:
        totals[f.kind] += 1
        if f.kind in drop: continue
        if f.kind in core_kinds: kept.append(f); keptc[f.kind] += 1; continue
        if used + len(f.text) <= FACET_CHAR_BUDGET: kept.append(f); used += len(f.text); keptc[f.kind] += 1
        else: trunc = True
    head = f"Expression Atlas experiment {acc} ({'single-cell' if sc else 'bulk'} RNA expression, Homo sapiens)"
    body = head + "\n" + "\n".join(f.text for f in kept) + "\n"
    return body, kept, dict(totals=dict(totals), kept=dict(keptc), truncated=trunc or any(k not in keptc and totals[k] for k in totals), withheld=sorted(set(f.kind for f in F if f.kind in drop)))


# ------------------------------------------------------------------ expr-gene v1
def build_gene_tables(inp):
    """-> dict gene -> info from the preferred matrix of every single-cell experiment, DE units and marker tables"""
    G = collections.defaultdict(lambda: dict(sc=[], sc_exps=0, de_tests=0, de_sig=0, de_exps=set(), de=[], mk=[], sym=collections.Counter()))
    n_sc = 0
    for acc in sorted(inp.E):
        e = inp.E[acc]
        for v in PREF_MTX:
            if v in e["mtx"] and e["mtx"][v]["label_status"] == "ok":
                j = e["mtx"][v]; n_sc += 1; gs = inp.gstats(j["unit"])
                for i in range(len(gs["row_idx"])):
                    g = gs["gene"][i]
                    if not ENSG.match(g): continue
                    r = G[g]; r["sc_exps"] += 1
                    if gs["symbol"][i]: r["sym"][gs["symbol"][i]] += 1
                    if j["n_cells"] >= MIN_CELLS_GENE_LIST and gs["nnz_pos"][i] > 0:
                        r["sc"].append((-(gs["nnz_pos"][i] / j["n_cells"]), -j["n_cells"], acc, v, int(gs["nnz_pos"][i]), j["n_cells"], gs["sum"][i] / j["n_cells"], j["unit"], int(gs["row_idx"][i]), j["records"]))
                break
        for j in e["marker"]:
            for k in j["keys"]:
                for c in k["clusters"]:
                    for t in c["top"]:
                        if ENSG.match(t["gene"]): G[t["gene"]]["mk"].append((t["p"], -t["mean"], acc, j["variant"], k["grouping"], k["group"], c["cluster"], t["ordinal"], j["unit"], j["records"]))
    # DE
    for acc in sorted(inp.E):
        for j in inp.E[acc]["analytics"]:
            k16 = j["unit"][:16]
            cp = f"{inp.out}/s1/tab/gene_de/{k16}.counts.parquet"; kp = f"{inp.out}/s1/tab/gene_de/{k16}.cands.parquet"
            if not os.path.exists(cp): inp.missing["gene_de"] += 1; continue
            c = pq.read_table(cp).to_pydict()
            for g, a, b in zip(c["gene"], c["n_tests"], c["n_sig"]):
                if ENSG.match(g): r = G[g]; r["de_tests"] += a; r["de_sig"] += b; r["de_exps"].add(acc)
            d = pq.read_table(kp).to_pydict()
            arr = j["variant"].split("|")[0]
            for g, ct, o, p, f in zip(d["gene"], d["contrast"], d["ordinal"], d["p"], d["log2fc"]):
                if ENSG.match(g): G[g]["de"].append((-abs(f), acc, arr, ct, o, p, f, j["unit"], j["records"]))
    return G, n_sc


def render_gene(g, r, n_sc, symd, drop=()):
    F = []
    sym = symd.get(g) or ((sorted(r["sym"].items(), key=lambda x: (-x[1], x[0]))[0][0]) if r["sym"] else None)
    if sym == g: sym = None
    if r["sc_exps"]:
        top = sorted(r["sc"])[:24]
        ls = [f"- {x[2]}{'' if x[3] == PREF_MTX[0] else ' (' + x[3] + ')'}: non-zero in {g3(-x[0]*100)}% of {n(x[5])} cells, mean value per cell {g3(x[6])}" for x in top]
        txt = f"Single-cell: non-zero entries in {n(r['sc_exps'])} of {n_sc} single-cell experiments (preferred matrix per experiment)." + (f" Largest share of cells with a non-zero entry among experiments with at least {MIN_CELLS_GENE_LIST} cells ({len(top)} of {len(r['sc'])} listed; matrix {PREF_MTX[0]} unless noted):\n" + "\n".join(ls) if top else "")
        F.append(Facet("sc_expression", "sc_expression", txt, [ref(x[7], x[9], "matrix") for x in top] if top else [], 3, [], "sc-share-top24"))
    if r["mk"]:
        mk = sorted(r["mk"])[:8]
        F.append(Facet("marker", "marker", f"Top-3 marker rows ({len(mk)} of {len(r['mk'])} shown; p ascending, then mean descending):\n" + "\n".join(f"- {x[2]} {x[3]}, grouping {x[4]} group {x[5]} cluster {x[6]}: p {g3(x[0])}, mean {g3(-x[1])}" for x in mk), [ref(x[8], x[9], "marker") for x in mk], 3, [x[7] for x in mk], "marker-top8"))
    if r["de_tests"]:
        de = sorted(r["de"])[:8]
        txt = f"Bulk differential expression: tested in {n(r['de_tests'])} (row, contrast) pairs over {n(len(r['de_exps']))} experiments; p < 0.05 in {n(r['de_sig'])}." + (f" Largest |log2FC| among p < 0.05 ({len(de)} of up to 8 per experiment table kept, global top 8 listed):\n" + "\n".join(f"- {x[1]}{' ' + x[2] if x[2] else ''} contrast {x[3]}: log2FC {g3(x[6])}, p {g3(x[5])}" for x in de) if de else "")
        F.append(Facet("bulk_de", "bulk_de", txt, [ref(x[7], x[8], "analytics") for x in de], 3, [x[4] for x in de], "de-top8"))
    totals = collections.Counter(); keptc = collections.Counter(); kept = []; used = 0
    for f in F:
        totals[f.kind] += 1
        if f.kind in drop: continue
        if used + len(f.text) <= FACET_CHAR_BUDGET: kept.append(f); used += len(f.text); keptc[f.kind] += 1
    head = f"Expression Atlas gene summary: {lab(sym, g)}"
    body = head + "\n" + "\n".join(f.text for f in kept) + "\n"
    return body, kept, dict(totals=dict(totals), kept=dict(keptc), truncated=sum(totals.values()) > sum(keptc.values()), withheld=sorted(set(f.kind for f in F if f.kind in drop)))


# ------------------------------------------------------------------ run-qc v1
def render_run(run, mates, drop=()):
    """mates: list of fastq json (mate '0' single, '1', '2')"""
    ls = []
    for m in sorted(mates, key=lambda m: m["mate"]):
        tb = m["total_bases"]; b = m["bases"]
        gc = (b["G"] + b["C"]) / max(1, b["A"] + b["C"] + b["G"] + b["T"])
        lh = m["length_hist"]; mode = max(lh.items(), key=lambda x: (x[1], -int(x[0])))
        ls.append(f"- {'mate ' + m['mate'] if m['mate'] != '0' else 'single file'}: {n(m['reads'])} reads, {n(tb)} bases; read length {min(map(int, lh))}-{max(map(int, lh))} (mode {mode[0]}, {g3(100 * mode[1] / m['reads'])}% of reads); GC {g3(100 * gc)}% of A/C/G/T; N {g3(100 * b['N'] / max(1, tb))}% of bases; mean base quality {g3(m['q_mean'])} (Phred+33), {g3(100 * m['q30_share'])}% of bases at Q30 or above; read ids {m['first_read_id']} to {m['last_read_id']}")
    refs = [ref(m["key"], m["records"], "fastq") for m in sorted(mates, key=lambda m: m["mate"])]
    F = [Facet("read_qc", "read_qc", "Read summary:\n" + "\n".join(ls), refs, 3, [], "fastq-exact-counts")]
    kept = [f for f in F if f.kind not in drop]
    head = f"Change-seq off-target sequencing run {run} (study PRJNA625995, ENA FASTQ, paired={'yes' if len(mates) == 2 else 'no'})"
    return head + "\n" + "\n".join(f.text for f in kept) + "\n", kept, dict(totals={"read_qc": 1}, kept={"read_qc": len(kept)}, truncated=False, withheld=[])
