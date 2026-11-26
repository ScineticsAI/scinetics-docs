#!/usr/bin/env python3
"""T9-08 builder. One L1 unit of wwpdb-mmcif -> items / facets / seqkeys / coverage runs / screen events / stats (parquet, temp+rename).
usage: build_struct.py --out DIR --seed S --build-id ID [--recipe-version 1] [--screen] [--limit-units N] [--only-units f.txt] [--hits hits.json (patch mode)] [--procs W]
Sharding: RESOURCE_SHARD_INDEX/COUNT (units sorted by unit_id, unit i -> shard i % COUNT), workers RESOURCE_CPU_CORES (or --procs).
Idempotent: a unit whose output exists is skipped (judged by output file), unless --fresh (then outputs are written under the given --out only)."""
import os, sys
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable, "-s"] + sys.argv)
import argparse, collections, glob, hashlib, json, multiprocessing as mp, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
pa.set_cpu_count(1)
import structlib as S

CAT = "/nas/nas3/users/wzc/datasets/_catalog-v3-draft/units.parquet"
DATASET = "wwpdb-mmcif"
MAIN_COLS = ["record_id", "record_kind", "entry_record_id", "fragment_index", "pdb_id", "method", "resolution_text", "deposit_date", "release_date",
             "n_atoms", "chains", "coord_decimals", "src_entities", "src_parse_error"]
CODE_SHA = hashlib.sha256(open(os.path.join(HERE, "structlib.py"), "rb").read()).hexdigest()
REG = os.path.join(HERE, "..", "item-license-registry.json")


def list_units():
    t = pq.read_table(CAT, columns=["unit_id", "dataset", "v3_unit", "records", "bytes"]).to_pylist()
    return sorted([r for r in t if r["dataset"] == DATASET], key=lambda r: r["unit_id"])


def read_atoms_by_record(v3):
    """-> {record_id: [filtered arrow tables]} in file order"""
    out = collections.OrderedDict()
    for f in sorted(glob.glob(v3 + "/atoms/part-*.parquet")):
        pf = pq.ParquetFile(f)
        for g in range(pf.metadata.num_row_groups):
            t = S.filter_atoms(pf.read_row_group(g, columns=S.ATOM_COLS))
            if t.num_rows == 0:
                continue
            rid = t["record_id"].to_pylist()
            i = 0
            n = len(rid)
            while i < n:
                j = i
                while j < n and rid[j] == rid[i]:
                    j += 1
                out.setdefault(rid[i], []).append(t.slice(i, j - i))
                i = j
    return out


def atoms_dict(tabs):
    if not tabs:
        return {c: [] for c in S.ATOM_COLS}
    t = pa.concat_tables(tabs) if len(tabs) > 1 else tabs[0]
    d = {c: (t[c].cast(pa.string()) if str(t[c].type).startswith("dictionary") else t[c]).to_pylist() for c in S.ATOM_COLS}
    return d


def sha(b):
    return hashlib.sha256(b).hexdigest()


def build_item(main, text, atoms, seed, recipe_version=1, reg_id=S.LICENSE_ID, drop=frozenset()):
    """returns dict(item=..., facets=[...], seqkeys=[...], body=str)"""
    pdb = main["pdb_id"].upper()
    item_id = "B:pdb:" + pdb
    cif = S.parse(text)
    cands = S.make_candidates(main, cif, pdb)
    final, totals, kept, trunc = S.select(cands, seed, item_id)
    cs = S.coord_sections(main, atoms)
    ck = {"model": cs["model"], "total_polymer": len(cs["coord_polymer"]), "total_ligand": len(cs["coord_ligand"])}
    for k in ("coord_polymer", "coord_ligand"):
        ck[k] = S.cap_lines(cs[k], S.COORD_CAP[k])
        totals[k] = 1 if cs[k] else 0
        kept[k] = 1 if ck[k] else 0
        if len(ck[k]) < len(cs[k]):
            trunc = True
    v2 = recipe_version == 2
    body = S.render(main, cif, pdb, final, ck, withhold_seq_coord=v2, drop=drop)
    bb = body.encode("utf-8")
    totals["core"] = kept["core"] = 1
    facets, seqkeys = [], []
    idx = 0
    withheld = 0
    for c in final:
        held = v2 and (c["kind"] == "seq" or S.line_sha(c["text"]) in drop)
        if held:
            withheld += 1
        txt = c["text"]
        facets.append(dict(item_id=item_id, facet_idx=idx, facet_kind=c["kind"], facet_key=c["key"], l1_dataset=DATASET, l1_record_id=main["record_id"],
                           render_key=c["render_key"], evidence_level=c["evidence"], license_id=reg_id,
                           state="withheld_protected" if held else "rendered",
                           fragment_sha256=None if held else sha(txt.encode()), n_total=None, n_kept=None,
                           uniprot_acc=c.get("uniprot"), pmid=c.get("pmid"), comp_id=c.get("comp")))
        idx += 1
        if c["kind"] == "seq":
            seqkeys.append(dict(item_id=item_id, pdb=pdb, entity_id=c["key"], poly_type=c["poly_type"], n_res=len(c["seq"]),
                                line_sha256=sha(c["line_for_hash"].encode()),
                                norm_sha256=sha(c["seq"].upper().replace("U", "T").encode())))
    for k in ("coord_polymer", "coord_ligand"):
        if kept[k]:
            held = v2
            if held:
                withheld += 1
            facets.append(dict(item_id=item_id, facet_idx=idx, facet_kind=k, facet_key=k, l1_dataset=DATASET, l1_record_id=main["record_id"],
                               render_key=k, evidence_level=1, license_id=reg_id, state="withheld_protected" if held else "rendered",
                               fragment_sha256=None if held else sha(("\n".join(ck[k]) + "\n").encode()),
                               n_total=ck["total_polymer" if k == "coord_polymer" else "total_ligand"], n_kept=len(ck[k]),
                               uniprot_acc=None, pmid=None, comp_id=None))
            idx += 1
    if v2:
        kept = dict(kept)
        for k in ("seq", "coord_polymer", "coord_ligand"):
            kept[k] = 0
    withheld += sum(1 for l in S.header_lines(main, cif, pdb) if S.line_sha(l) in drop)
    ev = [f["evidence_level"] for f in facets if f["state"] == "rendered"] + [2]
    bucket = S.split_bucket("pdb", pdb)
    split = "test" if bucket < 50 else ("dev" if bucket < 100 else "train")
    item = dict(item_id=item_id, logical_id=item_id, item_type="B", anchor_ns="pdb", anchor_value=pdb, chunk_idx=None, n_chunks=None,
                provenance="rendered", recipe_id=S.RECIPE_ID, recipe_version=recipe_version, recipe_code_sha256=CODE_SHA,
                content_sha256=sha(bb), n_chars=len(body), n_bytes=len(bb),
                facets_total_by_kind=json.dumps(totals, sort_keys=True), facets_kept_by_kind=json.dumps(kept, sort_keys=True),
                facets_truncated=bool(trunc), withheld_protected=withheld, withheld_license=0,
                evidence_best=min(ev), evidence_worst=max(ev), license_id=reg_id, license_ids=[reg_id], split=split,
                exposure_group="ent:pdb:" + pdb, parent_ids=["pdb:" + pdb], build_id=None, build_seed=seed,
                license_verdict="ALLOW", license_mode="item-registry:desk-approved-licence-text-not-verified",
                l1_unit_id=None, l1_unit_row=None, n_facets=sum(kept.values()),
                l1_record_id=main["record_id"], n_fragments=0,
                drop_line_sha256_json=json.dumps(sorted(drop)), coord_lines_total=ck["total_polymer"] + ck["total_ligand"],
                coord_lines_kept=(0 if v2 else len(ck["coord_polymer"]) + len(ck["coord_ligand"])),
                n_atoms=main.get("n_atoms"), method=main.get("method"), bucket=bucket)
    return dict(item=item, facets=facets, seqkeys=seqkeys, body=body)


I32, I64, STR, BOOL = pa.int32(), pa.int64(), pa.string(), pa.bool_()
ITEM_SCHEMA = pa.schema([(n, t) for n, t in [
    ("item_id", STR), ("logical_id", STR), ("item_type", STR), ("anchor_ns", STR), ("anchor_value", STR), ("chunk_idx", I32), ("n_chunks", I32),
    ("provenance", STR), ("recipe_id", STR), ("recipe_version", I32), ("recipe_code_sha256", STR), ("content_sha256", STR), ("n_chars", I64), ("n_bytes", I64),
    ("facets_total_by_kind", STR), ("facets_kept_by_kind", STR), ("facets_truncated", BOOL), ("withheld_protected", I32), ("withheld_license", I32),
    ("evidence_best", I32), ("evidence_worst", I32), ("license_id", STR), ("license_ids", pa.list_(STR)), ("split", STR), ("exposure_group", STR),
    ("parent_ids", pa.list_(STR)), ("build_id", STR), ("build_seed", I64), ("license_verdict", STR), ("license_mode", STR), ("l1_unit_id", STR),
    ("l1_unit_row", I32), ("n_facets", I32), ("l1_record_id", STR), ("n_fragments", I32), ("drop_line_sha256_json", STR), ("coord_lines_total", I32),
    ("coord_lines_kept", I32), ("n_atoms", I64), ("method", STR), ("bucket", I32)]])
FACET_SCHEMA = pa.schema([(n, t) for n, t in [
    ("item_id", STR), ("facet_idx", I32), ("facet_kind", STR), ("facet_key", STR), ("l1_dataset", STR), ("l1_record_id", STR), ("render_key", STR),
    ("evidence_level", I32), ("license_id", STR), ("state", STR), ("fragment_sha256", STR), ("n_total", I32), ("n_kept", I32),
    ("uniprot_acc", STR), ("pmid", STR), ("comp_id", STR)]])


def atomic_write(table, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp%d" % os.getpid()
    pq.write_table(table, tmp, compression="zstd")
    os.replace(tmp, path)


_SC = None
_TK = None


def tokenizer(path):
    global _TK
    if _TK is None:
        os.environ["TOKENIZERS_PARALLELISM"] = "false"
        from tokenizers import Tokenizer
        _TK = Tokenizer.from_file(path)
    return _TK


def screener():
    global _SC
    if _SC is None:
        from ops.pool_mvp_v1 import screen_v1 as SV
        _SC = SV.Screener(SV.B + "/screen-v1")
    return _SC


def unit_job(args):
    u, o = args
    uid = u["unit_id"]
    out = o["out"]
    stats_path = "%s/stats/%s.json" % (out, uid)
    if os.path.exists(stats_path):
        return json.load(open(stats_path))
    t0 = time.time()
    v3 = u["v3_unit"]
    mc = [c for c in MAIN_COLS]
    rows = []
    for f in sorted(glob.glob(v3 + "/records/part-*.parquet")):
        rows += pq.read_table(f, columns=mc).to_pylist()
    texts = []
    for f in sorted(glob.glob(v3 + "/text/part-*.parquet")):
        texts += pq.read_table(f, columns=["src_rest_text"])["src_rest_text"].to_pylist()
    assert len(rows) == len(texts) == u["records"], (uid, len(rows), len(texts), u["records"])
    only = o.get("hits_set")
    atoms = read_atoms_by_record(v3) if (only is None or any(("B:pdb:" + (r["pdb_id"] or "").upper()) in only for r in rows)) else {}
    items, facets, seqk, events, toks = [], [], [], [], []
    cov = []                    # (row, disposition, reason/detail)
    st = collections.Counter()
    pdb_prot = None
    if o.get("screen"):
        sc = screener()
        pdb_prot = sc.pdb
    entry_of = {}               # entry record_id -> item row index
    for r_i, (m, tx) in enumerate(zip(rows, texts)):
        fi = m["fragment_index"]
        if fi is not None and fi > 0:
            cov.append((r_i, "fragment", m["entry_record_id"]))
            entry_of.setdefault(m["entry_record_id"], 0)
            entry_of[m["entry_record_id"]] += 1
            st["fragment_continuation"] += 1
            continue
        if m["src_parse_error"] or not m["pdb_id"] or m["src_entities"] is None:
            cov.append((r_i, "excluded", "missing_core"))
            st["missing_core"] += 1
            continue
        pdb = m["pdb_id"].upper()
        if only is not None and ("B:pdb:" + pdb) not in only:
            continue
        ad = atoms_dict(atoms.get(m["record_id"]))
        b = build_item(m, tx, ad, o["seed"], o["recipe_version"])
        if o["recipe_version"] == 2 and o.get("screen"):
            drop = set()
            for _ in range(3):             # text13 exact hit that survives the removal of seq/coordinates: find the line(s) whose removal clears it
                r13 = sc.text(b["body"])
                if r13 is None or r13[0] != "HIT_EXACT":
                    break
                lines = [l for l in b["body"].split("\n") if l and S.line_sha(l) not in drop]
                for l in lines:
                    if sc.text("\n".join(x for x in b["body"].split("\n") if x != l))[0] != "HIT_EXACT":
                        drop.add(S.line_sha(l)); break
                else:
                    break
                b = build_item(m, tx, ad, o["seed"], 2, drop=frozenset(drop))
        it = b["item"]
        it["build_id"] = o["build_id"]; it["l1_unit_id"] = uid; it["l1_unit_row"] = r_i
        items.append(it); facets += b["facets"]; seqk += b["seqkeys"]
        cov.append((r_i, "item", it["item_id"]))
        if o.get("tokens"):
            toks.append(dict(item_id=it["item_id"], n_tokens=len(tokenizer(o["tokens"]).encode(b["body"]).ids)))
        st["items"] += 1
        st["bytes"] += it["n_bytes"]
        if it["facets_truncated"]:
            st["truncated"] += 1
        if o.get("screen"):
            body = b["body"]
            if pdb.lower() in pdb_prot:
                events.append(dict(item_id=it["item_id"], split=it["split"], channel="pdb_id_own", result="HIT_EXACT", evidence="pdb_id " + pdb.lower()))
            for ch, res, ev in sc.screen_body(body):
                st["screen:%s:%s" % (ch, res)] += 1
                if res != "PASS_SCOPED":
                    events.append(dict(item_id=it["item_id"], split=it["split"], channel=ch, result=res, evidence=str(ev)[:300]))
    for it in items:
        it["n_fragments"] = entry_of.get(it["l1_record_id"], 0)
    sub = o["sub"]
    if items:
        atomic_write(pa.Table.from_pylist(items, schema=ITEM_SCHEMA), "%s/items/B/%s/%s.parquet" % (out, sub, uid))
        atomic_write(pa.Table.from_pylist(facets, schema=FACET_SCHEMA), "%s/facets/B/%s/%s.parquet" % (out, sub, uid))
        atomic_write(pa.Table.from_pylist(seqk, schema=pa.schema([("item_id", pa.string()), ("pdb", pa.string()), ("entity_id", pa.string()), ("poly_type", pa.string()),
                                                                  ("n_res", pa.int32()), ("line_sha256", pa.string()), ("norm_sha256", pa.string())])), "%s/seqkeys/%s.parquet" % (out, uid))
    if toks:
        atomic_write(pa.Table.from_pylist(toks, schema=pa.schema([("item_id", STR), ("n_tokens", I32)])), "%s/tokens/%s/%s.parquet" % (out, sub, uid))
    if o.get("screen"):
        atomic_write(pa.Table.from_pylist(events, schema=pa.schema([("item_id", pa.string()), ("split", pa.string()), ("channel", pa.string()), ("result", pa.string()), ("evidence", pa.string())])),
                     "%s/screen/%s.parquet" % (out, uid))
    # coverage runs (row ranges with same disposition/reason); item rows are individual (item_count 1)
    runs = []
    for r_i, d, x in cov:
        key = (d, x if d != "item" else "")
        if runs and runs[-1]["disposition"] == key[0] and runs[-1]["detail"] == key[1] and runs[-1]["row_hi"] == r_i - 1 and d != "fragment":
            runs[-1]["row_hi"] = r_i; runs[-1]["item_count"] += 1 if d == "item" else 0
        else:
            runs.append(dict(l1_dataset=DATASET, unit_id=uid, row_lo=r_i, row_hi=r_i, disposition=d, detail=key[1], item_count=1 if d == "item" else 0))
    if not only:
        atomic_write(pa.Table.from_pylist(runs, schema=pa.schema([("l1_dataset", STR), ("unit_id", STR), ("row_lo", I32), ("row_hi", I32), ("disposition", STR), ("detail", STR), ("item_count", I32)])), "%s/coverage/%s.parquet" % (out, uid))
    res = dict(unit=uid, records=u["records"], l1_bytes=u["bytes"], seconds=round(time.time() - t0, 2), **st)
    os.makedirs(os.path.dirname(stats_path), exist_ok=True)
    tmp = stats_path + ".tmp%d" % os.getpid()
    json.dump(res, open(tmp, "w")); os.replace(tmp, stats_path)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True); ap.add_argument("--seed", type=int, default=S.SEED_DEFAULT); ap.add_argument("--build-id", required=True)
    ap.add_argument("--recipe-version", type=int, default=1); ap.add_argument("--screen", action="store_true")
    ap.add_argument("--limit-units", type=int, default=0); ap.add_argument("--hits", default=""); ap.add_argument("--procs", type=int, default=0)
    ap.add_argument("--sub", default=""); ap.add_argument("--tokens", default="")
    A = ap.parse_args()
    units = list_units()
    if A.limit_units:
        units = units[:A.limit_units]
    SH = int(os.environ.get("RESOURCE_SHARD_INDEX", 0)); NS = int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
    units = [u for i, u in enumerate(units) if i % NS == SH]
    W = A.procs or int(float(os.environ.get("RESOURCE_CPU_CORES", 8)))
    hits = None
    if A.hits:
        hits = set(json.load(open(A.hits)))
    o = dict(out=A.out, seed=A.seed, build_id=A.build_id, recipe_version=A.recipe_version, screen=A.screen, hits_set=hits, tokens=A.tokens,
             sub=A.sub or "struct-pack-v%d" % A.recipe_version)
    t0 = time.time()
    done = collections.Counter()
    with mp.get_context("fork").Pool(min(W, len(units)) or 1, maxtasksperchild=4) as pool:
        for r in pool.imap_unordered(unit_job, [(u, o) for u in units]):
            done["units"] += 1
            for k in ("records", "items", "bytes"):
                done[k] += r.get(k, 0)
            if done["units"] % 10 == 0:
                print("units %d/%d items %d %.0fs" % (done["units"], len(units), done["items"], time.time() - t0), flush=True)
    print("DONE shard %d/%d units %d records %d items %d bytes %d wall %.1fs" % (SH, NS, done["units"], done["records"], done["items"], done["bytes"], time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
