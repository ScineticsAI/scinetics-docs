"""T9-12 stage 1 (tables): per-unit exact summaries of the Expression Atlas table units. One task = one catalog unit (read at its canonical copy if the row is a dedup alias).
kinds: analytics (chosen variant per experiment+array), bulkexpr, marker, markergenes, sdrf, cellmeta, idf, methods.
Outputs OUT/tab/<kind>/<key16>.json (+ OUT/tab/gene_de/<key16>.{counts,cands}.parquet for analytics). Skips units whose output exists; writes tmp then renames.
usage: s1_tab.py OUT [--kind K] [--limit N]"""
import os, sys, json, glob, math, time, collections, multiprocessing as mp
import numpy as np, pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc
pa.set_cpu_count(1)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT = sys.argv[1]
U = pq.read_table(HERE + "/../out/units.parquet").to_pylist()
PREF = ["unrounded", "", "undecorated.unrounded", "undecorated", "rounded", "undecorated.rounded", "backup"]   # analytics variant preference (suffix after '.tsv.')
def choose_analytics(us):
    by = collections.defaultdict(list)
    for u in us:
        if u["kind"] == "analytics":
            arr, suf = u["variant"].split("|"); by[(u["exp"], arr)].append((PREF.index(suf.lstrip(".")) if suf.lstrip(".") in PREF else 99, u["key"], u))
    return {k: sorted(v, key=lambda x: (x[0], x[1]))[0][2]["key"] for k, v in by.items()}
CHOSEN_AN = set(choose_analytics(U).values())
def choose_bulkexpr(us):
    by = collections.defaultdict(list)
    for u in us:
        if u["kind"] == "bulkexpr":
            ty, suf = u["variant"].split("|"); by[(u["exp"], ty)].append((0 if suf == "" else 1, u["key"]))
    return {sorted(v)[0][1] for v in by.values()}
CHOSEN_BE = choose_bulkexpr(U)
def sel(u):
    k = u["kind"]
    if k == "analytics": return u["key"] in CHOSEN_AN
    if k == "bulkexpr": return u["key"] in CHOSEN_BE
    if k == "idf": return u["variant"] == ""
    if k == "sdrf" or k in ("marker", "markergenes", "cellmeta", "methods"): return True
    return False
def f64(a):
    """string column -> float64 numpy; NaN for NA / empty / unparsable. A cell holding a comma-separated list of numbers ('4,4,4,4,5') is read as the mean of its numbers."""
    if a.type in (pa.string(), pa.large_string()):
        a = a.cast(pa.large_string())
        if pc.any(pc.match_substring(a, ",")).as_py():
            try:
                b = pc.if_else(pc.is_in(a, pa.array(["NA", "", "N/A", "NaN", "nan", "null"], pa.large_string())), pa.scalar(None, pa.large_string()), a)
                lst = pc.split_pattern(b, ",").combine_chunks() if isinstance(b, pa.ChunkedArray) else pc.split_pattern(b, ",")
                lst = lst.fill_null([None]) if lst.null_count else lst
                flat = pc.cast(pc.list_flatten(lst), pa.float64()).to_numpy(zero_copy_only=False)
                off = lst.offsets.to_numpy(); cnt = np.diff(off)
                out = np.full(len(lst), np.nan)
                ok = cnt > 0
                out[ok] = np.add.reduceat(flat, off[:-1][ok]) / cnt[ok] if len(flat) else np.nan
                if b.null_count: out[np.asarray(b.is_null())] = np.nan
                return out
            except Exception:
                return np.array([_lst(s) for s in a.to_pylist()], dtype=np.float64)
        a = pc.if_else(pc.is_in(a, pa.array(["NA", "", "N/A", "NaN", "nan", "null"], pa.large_string())), pa.scalar(None, pa.large_string()), a)
    try: x = pc.cast(a, pa.float64())
    except Exception:
        x = pa.array([_f(s) for s in a.to_pylist()], pa.float64())
    return x.to_numpy(zero_copy_only=False).astype(np.float64) if x.null_count == 0 else pc.fill_null(x, float("nan")).to_numpy(zero_copy_only=False).astype(np.float64)
def _lst(s):
    if s is None: return float("nan")
    v = [_f(t) for t in s.split(",")]
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else float("nan")
def _f(s):
    try: return float(s)
    except Exception: return None
def tables(u, cols=None):
    for f in sorted(glob.glob(u["read_output"] + "/records/part-*.parquet")):
        pf = pq.ParquetFile(f)
        for g in range(pf.num_row_groups):
            yield pf.read_row_group(g, columns=cols, use_threads=False)
def payload_fields(t, nested):
    p = t.column("payload").combine_chunks()
    return p.field("fields") if nested else p
def unwrap(p):
    nm = [f.name for f in p.type]
    return p.field("fields") if "fields" in nm and pa.types.is_struct(p.type.field("fields").type) else p
def r6(x): return float(f"{x:.6g}")
TOP = 8
# ---------------------------------------------------------------- analytics
def do_analytics(u):
    parts = []
    for t in tables(u, ["ordinal", "payload"]):
        parts.append(t)
    t = pa.concat_tables(parts); p = unwrap(t.column("payload").combine_chunks()); names = [f.name for f in p.type]; GCOL = "Gene ID" if "Gene ID" in names else names[0]
    ordn = t.column("ordinal").to_numpy(zero_copy_only=False)
    gid = np.array(p.field(GCOL).to_pylist(), dtype=object); gname = p.field("Gene Name").to_pylist() if "Gene Name" in names else [None] * len(gid)
    de = p.field("Design Element").to_pylist() if "Design Element" in names else [None] * len(gid)
    cons = []
    for n in names:
        if n.endswith(".p-value"):
            b = n[:-8]
            cons.append((b, n, b + ".t-statistic" if b + ".t-statistic" in names else None, b + ".log2foldchange" if b + ".log2foldchange" in names else None))
    cons.sort()
    has_gene = np.array([bool(x) and x not in ("NA",) for x in gid])
    res = dict(n_rows=int(len(gid)), n_rows_without_gene=int((~has_gene).sum()), n_genes=int(len(set(gid[has_gene]))), contrasts=[])
    ctab_n = collections.defaultdict(lambda: [0, 0]); cand = collections.defaultdict(list)
    for (b, pc_, tc, fc_) in cons:
        pv = f64(p.field(pc_)); fc = f64(p.field(fc_)) if fc_ else np.full(len(pv), np.nan)
        ok = has_gene & np.isfinite(pv); sig = ok & (pv < 0.05)
        c = dict(name=b, n_tested=int(ok.sum()), n_sig=int(sig.sum()), n_sig_with_fc=int((sig & np.isfinite(fc)).sum()))
        cand_idx = np.nonzero(sig & np.isfinite(fc))[0]
        def row(i): return dict(gene=gid[i], name=gname[i], design_element=de[i], ordinal=int(ordn[i]), p=r6(pv[i]), log2fc=r6(fc[i]))
        if len(cand_idx):
            up = sorted(cand_idx, key=lambda i: (-fc[i], pv[i], ordn[i]))[:TOP]; dn = sorted(cand_idx, key=lambda i: (fc[i], pv[i], ordn[i]))[:TOP]
            c["top_up"] = [row(i) for i in up if fc[i] > 0]; c["top_down"] = [row(i) for i in dn if fc[i] < 0]
        res["contrasts"].append(c)
        # per gene counts and candidates
        for i in np.nonzero(ok)[0]:
            a = ctab_n[gid[i]]; a[0] += 1; a[1] += int(pv[i] < 0.05)
        for i in cand_idx: cand[gid[i]].append((-abs(fc[i]), b, int(ordn[i]), r6(pv[i]), r6(fc[i])))
    gp = f"{OUT}/tab/gene_de/{u['key'][:16]}"
    os.makedirs(os.path.dirname(gp), exist_ok=True)
    g = sorted(ctab_n)
    pq.write_table(pa.table(dict(gene=g, n_tests=[ctab_n[x][0] for x in g], n_sig=[ctab_n[x][1] for x in g])), gp + ".counts.tmp%d" % os.getpid()); os.replace(gp + ".counts.tmp%d" % os.getpid(), gp + ".counts.parquet")
    rows = []
    for x in sorted(cand):
        for k_, b, o, pv_, f_ in sorted(cand[x])[:TOP]: rows.append((x, b, o, pv_, f_))
    pq.write_table(pa.table(dict(gene=[r[0] for r in rows], contrast=[r[1] for r in rows], ordinal=[r[2] for r in rows], p=[r[3] for r in rows], log2fc=[r[4] for r in rows])), gp + ".cands.tmp%d" % os.getpid()); os.replace(gp + ".cands.tmp%d" % os.getpid(), gp + ".cands.parquet")
    return res
# ---------------------------------------------------------------- bulk expression
def do_bulkexpr(u):
    sums = None; det = None; n = 0; names = None; genes = []; gsym = []; nan = 0
    gmean = []
    for t in tables(u, ["payload"]):
        p = unwrap(t.column("payload").combine_chunks()); nm = [f.name for f in p.type]
        if names is None:
            names = nm; GC = "Gene ID" if "Gene ID" in nm else nm[0]; NC = "Gene Name" if "Gene Name" in nm else None; sc = [x for x in nm if x not in (GC, NC)]; sums = np.zeros(len(sc)); det = np.zeros(len(sc), np.int64)
        M = np.stack([f64(p.field(c)) for c in sc], axis=1)
        nan += int(np.isnan(M).sum()); M = np.nan_to_num(M)
        sums += M.sum(0); det += (M > 0).sum(0); n += M.shape[0]
        genes += p.field(GC).to_pylist(); gsym += p.field(NC).to_pylist() if NC else [None] * M.shape[0]
        gmean.append(M.sum(1) / max(1, M.shape[1]))
    gm = np.concatenate(gmean) if gmean else np.zeros(0)
    order = sorted(range(len(gm)), key=lambda i: (-gm[i], genes[i]))[:20]
    srt = sorted(sums.tolist())
    return dict(id_column=GC, n_genes_rows=n, n_samples=len(sc), cells_na=nan, lib_min=r6(srt[0]), lib_median=r6(srt[len(srt) // 2]), lib_max=r6(srt[-1]),
                detected_median=int(sorted(det.tolist())[len(sc) // 2]), top_genes=[dict(gene=genes[i], name=gsym[i], mean=r6(gm[i])) for i in order])
# ---------------------------------------------------------------- markers
def do_marker(u):
    rows = []
    for t in tables(u, ["ordinal", "payload"]):
        f = t.column("payload").combine_chunks().field("fields")
        o = t.column("ordinal").to_pylist(); g = f.field("gene_id").to_pylist(); a = f.field("grouping_where_marker").to_pylist(); b = f.field("group_where_marker").to_pylist(); c = f.field("cluster_id").to_pylist()
        p = f.field("marker_p_value").to_pylist(); m = f.field("mean_expression").to_pylist()
        rows += list(zip(a, b, c, p, m, g, o))
    keys = collections.defaultdict(lambda: collections.defaultdict(list))
    for a, b, c, p, m, g, o in rows:
        if p is None or g is None: continue
        keys[(a, b)][c].append((p, -(m if m is not None else 0.0), g, o))
    kk = lambda s: (0, int(s)) if str(s).isdigit() else (1, str(s))
    out = []
    for (a, b) in sorted(keys, key=lambda x: (kk(x[0]), kk(x[1]))):
        cl = []
        for c in sorted(keys[(a, b)], key=kk):
            top = sorted(keys[(a, b)][c])[:3]
            cl.append(dict(cluster=c, n=len(keys[(a, b)][c]), top=[dict(gene=g, p=r6(p), mean=r6(-m), ordinal=o) for p, m, g, o in top]))
        out.append(dict(grouping=a, group=b, clusters=cl))
    return dict(n_rows=len(rows), keys=out)
def do_markergenes(u):
    rows = []
    for t in tables(u, ["ordinal", "payload"]):
        p = t.column("payload").combine_chunks()
        o = t.column("ordinal").to_pylist(); cl = p.field("cluster").to_pylist(); rk = p.field("rank").to_pylist(); g = p.field("genes").to_pylist(); s = p.field("scores").to_pylist(); lf = p.field("logfoldchanges").to_pylist(); pa_ = p.field("pvals_adj").to_pylist()
        rows += list(zip(cl, rk, g, s, lf, pa_, o))
    by = collections.defaultdict(list)
    for c, r, g, s, lf, pa_, o in rows:
        try: ri = int(r)
        except Exception: continue
        by[c].append((ri, g, s, lf, pa_, o))
    kk = lambda s: (0, int(s)) if str(s).isdigit() else (1, str(s))
    cls = []
    for c in sorted(by, key=kk):
        top = sorted(by[c])[:3]
        cls.append(dict(cluster=c, n=len(by[c]), top=[dict(rank=r, gene=g, score=s, logfc=lf, padj=pa_, ordinal=o) for r, g, s, lf, pa_, o in top]))
    return dict(n_rows=len(rows), clusters=cls)
# ---------------------------------------------------------------- design tables
def vc(counter, k=TOP):
    return [[v, c] for v, c in sorted(counter.items(), key=lambda x: (-x[1], x[0]))[:k]], len(counter)
def do_cellmeta(u):
    cnt = collections.defaultdict(collections.Counter); n = 0; names = None
    for t in tables(u, ["payload"]):
        p = t.column("payload").combine_chunks(); names = [f.name for f in p.type]; n += len(p)
        for nm in names:
            if nm == "id" or nm.endswith("_ontology") or nm.endswith("ontology") or nm.startswith("http"): continue
            cnt[nm].update(x if isinstance(x, (str, int, float, type(None))) else json.dumps(x, sort_keys=True) for x in p.field(nm).to_pylist())
    cols = []
    for nm in sorted(cnt):
        top, nd = vc(cnt[nm]); cols.append(dict(column=nm, n_distinct=nd, top=top))
    return dict(n_rows=n, columns=cols)
def do_sdrf(u):
    if u["variant"] == "condensed":   # raw tab lines: exp, array, sample, type, name, value, [ontology]
        cnt = collections.defaultdict(collections.Counter); n = 0
        for t in tables(u, ["raw_record"]):
            for b in t.column("raw_record").to_pylist():
                x = b.decode("utf-8", "replace").rstrip("\n").split("\t"); n += 1
                if len(x) >= 6: cnt[(x[3], x[4])][x[5]] += 1
        cols = []
        for k in sorted(cnt):
            top, nd = vc(cnt[k]); cols.append(dict(column=f"{k[0]}:{k[1]}", n_rows=sum(cnt[k].values()), n_distinct=nd, top=top))
        return dict(n_rows=n, columns=cols)
    cnt = collections.defaultdict(collections.Counter); n = 0
    for t in tables(u, ["payload"]):
        p = t.column("payload").combine_chunks()
        f = p.field("fields") if "fields" in [x.name for x in p.type] else p
        n += len(f)
        for nm in [x.name for x in f.type]:
            if nm.startswith("Characteristics") or nm.startswith("Factor Value") or nm.startswith("Characteristic"):
                if "ontology" in nm.lower() or "Term" in nm: continue
                cnt[nm].update(f.field(nm).to_pylist())
    cols = []
    for nm in sorted(cnt):
        top, nd = vc(cnt[nm]); cols.append(dict(column=nm, n_rows=sum(cnt[nm].values()), n_distinct=nd, top=top))
    return dict(n_rows=n, columns=cols)
IDF_KEYS = {"Investigation Title", "Experiment Description", "Experimental Factor Name", "Experimental Factor Type", "PubMed ID"}
def do_idf(u):
    lines = {}; n = 0
    for t in tables(u, ["ordinal", "raw_record"]):
        for o, b in zip(t.column("ordinal").to_pylist(), t.column("raw_record").to_pylist()):
            n += 1
            x = b.decode("utf-8", "replace").rstrip("\r\n").split("\t")
            if x[0] in IDF_KEYS:
                v = [s.strip() for s in x[1:] if s.strip()]
                if v: lines[x[0]] = dict(ordinal=int(o), values=v)
    return dict(n_rows=n, lines=lines)
def do_methods(u):
    rows = []
    for t in tables(u, ["ordinal", "raw_record"]):
        for o, b in zip(t.column("ordinal").to_pylist(), t.column("raw_record").to_pylist()):
            x = b.decode("utf-8", "replace").rstrip("\r\n").split("\t", 1)
            rows.append(dict(ordinal=int(o), key=x[0], text=x[1] if len(x) > 1 else ""))
    return dict(n_rows=len(rows), rows=rows)
FN = dict(analytics=do_analytics, bulkexpr=do_bulkexpr, marker=do_marker, markergenes=do_markergenes, cellmeta=do_cellmeta, sdrf=do_sdrf, idf=do_idf, methods=do_methods)
def work(u):
    op = f"{OUT}/tab/{u['kind']}/{u['key'][:16]}.json"
    if os.path.exists(op): return (u["key"], 0, "skip")
    t0 = time.time(); r = FN[u["kind"]](u)
    r.update(key=u["key"], exp=u["exp"], kind=u["kind"], variant=u["variant"], records=u["records"], read_key=u["read_key"], alias_of=u["alias_of"], secs=round(time.time() - t0, 2))
    os.makedirs(os.path.dirname(op), exist_ok=True); tmp = op + ".tmp%d" % os.getpid()
    json.dump(r, open(tmp, "w"), sort_keys=True); os.replace(tmp, op)
    return (u["key"], u["records"], "done")
if __name__ == "__main__":
    kind = sys.argv[sys.argv.index("--kind") + 1] if "--kind" in sys.argv else None
    lim = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    tasks = [u for u in U if u["kind"] in FN and sel(u) and (kind is None or u["kind"] == kind)]
    tasks.sort(key=lambda u: -u["records"])      # biggest first
    if lim: tasks = tasks[:lim]
    sh = int(os.environ.get("RESOURCE_SHARD_INDEX", 0)); nsh = int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
    tasks = [t for i, t in enumerate(tasks) if i % nsh == sh]
    P = int(float(os.environ.get("T912_PROCS") or os.environ.get("RESOURCE_CPU_CORES", 4))); t0 = time.time(); tot = 0; k = 0
    with mp.Pool(P) as pool:
        for key, rec, st in pool.imap_unordered(work, tasks, chunksize=1):
            tot += rec; k += 1
            if k % 100 == 0 or k == len(tasks): print(f"{k}/{len(tasks)} records {tot:,} elapsed {time.time()-t0:.0f}s", flush=True)
    print("DONE", len(tasks), tot, time.time() - t0, flush=True)
