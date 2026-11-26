"""T9-19 step 0: RANDOM row sample of protein-epistasis (replaces the T9-18 first-row-group sample, which was biased).
Population = all records of the csv/tsv units (records > 1) of the v2 catalog; N global positions drawn uniformly without replacement (seed 20261112),
each mapped to (unit, part, row group, row) via parquet metadata; only the needed row groups are read. Writes results/epi_random_sample.json.
Row bytes basis = T9-18's: JSON bytes of the row fields with strings longer than 120 characters dropped (sequences, DNA)."""
import json, os, sys, random, collections, bisect
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t919 as T
N = int(sys.argv[1]) if len(sys.argv) > 1 else 6000
cat = [r for r in T.catalog("protein-epistasis") if int(r["records"]) > 1 and r["source_uri"].rsplit(".", 1)[-1] in ("csv", "tsv") and os.path.exists(r["output"])]
cat.sort(key=lambda r: r["source_uri"])
cum = []; tot = 0
for r in cat:
    tot += int(r["records"]); cum.append(tot)
rng = random.Random(T.SEED); pos = sorted(rng.sample(range(tot), N))
byunit = collections.defaultdict(list)
for g in pos:
    u = bisect.bisect_right(cum, g); lo = cum[u - 1] if u else 0
    byunit[u].append(g - lo)
rows = []; unread = 0
for u, offs in byunit.items():
    fs = T.part_files(cat[u]["output"]); pfs = [pq.ParquetFile(f) for f in fs]
    # (part, rg, start) table
    tab = []; a = 0
    for pi, pf in enumerate(pfs):
        for g in range(pf.num_row_groups):
            n = pf.metadata.row_group(g).num_rows; tab.append((a, a + n, pi, g)); a += n
    starts = [t[0] for t in tab]
    need = collections.defaultdict(list)
    for o in offs:
        k = bisect.bisect_right(starts, o) - 1
        if o >= tab[k][1]: unread += 1; continue
        need[k].append(o - tab[k][0])
    for k, ro in need.items():
        _, _, pi, g = tab[k]
        t = pfs[pi].read_row_group(g, columns=["payload"]).column("payload").to_pylist()
        for r in ro: rows.append((cat[u]["source_uri"].split("megascale/")[-1], t[r]))
def trimmed(f):
    return {k: v for k, v in f.items() if not (isinstance(v, str) and len(v) > 120)}
fam = collections.defaultdict(lambda: [0, 0, 0, 0]); allb = []; seqrows = 0
for src, p in rows:
    f = T.fields_of(p)
    b = len(json.dumps(trimmed(f), ensure_ascii=False, separators=(",", ":")).encode())
    allb.append(b)
    top = src.split("/")[0] + "|" + src.rsplit("/", 1)[-1][:40]
    s = fam[top]; s[0] += 1; s[1] += b; s[2] += 1 if any(isinstance(v, str) and len(v) > 120 for v in f.values()) else 0
    seqrows += 1 if any(isinstance(v, str) and len(v) > 120 for v in f.values()) else 0
import statistics
res = dict(population_records_csv_tsv_units=tot, units=len(cat), requested=N, read=len(rows), unread=unread, seed=T.SEED,
           mean_row_bytes=statistics.mean(allb), sd=statistics.pstdev(allb), se=statistics.pstdev(allb) / len(allb) ** 0.5,
           rows_with_long_string=seqrows, per_unit={k: dict(n=v[0], mean_bytes=v[1] / v[0], rows_with_long_string=v[2]) for k, v in sorted(fam.items())})
T.write_json(res, os.path.dirname(os.path.abspath(__file__)) + "/../results/epi_random_sample.json")
print(json.dumps({k: v for k, v in res.items() if k != "per_unit"}, indent=1)); print(len(res["per_unit"]), "unit keys")
