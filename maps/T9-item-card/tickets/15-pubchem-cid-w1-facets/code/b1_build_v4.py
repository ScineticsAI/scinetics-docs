"""B1: build cpd-pack v4 rows for the compound items that gain external facets (patch segment; the T9-05 tables are not touched).
Per 2D-SDF unit (same units as T9-05): re-render the base body exactly as T9-05 (recipe 2; protected-molecule items are skipped and keep their v3 row), check it against the released content_sha256,
append the external sections, screen the appended text (text13 exact hits drop the facet = additive hold), hash the result.
usage: b1_build_v4.py --tag NAME [--units-file f.json] [--limit-units N] [--dump-mod N] [--procs-env]"""
import os, sys
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"; os.execv(sys.executable, [sys.executable, "-s"] + sys.argv)
import argparse, glob, json, time, hashlib
from multiprocessing import Pool
os.environ["RAYON_NUM_THREADS"] = "1"
HERE = os.path.dirname(os.path.abspath(__file__)); P5 = HERE + "/../../05-build-compound-pack/code"
sys.path.insert(0, HERE); sys.path.insert(0, P5); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
import cpdlib as L, cpdlib_v4 as V, units
from common import *
ap = argparse.ArgumentParser(); ap.add_argument("--tag", required=True); ap.add_argument("--units-file", default=None); ap.add_argument("--limit-units", type=int, default=0)
ap.add_argument("--dump-mod", type=int, default=0); ap.add_argument("--no-screen", action="store_true"); ap.add_argument("--out", default=OUT)
ARGS = ap.parse_args(); OUTD = ARGS.out
BUILD_ID = "t9-15-cpd-facets-20261112"
RECIPE_SHA = hashlib.sha256(open(HERE + "/cpdlib_v4.py", "rb").read() + open(P5 + "/cpdlib.py", "rb").read()).hexdigest()
EXTK = {"pc_title": "pc_title", "pc_synonym": "pc_synonym", "pc_date": "pc_date", "chebi": "chebi", "chembl_drug": "chembl_drug", "chembl_activity": "chembl_activity_sel", "np": "coconut", "spectra": "spectra", "bioassay": "bioassay"}
LICSRC = {"pubchem-cid": "pubchem-cid", "chebi": "chebi", "chembl-37": "chembl-37", "coconut": "coconut", "gnps": "gnps", "massbank": "massbank", "pubchem-bioassay": "pubchem-bioassay"}
L2REF = {"pc_title": "l1:pubchem-cid/CID-Title#", "pc_synonym": "l1:pubchem-cid/CID-Synonym-filtered#", "pc_date": "l1:pubchem-cid/CID-Date#", "chebi": "l2:chem_chebi_pg+bridge:20261111-t905-chebi-pubchem#",
         "chembl_drug": "l1:w1-nonprotein/chembl37#", "chembl_activity": "l1:w1-nonprotein/chembl37/activities#", "np": "l1:w1-nonprotein/coconut_csv#", "spectra": "l1:w1-nonprotein/spectrum#", "bioassay": "l1:w1-nonprotein/pubchem_bioassay#"}
NAMETAGS = [("PUBCHEM_IUPAC_NAME", "a_iupac"), ("PUBCHEM_IUPAC_SYSTEMATIC_NAME", "b_systematic"), ("PUBCHEM_IUPAC_OPENEYE_NAME", "c_openeye"), ("PUBCHEM_IUPAC_CAS_NAME", "d_cas"), ("PUBCHEM_IUPAC_TRADITIONAL_NAME", "e_traditional")]
KINDS = ["activity", "reaction", "protein_link", "literature", "crossref"]
S5 = {}; DUP = {}; HOLD = {}; SC = None; LIC = json.load(open(HERE + "/../licence-registry.t915.json")) if os.path.exists(HERE + "/../licence-registry.t915.json") else {"sources": {}}

def load_base():
    for k in KINDS:
        t = pq.read_table(f"{P05}/side/{k}.parquet")
        S5[k] = dict(cid=np.asarray(t["cid"]), key=t["facet_key"], payload=t["payload"], n=np.asarray(t["n_total"]), lev=np.asarray(t["evidence_level"]), lic=t["license_src"], ds=t["l1_dataset"])
    t = pq.read_table(f"{P05}/side/dup_rows.parquet", columns=["unit_id", "unit_row"])
    for u, r in zip(t["unit_id"].to_pylist(), t["unit_row"].to_pylist()): DUP.setdefault(u, set()).add(r)
    for f in ("held_cids.parquet", "held_dev_test.parquet"):
        t = pq.read_table(f"{P05}/patch/isolation_hold/{f}", columns=["unit_id", "unit_row"])
        for u, r in zip(t["unit_id"].to_pylist(), t["unit_row"].to_pylist()): HOLD.setdefault(u, set()).add(r)

def ext_rows(cids):
    lo, hi = int(cids.min()), int(cids.max()); want = set(int(c) for c in cids if c > 0); R = {}
    for k, f in EXTK.items():
        if not os.path.exists(f"{OUT}/side/{f}.parquet"): continue
        t = pq.read_table(f"{OUTD if os.path.exists(OUTD+'/side/'+f+'.parquet') else OUT}/side/{f}.parquet", filters=[("cid", ">=", lo), ("cid", "<=", hi)])
        c = t["cid"].to_pylist(); keys = t["facet_key"].to_pylist(); ev = t["evidence_level"].to_pylist(); pl = t["payload"].to_pylist(); rid = t["l1_record_id"].to_pylist(); ls = t["license_src"].to_pylist(); nt = t["n_total"].to_pylist() if "n_total" in t.column_names else [1] * len(c)
        for i in range(len(c)):
            if c[i] in want: R.setdefault(c[i], []).append(dict(facet_kind=k, facet_key=keys[i], evidence_level=ev[i], payload=json.loads(pl[i]), rid=rid[i], lic=ls[i], n_total=nt[i], ds="x"))
    return R

def build_unit(u):
    global SC
    uid, path, nrec, nbytes = u
    fi = f"{OUTD}/items/{ARGS.tag}/u{uid}.parquet"
    if os.path.exists(fi): return uid, None
    t0 = time.time()
    if SC is None and not ARGS.no_screen:
        from ops.pool_mvp_v1 import screen_v1 as S
        SC = S.Screener(S.B + "/screen-v1")
    recs = list(units.iter_unit(path))
    cids = np.array([int(r[2].get("PUBCHEM_COMPOUND_CID") or -1) for r in recs], dtype=np.int64)
    X = ext_rows(cids[cids > 0]) if (cids > 0).any() else {}
    hits = {}
    for k, s in S5.items():
        hits[k] = (np.searchsorted(s["cid"], cids, "left"), np.searchsorted(s["cid"], cids, "right"))
    rel = pq.read_table(f"{P05}/items/build3/u{uid}.parquet", columns=["item_id", "content_sha256"]); REL = dict(zip(rel["item_id"].to_pylist(), rel["content_sha256"].to_pylist()))
    IT, FA, LR, BOD = [], [], [], []
    st = dict(records=len(recs), no_ext=0, held_skipped=0, dup_skipped=0, no_base_item=0, items=0, base_mismatch=0, text13_drops=0, items_all_facets_dropped=0, ext_bytes=0, base_bytes=0, ext_chars=0, dup_of_base=0, tokens_na=True)
    dups = DUP.get(uid, ()); holds = HOLD.get(uid, ())
    for j, (ur, rid, p) in enumerate(recs):
        cid = p.get("PUBCHEM_COMPOUND_CID")
        if not cid: continue
        c_int = int(cid)
        if c_int not in X: st["no_ext"] += 1; continue
        if ur in holds: st["held_skipped"] += 1; continue
        if ur in dups: st["dup_skipped"] += 1; continue
        item_id = "B:pubchem_cid:" + cid
        if item_id not in REL: st["no_base_item"] += 1; continue
        smi, ik, fm, mw = p.get("PUBCHEM_SMILES"), p.get("PUBCHEM_IUPAC_INCHIKEY"), p.get("PUBCHEM_MOLECULAR_FORMULA"), p.get("PUBCHEM_MOLECULAR_WEIGHT")
        C = [dict(facet_kind="structure", facet_key="smiles", evidence_level=3, render_key="", payload={"smiles": smi})]
        seen = set(); basenames = set()
        for tag, rk in NAMETAGS:
            v = L.ws(p.get(tag) or "")
            if v and v not in seen: seen.add(v); basenames.add(v.lower()); C.append(dict(facet_kind="names", facet_key=tag, evidence_level=3, render_key=rk, payload={"name": v, "kind": tag}))
        C.append(dict(facet_kind="identifiers", facet_key="inchikey", evidence_level=3, render_key="", payload={"inchikey": ik, "formula": fm, "mw": mw}))
        pr = {}
        x = p.get("PUBCHEM_XLOGP3_AA") or p.get("PUBCHEM_XLOGP3")
        for key, tag in (("XLogP3", None), ("TPSA", "PUBCHEM_CACTVS_TPSA"), ("heavy atoms", "PUBCHEM_HEAVY_ATOM_COUNT"), ("H-bond donors", "PUBCHEM_CACTVS_HBOND_DONOR"), ("H-bond acceptors", "PUBCHEM_CACTVS_HBOND_ACCEPTOR"), ("rotatable bonds", "PUBCHEM_CACTVS_ROTATABLE_BOND"), ("net charge", "PUBCHEM_TOTAL_CHARGE")):
            v = x if tag is None else p.get(tag)
            if v not in (None, ""): pr[key] = v
        if pr: C.append(dict(facet_kind="properties", facet_key="computed", evidence_level=3, render_key="", payload=pr))
        for k, (lo, hi) in hits.items():
            a, b = int(lo[j]), int(hi[j])
            if b > a:
                s = S5[k]; keys = s["key"].slice(a, b - a).to_pylist(); pls = s["payload"].slice(a, b - a).to_pylist()
                for i in range(b - a):
                    pl = json.loads(pls[i])
                    C.append(dict(facet_kind=k, facet_key=keys[i], evidence_level=int(s["lev"][a + i]), render_key=pl.get("rhea", pl.get("pmid", pl.get("uniprot", pl.get("db", "")))) + ("|" + pl.get("side", pl.get("type", "")) if k in ("reaction", "activity") else ""), payload=pl))
        # NOTE: render_key above must equal build_items.py exactly; checked by base_matches_released
        kept, tot, kby, trunc = L.select(item_id, C)
        for kk, v in {k: int(S5[k]["n"][int(hits[k][0][j])]) for k in S5 if hits[k][1][j] > hits[k][0][j]}.items(): tot[kk] = max(tot.get(kk, 0), v)
        for i, c in enumerate(kept): c["facet_idx"] = i
        base = L.render_v2(cid, kept)
        if L.sha(base.encode()) != REL[item_id]: st["base_mismatch"] += 1; continue
        # ---- external facets
        E = []; ftitle = None
        for r in X[c_int]:
            if r["facet_kind"] == "pc_synonym" and r["payload"]["synonym"].lower() in basenames:
                E.append(dict(r, state="duplicate_of_base")); st["dup_of_base"] += 1
            else: E.append(dict(r, state="live"))
        live = [e for e in E if e["state"] == "live"]
        sel, tot_e, kby_e, trunc_e = V.select(item_id, live)
        selected_ids = {id(e) for e in sel}
        for e in live:
            if id(e) not in selected_ids: e["state"] = "truncated"
        dropped_prot = []
        for i, e in enumerate(sel): e["facet_idx"] = i; e["render_key"] = e["facet_key"]
        if SC is not None:
            def hit(fs):
                t = V.render_ext(fs)
                if not t: return False
                r = SC.text(t); return r is not None and r[0] == "HIT_EXACT"
            guard = 0
            while sel and hit(sel) and guard < 200:
                guard += 1; drop = None
                for f in sel:
                    if not hit([y for y in sel if y is not f]): drop = f; break
                drop = drop or sel[-1]
                sel = [y for y in sel if y is not drop]; drop["state"] = "withheld_protected"; dropped_prot.append(drop); st["text13_drops"] += 1
        if not sel:
            st["items_all_facets_dropped"] += 1
            for e in E:
                FA.append((item_id, -1, e["facet_kind"], e["ds"], e["rid"], L2REF[e["facet_kind"]] + e["facet_key"], e["facet_key"], e["facet_key"], e["evidence_level"], LICSRC[e["lic"]], e["state"], ""))
            continue
        for i, e in enumerate(sel): e["facet_idx"] = i
        for e in dropped_prot: e.pop("facet_idx", None)
        ext = V.render_ext(sel); body = base + ext; bb = body.encode("utf-8")
        if ARGS.dump_mod and int(L.sha(item_id)[:4], 16) % ARGS.dump_mod == 0: BOD.append((item_id, body))
        for e in E:
            if "facet_idx" in e: idx = e["facet_idx"]
            else: idx = -1
            FA.append((item_id, idx, e["facet_kind"], e["ds"], e["rid"], L2REF[e["facet_kind"]] + e["facet_key"], e["facet_key"], e["facet_key"], e["evidence_level"], LICSRC[e["lic"]], e["state"] if idx < 0 else "rendered", L.sha(V.frag(e["facet_kind"], e["payload"])) if idx >= 0 else ""))
        tots = dict(tot); tots.update(tot_e); kbs = dict(kby); kbs.update(kby_e)
        lic_ids = sorted({LICSRC[e["lic"]] for e in sel} | {"pubchem-2d-sdf"} | ({"bindingdb", "stitch", "pubchemqc", "spice", "rhea", "pubchem-cid"} if False else set()))
        ev = [c["evidence_level"] for c in kept] + [e["evidence_level"] for e in sel]
        IT.append((item_id, item_id, "B", "pubchem_cid", cid, None, None, "rendered", V.RECIPE_ID, V.RECIPE_VERSION, RECIPE_SHA, L.sha(bb), len(body), len(bb), json.dumps(tots, sort_keys=True), json.dumps(kbs, sort_keys=True),
                   bool(trunc or trunc_e), 0, min(ev), max(ev), "INTERNAL_RESEARCH_USER_APPROVED", json.dumps(lic_ids), "INTERNAL_RESEARCH_USER_APPROVED", "t915-registry", L.split_of("pubchem_cid", cid), "ent:pubchem_cid:" + cid,
                   json.dumps(["pubchem_cid:" + cid]), BUILD_ID, L.SEED, uid, ur, len(kept) + len(sel), REL[item_id], len(ext.encode()), len(ext), len(dropped_prot), len(base.encode())))
        st["items"] += 1; st["ext_bytes"] += len(ext.encode()); st["ext_chars"] += len(ext); st["base_bytes"] += len(base.encode())
    icols = ["item_id", "logical_id", "item_type", "anchor_ns", "anchor_value", "chunk_idx", "n_chunks", "provenance", "recipe_id", "recipe_version", "recipe_code_sha256", "content_sha256", "n_chars", "n_bytes", "facets_total_by_kind",
             "facets_kept_by_kind", "facets_truncated", "withheld_license", "evidence_best", "evidence_worst", "license_id", "license_ids", "license_verdict", "license_mode", "split", "exposure_group", "parent_ids", "build_id", "build_seed",
             "l1_unit_id", "l1_unit_row", "n_facets", "base_content_sha256", "ext_n_bytes", "ext_n_chars", "ext_withheld_protected", "base_n_bytes"]
    fcols = ["item_id", "facet_idx", "facet_kind", "l1_dataset", "l1_record_id", "l2_ref", "render_key", "facet_key", "evidence_level", "license_id", "state", "fragment_sha256"]
    mk = lambda cols, rows: pa.table({c: pa.array([r[i] for r in rows]) if rows else pa.array([], pa.string()) for i, c in enumerate(cols)})
    for kind, tbl in (("facets", mk(fcols, FA)), ("items", mk(icols, IT))):
        dst = f"{OUTD}/{kind}/{ARGS.tag}/u{uid}.parquet"; os.makedirs(os.path.dirname(dst), exist_ok=True); tmp = dst + f".tmp{os.getpid()}"
        pq.write_table(tbl, tmp, compression="zstd"); os.replace(tmp, dst)     # items last = completion marker
    if ARGS.dump_mod:
        bd = f"{OUTD}/bodies/{ARGS.tag}/u{uid}.parquet"; os.makedirs(os.path.dirname(bd), exist_ok=True)
        pq.write_table(pa.table({"item_id": [b[0] for b in BOD], "body": [b[1] for b in BOD]}), bd + f".tmp{os.getpid()}", compression="zstd"); os.replace(bd + f".tmp{os.getpid()}", bd)
    st.update(unit=uid, seconds=time.time() - t0, l1_bytes=nbytes)
    return uid, st

if __name__ == "__main__":
    si, sc = int(os.environ.get("RESOURCE_SHARD_INDEX", 0)), int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
    cores = int(float(os.environ.get("RESOURCE_CPU_CORES", 4)))
    us = [u for i, u in enumerate(units.list_units()) if i % sc == si]
    if ARGS.units_file:
        want = set(json.load(open(ARGS.units_file))); us = [u for k, u in enumerate([u for u in units.list_units() if u[0] in want]) if k % sc == si]
    if ARGS.limit_units: us = us[: ARGS.limit_units]
    load_base()
    rd = os.environ.get("RESOURCE_RUN_DIR", "."); t0 = time.time(); done = 0; agg = {"items": 0, "records": 0}
    os.makedirs(f"{OUTD}/stats/{ARGS.tag}", exist_ok=True)
    with Pool(cores) as p:
        for uid, st in p.imap_unordered(build_unit, us, chunksize=1):
            done += 1
            if st: json.dump(st, open(f"{OUTD}/stats/{ARGS.tag}/u{uid}.json", "w")); agg["items"] += st["items"]; agg["records"] += st["records"]
            json.dump({"at": time.time(), "completed": done, "of": len(us), "accepted": agg["items"], "rows_seen": agg["records"], "elapsed": time.time() - t0, "unit": "records/s", "throughput": agg["records"] / max(1e-9, time.time() - t0)}, open(rd + "/metrics.json.tmp", "w")); os.replace(rd + "/metrics.json.tmp", rd + "/metrics.json")
    print("done", done, agg, time.time() - t0)
