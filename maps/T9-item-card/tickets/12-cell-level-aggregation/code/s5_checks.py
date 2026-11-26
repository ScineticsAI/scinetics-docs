#!/usr/bin/env python3
"""T9-12 stage 5: checks. usage: s5_checks.py OUT CHECK [N] [SEED]
CHECK in: mtx_reader (reader path vs direct read on sampled windows), mtx_indep (independent pure-python recompute of sampled parts),
tab_replay (sampled small units recomputed from ops/l1_v3/reader.py records), fastq_replay (small fastq units via reader), render (bodies re-rendered twice = stored hash)."""
import os, sys, json, glob, random, time, math, collections, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
OUT, CHECK = sys.argv[1], sys.argv[2]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 20; SEED = int(sys.argv[4]) if len(sys.argv) > 4 else 20261112
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
sys.argv = [sys.argv[0], OUT]
import s1_tab as T
from ops.l1_v3 import reader
U = T.U; ubk = {u["key"]: u for u in U}
rng = random.Random(SEED)
res = dict(check=CHECK, n=N, seed=SEED)


def rid_of(u, ordinal):
    return f"{u['read_key']}:v2:{ordinal:012d}" if u["schema_version"].endswith("v2") else f"{u['read_key']}:{ordinal:012d}"


def mtx_window(args):
    key, pi, f, o0, cnt = args
    u = ubk[key]; pf = pq.ParquetFile(f)
    # direct: rows whose ordinal in [o0, o0+cnt)
    direct = []
    for g in range(pf.num_row_groups):
        t = pf.read_row_group(g, columns=["ordinal", "payload.row", "payload.col", "payload.value"], use_threads=False)
        o = t.column("ordinal").to_numpy(zero_copy_only=False)
        if o[-1] < o0 or o[0] >= o0 + cnt: continue
        p = t.column("payload").combine_chunks()
        for i in range(len(o)):
            if o0 <= o[i] < o0 + cnt: direct.append((int(o[i]), int(p.field("row")[i].as_py()), int(p.field("col")[i].as_py()), float(p.field("value")[i].as_py())))
    rids = [rid_of(u, o) for o, *_ in direct]
    via = []
    for rid, row, _, _ in reader.read_batch(rids, columns=["payload", "ordinal"], dataset="nas4-supplemental"):
        p = row["payload"]; via.append((int(row["ordinal"]), int(p["row"]), int(p["col"]), float(p["value"])))
    return dict(unit=key[:16], part=pi, ordinal_lo=o0, n=len(direct), equal=direct == via)


def mtx_indep(args):
    key, pi, f = args
    k16 = key[:16]; z = np.load(f"{OUT}/s1/mtx/{k16}/p{pi:05d}.npz"); pf = pq.ParquetFile(f)
    nr = int(z["meta"][5]); gpos = collections.Counter(); gsum = collections.defaultdict(float); cells = collections.Counter(); cnt = 0
    for g in range(pf.num_row_groups):
        t = pf.read_row_group(g, columns=["payload"], use_threads=False)
        for d in t.column("payload").to_pylist():
            cnt += 1; v = d["value"]
            if v > 0: gpos[d["row"]] += 1
            gsum[d["row"]] += v; cells[d["col"]] += 1
    ok_cnt = cnt == int(z["meta"][0])
    ok_pos = all(int(z["gpos"][r]) == c for r, c in gpos.items()) and int(z["gpos"].sum()) == sum(gpos.values())
    ok_sum = all(math.isclose(float(z["gsum"][r]), s, rel_tol=1e-9, abs_tol=1e-9) for r, s in gsum.items())
    lo = int(z["clo"][0]); cc = z["cc"]
    ok_cell = all(int(cc[c - lo]) == v for c, v in cells.items()) and int(cc.sum()) == cnt
    return dict(unit=k16, part=pi, rows=cnt, count_equal=ok_cnt, gene_nnz_equal=ok_pos, gene_sum_close=ok_sum, cell_counts_equal=ok_cell)


def reader_table(u, cols):
    """pyarrow table built from reader records of the whole unit (small units only)"""
    n = u["records"]; rids = [rid_of(u, o) for o in range(n)]
    rows = []
    for rid, row, _, _ in reader.read_batch(rids, columns=["ordinal", "payload", "raw_record"], dataset="nas4-supplemental"): rows.append(row)
    return rows


def tab_replay(u):
    rows = reader_table(u, None)
    def fake_tables(unit, cols=None):
        pl = [r["payload"] for r in rows]
        d = {"ordinal": [int(r["ordinal"]) for r in rows], "payload": pa.array(pl), "raw_record": [r.get("raw_record") for r in rows]}
        yield pa.table({k: v for k, v in d.items() if cols is None or k in cols})
    T.tables = fake_tables
    stored = json.load(open(f"{OUT}/s1/tab/{u['kind']}/{u['key'][:16]}.json"))
    new = T.FN[u["kind"]](u)
    new.update(key=u["key"], exp=u["exp"], kind=u["kind"], variant=u["variant"], records=u["records"], read_key=u["read_key"], alias_of=u["alias_of"])
    stored.pop("secs", None); new = json.loads(json.dumps(new, sort_keys=True)); stored = json.loads(json.dumps(stored, sort_keys=True))
    return dict(unit=u["key"][:16], kind=u["kind"], records=u["records"], equal=(new == stored))


def fastq_replay(u):
    rows = reader_table(u, None); bc = collections.Counter(); qs = 0; qn = 0; q30 = 0; lh = collections.Counter()
    for r in rows:
        p = r["payload"]; bc.update(p["sequence"]); lh[len(p["sequence"])] += 1
        for ch in p["quality"]:
            q = ord(ch) - 33; qs += q; qn += 1; q30 += q >= 30
    st = json.load(open(f"{OUT}/s1/fastq/{u['key'][:16]}.json"))
    ok = all(st["bases"][c] == bc.get(c, 0) for c in "ACGTN") and st["reads"] == len(rows) and st["length_hist"] == {str(k): v for k, v in sorted(lh.items())} and st["qual_total"] == qn and abs(st["q_mean"] - qs / qn) < 1e-9 and abs(st["q30_share"] - q30 / qn) < 1e-12
    return dict(unit=u["key"][:16], run=u["exp"], reads=len(rows), equal=bool(ok))


if __name__ == "__main__":
    t0 = time.time(); P = int(float(os.environ.get("RESOURCE_CPU_CORES", 8)))
    if CHECK == "mtx_reader":
        parts = []
        for u in U:
            if u["kind"] == "mtx":
                for pi, f in enumerate(sorted(glob.glob(u["read_output"] + "/records/part-*.parquet"))): parts.append((u["key"], pi, f))
        smp = rng.sample(parts, N); tasks = []
        for key, pi, f in smp:
            z = np.load(f"{OUT}/s1/mtx/{key[:16]}/p{pi:05d}.npz"); o0, o1 = int(z["meta"][8]), int(z["meta"][9])
            tasks.append((key, pi, f, rng.randint(o0, max(o0, o1 - 600)), 600))
        with mp.Pool(P) as pool: out = pool.map(mtx_window, tasks)
        res.update(windows=out, all_equal=all(o["equal"] for o in out), records_compared=sum(o["n"] for o in out), parts_population=len(parts))
    elif CHECK == "mtx_indep":
        parts = []
        for u in U:
            if u["kind"] == "mtx":
                for pi, f in enumerate(sorted(glob.glob(u["read_output"] + "/records/part-*.parquet"))):
                    if pq.ParquetFile(f).metadata.num_rows <= 4_000_000: parts.append((u["key"], pi, f))
        tasks = rng.sample(parts, N)
        with mp.Pool(P) as pool: out = pool.map(mtx_indep, tasks)
        res.update(parts=out, all_equal=all(o["count_equal"] and o["gene_nnz_equal"] and o["gene_sum_close"] and o["cell_counts_equal"] for o in out), rows_compared=sum(o["rows"] for o in out), population_parts_le_4M=len(parts))
    elif CHECK == "tab_replay":
        pop = [u for u in U if u["kind"] in T.FN and T.sel(u) and u["records"] <= 1500 and not (u["kind"] == "methods" and u["alias_of"]) and u["read_output"]]
        by = collections.defaultdict(list)
        for u in pop: by[u["kind"]].append(u)
        tasks = []
        for k in sorted(by): tasks += rng.sample(by[k], min(len(by[k]), max(1, N // len(by))))
        with mp.Pool(P) as pool: out = pool.map(tab_replay, tasks)
        res.update(units=out, all_equal=all(o["equal"] for o in out), records_replayed=sum(o["records"] for o in out), population={k: len(v) for k, v in by.items()})
    elif CHECK == "fastq_replay":
        pop = sorted([u for u in U if u["kind"] == "fastq" and u["records"] <= 25000], key=lambda u: u["key"]); tasks = rng.sample(pop, min(N, len(pop)))
        with mp.Pool(P) as pool: out = pool.map(fastq_replay, tasks)
        res.update(units=out, all_equal=all(o["equal"] for o in out), reads_replayed=sum(o["reads"] for o in out), population=len(pop))
    elif CHECK == "render":
        import aelib as A
        inp = A.Inputs(OUT); out = {}
        for part, ns in (("exp", "ae_exp"), ("gene", "ae_gene"), ("run", "sra_run")):
            t = pq.read_table(f"{OUT}/items/{part}/items.parquet", columns=["item_id", "anchor_value", "content_sha256", "body", "n_bytes"]).to_pydict()
            allok = all(A.sha(b) == h for b, h in zip(t["body"], t["content_sha256"])) and all(len(b.encode()) == n for b, n in zip(t["body"], t["n_bytes"]))
            out[part] = dict(items=len(t["item_id"]), body_hash_equals_content_sha256_for_all=bool(allok))
            idx = list(range(len(t["item_id"])))
            smp = sorted(rng.sample(idx, min(N if part != "run" else 10**9, len(idx))))
            if part == "exp": fn = lambda a: A.render_exp(a, inp.E[a], inp)[0]
            elif part == "gene":
                if "G" not in dir():
                    G, n_sc = A.build_gene_tables(inp)
                fn = lambda a: A.render_gene(a, G[a], n_sc, inp.sym)[0]
            else:
                by = collections.defaultdict(list)
                for pth in sorted(glob.glob(f"{OUT}/s1/fastq/*.json")):
                    j = json.load(open(pth)); by[j["run"]].append(j)
                fn = lambda a: A.render_run(a, by[a])[0]
            bad = 0
            for i in smp:
                a = t["anchor_value"][i]; b1 = fn(a); b2 = fn(a)
                if not (b1 == b2 and A.sha(b1) == t["content_sha256"][i]): bad += 1
            out[part].update(sampled=len(smp), mismatches=bad)
        res["parts"] = out; res["all_equal"] = all(v["mismatches"] == 0 and v["body_hash_equals_content_sha256_for_all"] for v in out.values())
    res["secs"] = round(time.time() - t0, 1)
    os.makedirs(f"{OUT}/checks", exist_ok=True); json.dump(res, open(f"{OUT}/checks/{CHECK}.json", "w"), indent=1, sort_keys=True)
    print(json.dumps({k: v for k, v in res.items() if k not in ("windows", "parts", "units")}, indent=1))
