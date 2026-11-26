#!/usr/bin/env python3
"""write the (unit, record_id) list of ledger items per line/dataset as zstd parquet.
usage: extract_ids.py LINE OUT_DIR [--sample N --seed S]   LINE in A,pmc_oa,protein,compound,rna,struct,zinc,small
Columns: dataset, unit (item-table file stem, i.e. the L1 unit key prefix), record_id (the id to pass to reader.read_record), item_id.
--sample N: deterministic sample of N rows per dataset (stratified over item files, random.Random(seed)), otherwise all rows."""
import argparse, glob, os, random, sys
import pyarrow as pa, pyarrow.parquet as pq
ap = argparse.ArgumentParser(); ap.add_argument("line"); ap.add_argument("out"); ap.add_argument("--sample", type=int, default=0); ap.add_argument("--seed", type=int, default=910001); A = ap.parse_args()
R = "/nas/nas6/users/wzc/datasets/training-items-v1/"; N3 = "/nas/nas3/users/wzc/datasets/training-items-v1/"
def sets():
    if A.line == "A":
        for ds in ["pubmed", "biorxiv-abstracts-api-partial", "biorxiv-europe-pmc", "pes2o-v3", "pmc-common-pile", "finefineweb", "fineweb-edu-sample-10bt", "moltextnet", "source-ccf889fe6089", "uspto-rxn-interleaved"]:
            yield ds, sorted(glob.glob("%sa-20261111-r1/items/%s/*.parquet" % (R, ds))), ["l1_record_id", "item_id"], lambda t, f: (t["l1_record_id"].to_pylist(), t["item_id"].to_pylist())
    elif A.line == "pmc_oa":
        yield "pmc-oa-xml-txt-partial", sorted(glob.glob(R + "t9-09-pmc-oa-20261111/items/*.parquet")), ["l1_record_id", "item_id"], lambda t, f: (t["l1_record_id"].to_pylist(), t["item_id"].to_pylist())
    elif A.line == "protein":
        yield "uniprot", sorted(glob.glob(N3 + "prot-pack-s20261111/items/B/prot-pack-v*/*.parquet")), ["l1_key", "l1_ordinal", "item_id"], lambda t, f: (["%s:%012d" % (k, o) for k, o in zip(t["l1_key"].to_pylist(), t["l1_ordinal"].to_pylist())], t["item_id"].to_pylist())
    elif A.line == "rna":
        yield "nas4-supplemental", sorted(glob.glob(R + "t9-07-gene-rna-20261111/items-main/B/*/*.parquet")), ["l1_key", "l1_ordinal", "item_id"], lambda t, f: (["%s:%012d" % (k, o) for k, o in zip(t["l1_key"].to_pylist(), t["l1_ordinal"].to_pylist())], t["item_id"].to_pylist())
    elif A.line == "struct":
        yield "wwpdb-mmcif", sorted(glob.glob(R + "struct-pack-s20261111/items/B/struct-pack-v1/*.parquet")) + sorted(glob.glob(R + "struct-pack-s20261111/patch/items/B/*/*.parquet")), ["l1_record_id", "item_id"], lambda t, f: (t["l1_record_id"].to_pylist(), t["item_id"].to_pylist())
    elif A.line == "small":
        yield "small", sorted(glob.glob(R + "t9-11-small-20261111/items/B/small-mol-v1/*.parquet")) + sorted(glob.glob(R + "t9-11-small-20261111/patch/small-mol-qm9/items/**/*.parquet", recursive=True)), ["l1_key", "l1_ordinal", "item_id"], lambda t, f: (["%s:v2:%012d" % (k, o) for k, o in zip(t["l1_key"].to_pylist(), t["l1_ordinal"].to_pylist())], t["item_id"].to_pylist())
    elif A.line == "compound":
        yield "pubchem-2d-sdf", sorted(glob.glob(N3 + "t9-05-cpd-20261111/items/build3/u*.parquet")), ["l1_unit_id", "l1_unit_row", "item_id"], lambda t, f: (["unit:%s:%d" % (u, r) for u, r in zip(t["l1_unit_id"].to_pylist(), t["l1_unit_row"].to_pylist())], t["item_id"].to_pylist())
    elif A.line == "zinc":
        yield "zinc20-2d", sorted(glob.glob(R + "t9-09-zinc20-20261111/items/t*/p*.parquet")), ["anchor_value", "l1_unit_row", "zinc_id"], lambda t, f: (["tranche:%s:row:%d" % (f.split("/")[-2], r) for r in t["l1_unit_row"].to_pylist()], ["zinc:%s" % z for z in t["zinc_id"].to_pylist()])
os.makedirs(A.out, exist_ok=True)
def one(args):
    ds, files, cols, fn = args
    rng = random.Random("%s|%s|%d" % (A.line, ds, A.seed))
    tot = sum(pq.ParquetFile(f).metadata.num_rows for f in files); p = (A.sample / tot) if A.sample and tot > A.sample else 1.0
    sch = pa.schema([("dataset", pa.string()), ("unit", pa.string()), ("record_id", pa.string()), ("item_id", pa.string())]); n = 0
    path = os.path.join(A.out, "%s__%s.parquet" % (A.line, ds)); tmp = path + ".tmp"
    w = pq.ParquetWriter(tmp, sch, compression="zstd", compression_level=9)
    for f in files:
        t = pq.read_table(f, columns=cols)
        if t.num_rows == 0: continue
        rids, iids = fn(t, f); idx = range(len(rids)) if p >= 1.0 else sorted(rng.sample(range(len(rids)), max(0, round(len(rids) * p))))
        stem = os.path.basename(f)[:-8] if "/t" not in f else f.split("/")[-2]
        if p < 1.0: rids = [rids[i] for i in idx]; iids = [iids[i] for i in idx]
        w.write_table(pa.table({"dataset": [ds] * len(rids), "unit": [stem] * len(rids), "record_id": rids, "item_id": iids}, schema=sch)); n += len(rids)
    w.close(); os.replace(tmp, path)
    return ds, n, tot, os.path.getsize(path)
if __name__ == "__main__":
    import multiprocessing as mp
    jobs = list(sets())
    with mp.Pool(min(len(jobs), 12)) as pool:
        for ds, n, tot, sz in pool.imap_unordered(one, jobs):
            print(A.line, ds, "rows", n, "of", tot, "bytes", sz, flush=True)
