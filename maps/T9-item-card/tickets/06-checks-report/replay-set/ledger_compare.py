#!/usr/bin/env python3
"""Re-read every row of ledger-sample.jsonl through the LIVE DEFAULT reader and compare as make_ledger_sample.py defines it.
usage: ledger_compare.py --out PREFIX [--workers N]    (no reader-ops, no catalog: L1_V3_CATALOG removed from the env, reader tree = the normal ops tree)
A_text_item rows (A text 150 + pmc-oa 20 = BINDING): sha256 of UTF-8( compose(fields)[span_start:span_end] ) with the call read_record(record_id, dataset=ds, columns=<recipe fields>) == ledger sha256.
Other rows (INFORMATIONAL): the item row is located by item_id in its item table and re-rendered by the builder replay code in replay_set.py (same code as the replay); ok = its sha equals the ledger sha256 (= the item table content_sha256)."""
import glob, json, multiprocessing as mp, os, sys, time, collections, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[1:]; OUT = a[a.index("--out") + 1]; NW = int(a[a.index("--workers") + 1]) if "--workers" in a else 6
sys.argv = ["replay_set.py", "--out", OUT, "--lines", "none", "--workers", "1"]       # replay_set parses its own argv at import; no --reader-ops / --catalog => live default
import replay_set as RS
import pyarrow.parquet as pq
reader, R, N3, TK = RS.reader, RS.R, RS.N3, RS.TK
H = os.path.dirname(os.path.abspath(__file__))
def find_row(files, item_col, item_id):
    for f in files:
        try: t = pq.read_table(f, columns=[item_col])
        except Exception: continue
        col = t[item_col].to_pylist()
        if item_id in col: return f, col.index(item_id)
    return None, None
def one(o):
    ds = o["dataset"]; base = dict(dataset=ds, item_id=o["item_id"], hash_of=o["hash_of"], want=o["sha256"])
    try: reader.clear_caches()
    except Exception: pass
    try:
        if o["hash_of"] == "A_text_item":
            sys.path.insert(0, TK + "/03-build-a-text"); import a_render as R_
            row = reader.read_record(o["record_id"], dataset=ds, columns=o["columns"])
            pay = row.get("payload") if isinstance(row.get("payload"), dict) else None
            vals = [(pay.get(c) if pay is not None else row.get(c)) for c in o["columns"]]
            g = hashlib.sha256(R_.compose(vals)[o["span"][0]:o["span"][1]].encode("utf-8")).hexdigest()
            return dict(base, ok=g == o["sha256"], got=g, err="" if g == o["sha256"] else "hash mismatch")
        if ds == "zinc20-2d":
            tid = int(o["tranche"].lstrip("t")); zid = o["item_id"].split(":", 1)[1]
            fs = sorted(glob.glob("%st9-09-zinc20-20261111/items/t%04d/p*.parquet" % (R, tid)))
            import pyarrow as pa
            tb = pa.concat_tables([pq.read_table(x, columns=["zinc_id"]) for x in fs]).column("zinc_id").to_pylist(); j = tb.index(zid)
            r = RS.replay_zinc((tid, [j]), None, "zinc")[0]
        else:
            if ds in ("uniprot-trembl", "uniprot-swiss-prot"):
                v1 = sorted(glob.glob(N3 + "prot-pack-s20261111/items/B/prot-pack-v1/*.parquet")); f, i = find_row(v1, "item_id", o["item_id"]); fn, seg = RS.replay_protein, "v1"
            elif ds == "pubchem-2d-sdf":
                f, i = find_row(sorted(glob.glob(N3 + "t9-05-cpd-20261111/items/build3/u*.parquet")), "item_id", o["item_id"]); fn, seg = RS.replay_compound, "build3"
            elif ds == "wwpdb-mmcif":
                f, i = find_row(sorted(glob.glob(R + "struct-pack-s20261111/items/B/struct-pack-v1/*.parquet")), "item_id", o["item_id"]); fn, seg = RS.replay_struct, "v1"
            else:
                f, i = find_row(sorted(glob.glob(R + "t9-07-gene-rna-20261111/items-main/B/rna-pack-v1/*.parquet")), "item_id", o["item_id"]); fn, seg = RS.replay_rna, "rna"
            if f is None: return dict(base, ok=False, got="", err="item_id not found in item table")
            r = fn(f, [i], seg)[0]
        # replay_* compares against the item table's own content_sha256 (== ledger sha256 by construction)
        return dict(base, ok=r["ok"], got=r["got_sha256"], err=r["error"])
    except Exception as e:
        return dict(base, ok=False, got="", err="%s(%s)" % (type(e).__name__, str(e)[:240]))
if __name__ == "__main__":
    t0 = time.time(); rows = [json.loads(l) for l in open(H + "/ledger-sample.jsonl")]
    with mp.get_context("fork").Pool(NW) as p: res = p.map(one, rows, chunksize=1)
    json.dump(dict(reader_module=reader.__file__, reader_CATALOG=reader.CATALOG, env_L1_V3_CATALOG=os.environ.get("L1_V3_CATALOG"), n=len(res), seconds=round(time.time() - t0, 1), results=res), open(OUT + ".json", "w"), indent=1)
    by = collections.defaultdict(lambda: [0, 0])
    for x in res: k = ("BINDING A-text" if x["hash_of"] == "A_text_item" else "informational") + "|" + x["dataset"]; by[k][0] += 1; by[k][1] += (not x["ok"])
    for k, v in sorted(by.items()): print(k, "n", v[0], "failed", v[1])
    print(reader.__file__, reader.CATALOG, flush=True); sys.stdout.flush(); os._exit(0)
