"""T9-12 stage 2: merge per-part partials of every matrix unit (sorted part order, float64) -> per-unit JSON + per-gene stats table with gene labels from the matrix's row-label unit.
usage: s2_mtx_merge.py OUT"""
import os, sys, json, glob, time, hashlib, multiprocessing as mp
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
pa.set_cpu_count(1)
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
U = pq.read_table(HERE + "/../out/units.parquet").to_pylist()
byexp = {}
for u in U:
    if u["group"] == "expr-atlas-single_cell" and u["kind"] in ("mtx", "mtx_rows", "mtx_cols"): byexp.setdefault((u["exp"], u["kind"], u["variant"]), u)
def r6(x): return float(f"{x:.6g}")
def labels(u):
    out = []
    for f in sorted(glob.glob(u["read_output"] + "/records/part-*.parquet")):
        t = pq.read_table(f, columns=["raw_record"])
        out += [b.decode("utf-8", "replace").rstrip("\r\n").split("\t") for b in t.column("raw_record").to_pylist()]
    return out
def work(u):
    k16 = u["key"][:16]; op = f"{OUT}/s2/mtx_unit/{k16}.json"
    if os.path.exists(op): return (u["key"], "skip")
    fs = sorted(glob.glob(f"{OUT}/s1/mtx/{k16}/p*.npz"))
    nparts = len(glob.glob(u["read_output"] + "/records/part-*.parquet"))
    if len(fs) != nparts: return (u["key"], f"missing_parts {len(fs)}/{nparts}")
    gpos = gsum = gsq = None; cellcc = {}; meta = np.zeros(10, np.int64); ords = []
    clo_all = []; ccs = []
    for f in fs:
        z = np.load(f)
        if gpos is None: gpos = z["gpos"].copy(); gsum = z["gsum"].copy(); gsq = z["gsq"].copy()
        else: gpos += z["gpos"]; gsum += z["gsum"]; gsq += z["gsq"]
        m = z["meta"]; meta[:5] += m[:5]; nr, nc, nnz = int(m[5]), int(m[6]), int(m[7]); ords.append((int(m[8]), int(m[9]), int(m[0])))
        clo_all.append(int(z["clo"][0])); ccs.append(z["cc"])
    cell = np.zeros(nc + 2, np.int64)
    for lo, cc in zip(clo_all, ccs):
        if len(cc): cell[lo:lo + len(cc)] += cc
    cell = cell[1:nc + 1]
    present = cell[cell > 0]
    contiguous = all(ords[i][1] + 1 == ords[i + 1][0] for i in range(len(ords) - 1)) and ords[0][0] == 0
    res = dict(key=u["key"], exp=u["exp"], variant=u["variant"], records=u["records"], n_genes=nr, n_cells=nc, nnz_header=nnz, nnz_counted=int(meta[0]), parts=len(fs),
               bad_row=int(meta[1]), bad_col=int(meta[2]), bad_value=int(meta[3]), nonpositive=int(meta[4]), ordinals_contiguous=bool(contiguous), last_ordinal=ords[-1][1],
               genes_with_entries=int((gpos[1:] > 0).sum()), cells_with_entries=int(len(present)), density=r6(nnz / (nr * nc)) if nr * nc else None,
               cell_nnz_median=float(np.median(present)) if len(present) else None, cell_nnz_mean=r6(float(present.mean())) if len(present) else None,
               cell_nnz_p10=float(np.percentile(present, 10)) if len(present) else None, cell_nnz_p90=float(np.percentile(present, 90)) if len(present) else None,
               value_sum=r6(float(gsum.sum())))
    # labels
    rows_u = byexp.get((u["exp"], "mtx_rows", u["variant"])); dec_u = byexp.get((u["exp"], "mtx_rows", u["variant"] + ".decorated")); cols_u = byexp.get((u["exp"], "mtx_cols", u["variant"]))
    gid = sym = None; res["rows_key"] = rows_u["key"] if rows_u else None; res["rows_read_key"] = rows_u["read_key"] if rows_u else None
    res["decorated_key"] = dec_u["key"] if dec_u else None; res["decorated_read_key"] = dec_u["read_key"] if dec_u else None; res["cols_key"] = cols_u["key"] if cols_u else None
    res["label_status"] = "no_rows_file"
    if rows_u:
        L = labels(rows_u); res["rows_file_lines"] = len(L)
        if len(L) == nr: gid = [x[0] for x in L]; res["label_status"] = "ok"
        else: res["label_status"] = f"rows_file_lines_{len(L)}_ne_header_{nr}"
        if dec_u and gid is not None:
            D = labels(dec_u)
            if len(D) == nr: sym = [x[0] if x else "" for x in D]
            else: res["decorated_status"] = f"lines_{len(D)}_ne_{nr}"
    idx = np.nonzero(gpos[1:] > 0)[0] + 1
    tb = pa.table(dict(row_idx=idx.astype(np.int64), gene=[gid[i - 1] if gid else None for i in idx], symbol=[sym[i - 1] if sym else None for i in idx], nnz_pos=gpos[idx], sum=gsum[idx], sumsq=gsq[idx]))
    gp = f"{OUT}/s2/gene_stats/{k16}.parquet"; os.makedirs(os.path.dirname(gp), exist_ok=True); pq.write_table(tb, gp + f".tmp{os.getpid()}"); os.replace(gp + f".tmp{os.getpid()}", gp)
    res["gene_stats_sha256"] = hashlib.sha256(open(gp, "rb").read()).hexdigest()
    os.makedirs(os.path.dirname(op), exist_ok=True); tmp = op + f".tmp{os.getpid()}"; json.dump(res, open(tmp, "w"), sort_keys=True); os.replace(tmp, op)
    return (u["key"], "done")
if __name__ == "__main__":
    tasks = sorted([u for u in U if u["kind"] == "mtx"], key=lambda u: -u["records"])
    P = int(float(os.environ.get("T912_PROCS") or os.environ.get("RESOURCE_CPU_CORES", 4))); t0 = time.time(); c = {}
    with mp.Pool(P) as pool:
        for key, st in pool.imap_unordered(work, tasks, chunksize=1):
            c[st.split()[0]] = c.get(st.split()[0], 0) + 1
            if st.startswith("missing"): print(key[:16], st, flush=True)
    print("DONE", c, time.time() - t0, flush=True)
