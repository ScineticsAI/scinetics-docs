"""T9-12 stage 2b: gene symbol dictionary from the (Gene ID, Gene Name) columns of the analytics units (chosen variants). Per gene the most frequent name (ties: smaller string);
names that are empty, 'NA' or equal to the gene id are ignored. -> OUT/s2/symbols.parquet (gene, name, n_units, n_names)."""
import os, sys, json, time, collections, multiprocessing as mp
import pyarrow as pa, pyarrow.parquet as pq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT = sys.argv[1]
import s1_tab as T
def work(u):
    c = collections.Counter()
    for t in T.tables(u, ["payload"]):
        p = T.unwrap(t.column("payload").combine_chunks()); nm = [f.name for f in p.type]
        gc = "Gene ID" if "Gene ID" in nm else nm[0]
        if "Gene Name" not in nm: return u["key"], c
        for g, n in zip(p.field(gc).to_pylist(), p.field("Gene Name").to_pylist()):
            if g and n and n != "NA" and n != g: c[(g, n)] += 1
    return u["key"], c
if __name__ == "__main__":
    us = sorted([u for u in T.U if u["kind"] == "analytics" and u["key"] in T.CHOSEN_AN], key=lambda u: u["key"])
    P = int(float(os.environ.get("RESOURCE_CPU_CORES", 4))); t0 = time.time(); tot = collections.Counter(); units = collections.defaultdict(set)
    with mp.Pool(P) as pool:
        for k, c in pool.imap_unordered(work, us, chunksize=4):
            tot.update(c)
            for (g, n) in c: units[(g, n)].add(k)
    best = {}
    for (g, n), v in tot.items():
        cur = best.get(g)
        if cur is None or (-v, n) < (-cur[1], cur[0]): best[g] = (n, v)
    genes = sorted(best)
    nn = collections.Counter(g for (g, n) in tot)
    tb = pa.table(dict(gene=genes, name=[best[g][0] for g in genes], n_rows=[best[g][1] for g in genes], n_names=[nn[g] for g in genes]))
    os.makedirs(f"{OUT}/s2", exist_ok=True); tmp = f"{OUT}/s2/symbols.parquet.tmp"; pq.write_table(tb, tmp); os.replace(tmp, f"{OUT}/s2/symbols.parquet")
    print("DONE genes", len(genes), "units", len(us), "secs", round(time.time() - t0, 1), flush=True)
