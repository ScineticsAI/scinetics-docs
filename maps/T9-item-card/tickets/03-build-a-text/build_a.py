#!/usr/bin/env python3
"""T9-03 builder: A-class (text) training items from L1 v2 units. Stores references and hashes only (no text copy).
usage: build_a.py --out DIR [--shard I --nshards N --workers W] [--datasets a,b] [--max-units K] [--max-rows R]
Shard/worker env: RESOURCE_SHARD_INDEX / RESOURCE_SHARD_COUNT / RESOURCE_CPU_CORES when flags absent.
Idempotent: a unit with stats/<ds>/<unit>.json present is skipped; files are written to .tmp then renamed (stats last)."""
import argparse, glob, hashlib, json, multiprocessing as mp, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import a_render as R
import pyarrow as pa, pyarrow.parquet as pq
pa.set_cpu_count(1); pa.set_io_thread_count(2)   # one core per worker; the executor binds CPU affinity

CAT = "/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/"
BUILD_ID, SEED = "a-20261111-r1", 20261111
RECIPE_SHA = hashlib.sha256(open(os.path.join(HERE, "a_render.py"), "rb").read()).hexdigest()

# dataset -> (source columns joined in order, anchor namespace and source column or None, license_id)
CFG = {
    "pubmed": (["title", "abstract"], ("pmid", "pmid"), "pubmed-nlm"),
    "biorxiv-abstracts-api-partial": (["title", "abstract_text"], ("doi", "doi"), "biorxiv-per-article"),
    "biorxiv-europe-pmc": (["title", "abstract_text"], ("doi", "doi"), "europepmc-biorxiv"),
    "pes2o-v3": (["text"], None, "pes2o-odc-by"),
    "pmc-common-pile": (["text"], None, "pmc-common-pile-cc"),
    "finefineweb": (["text"], None, "finefineweb-odc-by"),
    "fineweb-edu-sample-10bt": (["text"], None, "fineweb-edu-odc-by"),
    "moltextnet": (["text"], None, "moltextnet-src"),
    "source-ccf889fe6089": (["question", "answer"], None, "megascience-cc-by-nc-sa"),
    "uspto-rxn-interleaved": (["text"], None, "uspto-rxn-interleaved-src"),
}
WHOLE_SKIP = {"pmc-oa-xml-txt-partial": "out_of_recipe"}  # source XML/txt fragments, not articles

SCHEMA = pa.schema([
    ("item_id", pa.string()), ("logical_id", pa.string()), ("item_type", pa.string()),
    ("anchor_ns", pa.string()), ("anchor_value", pa.string()), ("chunk_idx", pa.int32()), ("n_chunks", pa.int32()),
    ("provenance", pa.string()), ("recipe_id", pa.string()), ("recipe_version", pa.int32()), ("recipe_code_sha256", pa.string()),
    ("content_sha256", pa.string()), ("n_chars", pa.int32()), ("n_bytes", pa.int32()),
    ("evidence_best", pa.int8()), ("evidence_worst", pa.int8()), ("license_id", pa.string()), ("split", pa.string()),
    ("exposure_group", pa.string()), ("parent_ids", pa.string()), ("build_id", pa.string()), ("build_seed", pa.int32()),
    ("l1_dataset", pa.string()), ("l1_record_id", pa.string()), ("l1_part", pa.int16()), ("l1_row", pa.int32()),
    ("span_start", pa.int32()), ("span_end", pa.int32()),
])
COV_SCHEMA = pa.schema([("l1_dataset", pa.string()), ("unit_id", pa.string()), ("l1_part", pa.int16()),
                        ("row_lo", pa.int32()), ("row_hi", pa.int32()), ("disposition", pa.string()),
                        ("item_count", pa.int64()), ("reason", pa.string())])


def is_dup(ds, row):
    uri = row["source_uri"]
    if ds == "pubmed" and uri.endswith(".xml.gz"): return True
    if ds == "pmc-common-pile" and "unpacked" in uri: return True
    return False


def list_units(datasets):
    units = []
    for ds in datasets:
        t = pq.read_table(CAT + ds + ".parquet").to_pylist()
        for r in t:
            reason = WHOLE_SKIP.get(ds) or ("alias_of_canonical" if is_dup(ds, r) else None)
            units.append(dict(ds=ds, key=r["key"], output=r["output"], records=int(r["records"]), skip=reason))
    # catalog rows that share one packed output directory are one unit (their `records` add up to its rows)
    merged, byout = [], {}
    for u in sorted(units, key=lambda u: (u["ds"], u["key"])):
        if not u["skip"] and (u["ds"], u["output"]) in byout:
            byout[(u["ds"], u["output"])]["records"] += u["records"]; byout[(u["ds"], u["output"])]["merged_keys"] += 1
            continue
        u["merged_keys"] = 1; merged.append(u)
        if not u["skip"]: byout[(u["ds"], u["output"])] = u
    merged.sort(key=lambda u: (u["ds"], u["key"]))
    return merged


def assign(units, nsh):
    load = [0] * nsh
    out = [[] for _ in range(nsh)]
    for u in sorted(units, key=lambda u: (-u["records"], u["ds"], u["key"])):
        i = min(range(nsh), key=lambda k: (load[k], k))
        out[i].append(u); load[i] += max(u["records"], 1)
    return out


def rle(reasons):
    """reasons: list of None|str per row -> [(lo, hi_exclusive, reason)] runs"""
    runs, lo = [], 0
    for i in range(1, len(reasons) + 1):
        if i == len(reasons) or reasons[i] != reasons[lo]:
            runs.append((lo, i, reasons[lo])); lo = i
    return runs


def atomic_write(path, table):
    tmp = path + ".tmp%d" % os.getpid()
    pq.write_table(table, tmp, compression="zstd", compression_level=3, row_group_size=65536)
    os.replace(tmp, path)


def process_unit(args):
    u, out, max_rows = args
    ds, key = u["ds"], u["key"][:16]
    sdir = f"{out}/stats/{ds}"; sp = f"{sdir}/{key}.json"
    if os.path.exists(sp): return json.load(open(sp))
    for d in ("items", "coverage", "stats"): os.makedirs(f"{out}/{d}/{ds}", exist_ok=True)
    t0 = time.time()
    st = dict(dataset=ds, unit=u["key"], unit_short=key, catalog_records=u["records"], l1_output=u["output"])
    cov = []
    if u["skip"]:
        cov.append((ds, key, 0, 0, u["records"], "excluded", 0, u["skip"]))
        st.update(rows=u["records"], items=0, excluded=u["skip"], chars=0, bytes=0, l1_bytes=0, secs=time.time() - t0)
        atomic_write(f"{out}/coverage/{ds}/{key}.parquet", pa.Table.from_pylist([dict(zip(COV_SCHEMA.names, c)) for c in cov], COV_SCHEMA))
        json.dump(st, open(sp + ".tmp", "w")); os.replace(sp + ".tmp", sp); return st
    fields, anchor, lic = CFG[ds]
    files = sorted(glob.glob(u["output"] + "/records/*.parquet"))
    cols = {k: [] for k in SCHEMA.names}
    rows = chars = nbytes = l1b = 0
    reasons_all = []
    n_item_rec = 0
    for part, f in enumerate(files):
        l1b += os.path.getsize(f)
        pf = pq.ParquetFile(f)
        names = pf.schema_arrow.names
        pay = "payload" in names
        want = list(fields) + ([anchor[1]] if anchor and anchor[1] not in fields else [])
        have = {x.name for x in pf.schema_arrow.field("payload").type} if pay else set(names)
        if any(c not in have for c in fields):   # record kind without the registered text field (e.g. API response pages)
            nrow = pf.metadata.num_rows
            rows += nrow
            cov.append((ds, key, part, 0, nrow, "excluded", 0, "empty_text"))
            continue
        rd = ["record_id"] + [("payload." + c if pay else c) for c in want]
        row0 = 0
        reasons = []
        for g in range(pf.metadata.num_row_groups):
            t = pf.read_row_group(g, columns=rd, use_threads=False)
            rid = t.column("record_id").to_pylist()
            if pay:
                p = t.column("payload").combine_chunks()
                colv = {c: p.field(c).to_pylist() for c in want}
            else:
                colv = {c: t.column(c).to_pylist() for c in want}
            for i, r in enumerate(rid):
                rows += 1
                text = R.compose([colv[c][i] for c in fields])
                if not text.strip():
                    reasons.append("empty_text"); continue
                if len(text) < R.MIN_CHARS:
                    reasons.append("lt_64_chars"); continue
                reasons.append(None); n_item_rec += 1
                if anchor and colv[anchor[1]][i] not in (None, ""):
                    ans, av = anchor[0], str(colv[anchor[1]][i]).strip()
                else:
                    ans, av = "l1", r
                spl = R.split_of(ans, av)
                spans = R.chunk_spans(text)
                nch = len(spans)
                par = "" if ans == "l1" else f"{ans}:{av}"
                for ci, (a, b) in enumerate(spans):
                    seg = text[a:b].encode("utf-8")
                    iid = f"A:{ds}:{r}#{ci}"
                    chars += b - a; nbytes += len(seg)
                    for k, v in (("item_id", iid), ("logical_id", iid), ("item_type", "A"), ("anchor_ns", ans), ("anchor_value", av),
                                 ("chunk_idx", ci), ("n_chunks", nch), ("provenance", "verbatim_ref"), ("recipe_id", "A-doc"),
                                 ("recipe_version", 1), ("recipe_code_sha256", RECIPE_SHA), ("content_sha256", hashlib.sha256(seg).hexdigest()),
                                 ("n_chars", b - a), ("n_bytes", len(seg)), ("evidence_best", 2), ("evidence_worst", 2), ("license_id", lic),
                                 ("split", spl), ("exposure_group", f"doc:{ds}:{r}"), ("parent_ids", par), ("build_id", BUILD_ID),
                                 ("build_seed", SEED), ("l1_dataset", ds), ("l1_record_id", r), ("l1_part", part), ("l1_row", row0 + i),
                                 ("span_start", a), ("span_end", b)):
                        cols[k].append(v)
            row0 += t.num_rows
            if max_rows and rows >= max_rows: break
        for lo, hi, rs in rle(reasons):
            cov.append((ds, key, part, lo, hi, "item" if rs is None else "excluded", 0, rs))
        # item_count per run filled below
        if max_rows and rows >= max_rows: break
    # item counts per run (records referenced = rows in item runs)
    cov = [(c[0], c[1], c[2], c[3], c[4], c[5], (c[4] - c[3]) if c[5] == "item" else 0, c[7]) for c in cov]
    tbl = pa.Table.from_pydict(cols, SCHEMA)
    if tbl.num_rows: tbl = tbl.sort_by("item_id")
    atomic_write(f"{out}/items/{ds}/{key}.parquet", tbl)
    atomic_write(f"{out}/coverage/{ds}/{key}.parquet", pa.Table.from_pylist([dict(zip(COV_SCHEMA.names, c)) for c in cov], COV_SCHEMA))
    reasons_ct = {}
    for c in cov:
        if c[5] == "excluded": reasons_ct[c[7]] = reasons_ct.get(c[7], 0) + c[4] - c[3]
    st.update(rows=rows, parts=len(files), item_records=n_item_rec, items=tbl.num_rows, chars=chars, bytes=nbytes, l1_bytes=l1b,
              excluded_by_reason=reasons_ct, secs=round(time.time() - t0, 3), max_rows=max_rows or None, recipe_code_sha256=RECIPE_SHA)
    json.dump(st, open(sp + ".tmp", "w")); os.replace(sp + ".tmp", sp)
    return st


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--shard", type=int, default=int(os.environ.get("RESOURCE_SHARD_INDEX", 0)))
    ap.add_argument("--nshards", type=int, default=int(os.environ.get("RESOURCE_SHARD_COUNT", 1)))
    ap.add_argument("--workers", type=int, default=int(float(os.environ.get("RESOURCE_CPU_CORES", 4))))
    ap.add_argument("--datasets", default=",".join(list(CFG) + list(WHOLE_SKIP)))
    ap.add_argument("--max-units", type=int, default=0)
    ap.add_argument("--max-rows", type=int, default=0)
    a = ap.parse_args()
    units = list_units(a.datasets.split(","))
    if a.max_units: units = [u for u in units if not u["skip"]][: a.max_units] if a.max_units else units
    mine = assign(units, a.nshards)[a.shard]
    mine.sort(key=lambda u: -u["records"])
    os.makedirs(a.out, exist_ok=True)
    rd = os.environ.get("RESOURCE_RUN_DIR")
    t0 = time.time(); done = recs = items = 0
    print(f"shard {a.shard}/{a.nshards}: {len(mine)} units, {sum(u['records'] for u in mine):,} catalog records, workers {a.workers}", flush=True)
    with mp.Pool(a.workers) as pool:
        for st in pool.imap_unordered(process_unit, [(u, a.out, a.max_rows) for u in mine]):
            done += 1; recs += st["rows"]; items += st["items"]
            if done % 10 == 0 or done == len(mine):
                el = time.time() - t0
                print(f"{done}/{len(mine)} units rows {recs:,} items {items:,} {recs/el:,.0f} rec/s", flush=True)
                if rd:
                    json.dump(dict(at=time.time(), completed=done, accepted=items, queue_remaining=len(mine) - done, throughput=recs / el,
                                   unit="records_per_second"), open(rd + "/metrics.json", "w"))
    print("DONE", a.shard, done, recs, items, round(time.time() - t0, 1), flush=True)


if __name__ == "__main__":
    main()
