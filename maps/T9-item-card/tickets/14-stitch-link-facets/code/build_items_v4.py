"""T9-14 (copy of T9-05 build_items.py, changes marked T914): build cpd-pack v4 items for the compounds that gain STITCH facets.
Original doc: J3: build cpd-pack v2 items + facet rows per L1 unit of pubchem-2d-sdf (+ side facets from OUT/side).
Shard: RESOURCE_SHARD_INDEX/COUNT over units; Pool over RESOURCE_CPU_CORES. Rerun-safe (skips finished units).
usage: build_items.py [--license-mode provisional|registry] [--out DIR] [--limit-units N] [--tag NAME]"""
import argparse, glob, json, os, sys, time
os.environ["TOKENIZERS_PARALLELISM"] = "false"; os.environ["RAYON_NUM_THREADS"] = "1"
from multiprocessing import Pool
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cpdlib as L, cpdlib_v3 as L3, cpdlib_v4 as L4, units, common as CM

ap = argparse.ArgumentParser()
ap.add_argument("--license-mode", default="provisional", choices=["provisional", "registry"])
ap.add_argument("--out", default=CM.OUT)
ap.add_argument("--side", default="/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111/side", help="T9-05 side dir (activity, reaction, literature, crossref, dup_rows)")
ap.add_argument("--new-side", default=CM.OUT + "/side", help="T914: side dir holding the v4 protein_link.parquet")
ap.add_argument("--limit-units", type=int, default=0)
ap.add_argument("--max-rg", type=int, default=0)
ap.add_argument("--units-file", default=None, help="json list of unit_ids to build (default: shard of all)")
ap.add_argument("--dump-mod", type=int, default=0, help="also write bodies of items with sha(item_id)[:4] %% mod == 0")
ap.add_argument("--license-registry", default=None, help="item-license-registry.json: desk-approved ALLOW ids")
ap.add_argument("--hold-file", default=None, help="parquet cid,unit_id,unit_row: train items whose molecule is a protected record (isolation hold)")
ap.add_argument("--only-held", action="store_true", help="build only the rows named in --hold-file")
ap.add_argument("--bodies-only", action="store_true", help="write no item/facet tables; only bodies/token stats")
ap.add_argument("--count-tokens", default=None, help="tokenizer.json: count tokens of every body (stats only)")
ap.add_argument("--tag", default="build")
ap.add_argument("--legacy", action="store_true", help="T914 base-equality check: render with the T9-05 recipe (v2/v3, old protein_link side, T9-05 select) for the CIDs of the new side table")
ap.add_argument("--reverse", action="store_true", help="T914: walk the unit list from the end (second job meets the first; finished units are skipped)")
ARGS = ap.parse_args()
OUT = ARGS.out
SIDE = ARGS.side
NEWSIDE = ARGS.new_side
BUILD_ID = "t9-14-stitch-facets-20261112"
_D = os.path.dirname(os.path.abspath(__file__))
RECIPE_SHA = L.sha(open(_D + "/cpdlib.py", "rb").read() + open(_D + "/cpdlib_v4.py", "rb").read())
RECIPE_SHA_V3 = L.sha(open(_D + "/cpdlib.py", "rb").read() + open(_D + "/cpdlib_v3.py", "rb").read() + open(_D + "/cpdlib_v4.py", "rb").read())
HOLD = {}
if ARGS.hold_file:
    _t = pq.read_table(ARGS.hold_file)
    for _u, _r in zip(_t["unit_id"].to_pylist(), _t["unit_row"].to_pylist()): HOLD.setdefault(_u, set()).add(_r)
TOK = None
if ARGS.count_tokens:
    from tokenizers import Tokenizer
    TOK = Tokenizer.from_file(ARGS.count_tokens)
KINDS = ["activity", "reaction", "protein_link", "literature", "crossref"]
L2REF = {"activity": "l1:bindingdb#", "protein_link": "bridge:20261112-t914-stitch+pack:t9-14/pairs/pairs.parquet#",
         "crossref": "bridge:chemical/pubchemqc/pubchemqc-cid-structure.parquet|chemical/spice-r2/spice-pubchem-candidates.parquet#",
         "reaction": "bridge:../20261111-t905-chebi-pubchem/chebi-pubchem-cid-full-inchikey.parquet+chemical/rhea-r2/rhea-participant-chebi-paths.parquet#",
         "literature": "l1:pubchem-cid/CID-PMID#"}
NAMETAGS = [("PUBCHEM_IUPAC_NAME", "a_iupac"), ("PUBCHEM_IUPAC_SYSTEMATIC_NAME", "b_systematic"), ("PUBCHEM_IUPAC_OPENEYE_NAME", "c_openeye"),
            ("PUBCHEM_IUPAC_CAS_NAME", "d_cas"), ("PUBCHEM_IUPAC_TRADITIONAL_NAME", "e_traditional")]
S = {}
DUP = {}
LREG = None   # T914: licence is the class INTERNAL_RESEARCH_USER_APPROVED for every item (all carry a PubChem base); per-facet source ids below
L.LICENSES.update({"pubchem": ("INTERNAL_RESEARCH_USER_APPROVED", 1), "bindingdb": ("INTERNAL_RESEARCH_USER_APPROVED", 1), "stitch": ("INTERNAL_RESEARCH_USER_APPROVED", 1), "rhea": ("INTERNAL_RESEARCH_USER_APPROVED", 1), "pubchemqc": ("INTERNAL_RESEARCH_USER_APPROVED", 1), "spice": ("INTERNAL_RESEARCH_USER_APPROVED", 1)})


LIC_SRC = {"pubchem-2d-sdf": "pubchem", "pubchem-cid": "pubchem", "bindingdb": "bindingdb", "stitch": "stitch", "rhea": "rhea", "pubchemqc": "pubchemqc", "spice": "spice"}


def lic_id(c):
    if LREG is None:                                   # T914: source id of the facet
        if c["facet_kind"] == "crossref" and c["facet_key"].startswith("spice|"): return "spice"
        x = c["lic"] if c["lic"] in LIC_SRC else c["ds"]
        return LIC_SRC[x]
    if c["facet_kind"] == "crossref" and c["facet_key"].startswith("spice|"): src = "spice"
    else: src = LREG["dataset_to_source"].get(c["lic"]) or LREG["dataset_to_source"][c["ds"]]
    return LREG["item_license_ids"][src]


def load_side():
    for k in KINDS:
        f = f"{(NEWSIDE if (k == 'protein_link' and not ARGS.legacy) else SIDE)}/{k}.parquet"   # T914
        if os.path.exists(f):
            t = pq.read_table(f)
            S[k] = dict(cid=np.asarray(t["cid"]), key=t["facet_key"], payload=t["payload"], n=np.asarray(t["n_total"]),
                        lev=np.asarray(t["evidence_level"]), lic=t["license_src"], ds=t["l1_dataset"])


def load_dup():
    f = f"{SIDE}/dup_rows.parquet"
    if os.path.exists(f):
        t = pq.read_table(f, columns=["unit_id", "unit_row"])
        for u, r in zip(t["unit_id"].to_pylist(), t["unit_row"].to_pylist()):
            DUP.setdefault(u, set()).add(r)


def side_hits(cids):
    h = {}
    for k, s in S.items():
        lo = np.searchsorted(s["cid"], cids, "left"); hi = np.searchsorted(s["cid"], cids, "right")
        h[k] = (lo, hi)
    return h


def build_unit(u):
    uid, path, nrec, nbytes = u
    fi = f"{OUT}/items/{ARGS.tag}/u{uid}.parquet"
    if os.path.exists(fi if not ARGS.bodies_only else f"{OUT}/stats/{ARGS.tag}/u{uid}.json"):
        return uid, None
    t0 = time.time()
    recs = list(units.iter_unit(path, ARGS.max_rg or None))
    cids = np.array([int(r[2].get("PUBCHEM_COMPOUND_CID") or -1) for r in recs], dtype=np.int64)
    hits = side_hits(cids)
    BOD = []; BODALL = []; HELD_OUT = []
    IT, FA, st = [], [], {"records": len(recs), "items": 0, "no_cid": 0, "missing_core": 0, "core_withheld": 0, "dup_cid": 0, "isolation_hold_no_body": 0, "held_rebuilt": 0}
    dups = DUP.get(uid, ())
    for j, (ur, rid, p) in enumerate(recs):
        cid = p.get("PUBCHEM_COMPOUND_CID")
        if ur in dups: st["dup_cid"] += 1; continue
        if not cid or int(cid) not in CHANGED: continue      # T914: only compounds that gain v4 STITCH facets
        st["changed_seen"] = st.get("changed_seen", 0) + 1
        if ARGS.only_held and ur not in HOLD.get(uid, ()): continue
        if not cid: st["no_cid"] += 1; continue
        smi, ik, fm, mw = p.get("PUBCHEM_SMILES"), p.get("PUBCHEM_IUPAC_INCHIKEY"), p.get("PUBCHEM_MOLECULAR_FORMULA"), p.get("PUBCHEM_MOLECULAR_WEIGHT")
        if not (smi and ik and fm and mw): st["missing_core"] += 1; continue
        item_id = "B:pubchem_cid:" + cid
        C = [dict(facet_kind="structure", facet_key="smiles", evidence_level=3, render_key="", payload={"smiles": smi}, ds="pubchem-2d-sdf", rid=rid, l2="", lic="pubchem-2d-sdf")]
        seen = set()
        for tag, rk in NAMETAGS:
            v = L.ws(p.get(tag) or "")
            if v and v not in seen:
                seen.add(v); C.append(dict(facet_kind="names", facet_key=tag, evidence_level=3, render_key=rk, payload={"name": v, "kind": tag}, ds="pubchem-2d-sdf", rid=rid, l2="", lic="pubchem-2d-sdf"))
        C.append(dict(facet_kind="identifiers", facet_key="inchikey", evidence_level=3, render_key="", payload={"inchikey": ik, "formula": fm, "mw": mw}, ds="pubchem-2d-sdf", rid=rid, l2="", lic="pubchem-2d-sdf"))
        pr = {}
        x = p.get("PUBCHEM_XLOGP3_AA") or p.get("PUBCHEM_XLOGP3")
        for key, tag in (("XLogP3", None), ("TPSA", "PUBCHEM_CACTVS_TPSA"), ("heavy atoms", "PUBCHEM_HEAVY_ATOM_COUNT"), ("H-bond donors", "PUBCHEM_CACTVS_HBOND_DONOR"),
                         ("H-bond acceptors", "PUBCHEM_CACTVS_HBOND_ACCEPTOR"), ("rotatable bonds", "PUBCHEM_CACTVS_ROTATABLE_BOND"), ("net charge", "PUBCHEM_TOTAL_CHARGE")):
            v = x if tag is None else p.get(tag)
            if v not in (None, ""): pr[key] = v
        if pr: C.append(dict(facet_kind="properties", facet_key="computed", evidence_level=3, render_key="", payload=pr, ds="pubchem-2d-sdf", rid=rid, l2="", lic="pubchem-2d-sdf"))
        extra_total = {}
        for k, (lo, hi) in hits.items():
            a, b = int(lo[j]), int(hi[j])
            if b > a:
                s = S[k]
                extra_total[k] = int(s["n"][a])
                keys = s["key"].slice(a, b - a).to_pylist(); pls = s["payload"].slice(a, b - a).to_pylist()
                dss = s["ds"].slice(a, b - a).to_pylist(); lics = s["lic"].slice(a, b - a).to_pylist()
                for i in range(b - a):
                    pl = json.loads(pls[i])
                    C.append(dict(facet_kind=k, facet_key=keys[i], evidence_level=int(s["lev"][a + i]), render_key=("%03d" % pl["rank"] if (k == "protein_link" and "rank" in pl) else pl.get("rhea", pl.get("pmid", pl.get("uniprot", pl.get("db", "")))) + ("|" + pl.get("side", pl.get("type", "")) if k in ("reaction", "activity") else "")),
                                  payload=pl, ds=dss[i], rid=pl.get("rid", ""), l2=L2REF[k] + keys[i], lic=lics[i]))
        # license: per facet from registry
        withheld = 0
        for c in C:
            lid = lic_id(c)
            c["license_id"] = lid
            c["state"] = "rendered"
            if ARGS.license_mode == "registry" and L.LICENSES[lid][0] != "ALLOW":
                c["state"] = "withheld_license"; withheld += 1
        held = ur in HOLD.get(uid, ()); nprot = 0
        if held:
            for c in C:
                if c["ds"] == "pubchem-2d-sdf": c["state"] = "withheld_protected"; nprot += 1
        live = [c for c in C if c["state"] == "rendered"]
        if held and not live:
            st["isolation_hold_no_body"] += 1; HELD_OUT.append((item_id, "no_body", uid, ur, nprot)); continue
        if not held and (not any(c["facet_kind"] == "structure" for c in live) or not any(c["facet_kind"] == "identifiers" for c in live)):
            st["core_withheld"] += 1; continue
        if held: st["held_rebuilt"] += 1; HELD_OUT.append((item_id, "rebuilt_v3", uid, ur, nprot))
        kept, tot, kby, trunc = (L.select if ARGS.legacy else L4.select_v4)(item_id, live)
        for k, v in extra_total.items():
            tot[k] = max(tot.get(k, 0), v)
        trunc = trunc or any(kby.get(k, 0) < v for k, v in tot.items())
        for i, c in enumerate(kept): c["facet_idx"] = i
        body = (L3.render_v3 if held else L.render_v2)(cid, kept) if ARGS.legacy else L4.render_v4(cid, kept, tot.get("protein_link", 0), held)
        bb = body.encode("utf-8")
        if TOK is not None: BODALL.append(body)
        if ARGS.dump_mod and int(L.sha(item_id)[:4], 16) % ARGS.dump_mod == 0: BOD.append((item_id, body))
        lic = max((L.LICENSES[c["license_id"]][1], c["license_id"]) for c in kept)
        ev = [c["evidence_level"] for c in kept]
        IT.append((item_id, item_id, "B", "pubchem_cid", cid, None, None, "rendered", L.RECIPE_ID, L4.RECIPE_VERSION, (RECIPE_SHA_V3 if held else RECIPE_SHA), L.sha(bb), len(body), len(bb),
                   json.dumps(tot, sort_keys=True), json.dumps(kby, sort_keys=True), trunc, withheld if ARGS.license_mode == "registry" else 0,
                   min(ev), max(ev), lic[1], json.dumps(sorted({c["license_id"] for c in kept})), L.LICENSES[lic[1]][0], "internal_research_user_approved",
                   L.split_of("pubchem_cid", cid), "ent:pubchem_cid:" + cid, json.dumps(["pubchem_cid:" + cid]), BUILD_ID, L.SEED, uid, ur, len(kept), nprot))
        if held:
            for c in C:
                if c["state"] == "withheld_protected":
                    FA.append((item_id, -1, c["facet_kind"], c["ds"], c["rid"], "", c["render_key"], c["facet_key"], c["evidence_level"], c["license_id"], "withheld_protected", ""))
        for c in kept:
            if c["ds"] == "pubchem-2d-sdf" and not held: continue      # base facets: implied by (l1_unit_id, l1_unit_row); counted in facets_kept_by_kind
            FA.append((item_id, c["facet_idx"], c["facet_kind"], c["ds"], c["rid"], c["l2"], c["render_key"], c["facet_key"], c["evidence_level"],
                       c["license_id"], c["state"], L.sha(L.frag(c["facet_kind"], c["payload"]))))
        st["items"] += 1
    icols = ["item_id", "logical_id", "item_type", "anchor_ns", "anchor_value", "chunk_idx", "n_chunks", "provenance", "recipe_id", "recipe_version",
             "recipe_code_sha256", "content_sha256", "n_chars", "n_bytes", "facets_total_by_kind", "facets_kept_by_kind", "facets_truncated",
             "withheld_license", "evidence_best", "evidence_worst", "license_id", "license_ids", "license_verdict", "license_mode", "split",
             "exposure_group", "parent_ids", "build_id", "build_seed", "l1_unit_id", "l1_unit_row", "n_facets", "withheld_protected"]
    fcols = ["item_id", "facet_idx", "facet_kind", "l1_dataset", "l1_record_id", "l2_ref", "render_key", "facet_key", "evidence_level", "license_id", "state", "fragment_sha256"]
    it = pa.table({c: pa.array([r[i] for r in IT]) if IT else pa.array([], pa.string()) for i, c in enumerate(icols)})
    fa = pa.table({c: pa.array([r[i] for r in FA]) if FA else pa.array([], pa.string()) for i, c in enumerate(fcols)})
    if TOK is not None:
        enc = TOK.encode_batch(BODALL, add_special_tokens=False)
        st["tokens"] = int(sum(len(e.ids) for e in enc)); st["token_bodies"] = len(BODALL); st["token_bytes"] = int(sum(len(b.encode()) for b in BODALL))
    if HELD_OUT:
        ho = f"{OUT}/held_outcome/u{uid}.parquet" if ARGS.tag in ("hold", "holdbodies") else f"{OUT}/held_outcome/{ARGS.tag}/u{uid}.parquet"; os.makedirs(os.path.dirname(ho), exist_ok=True)
        pq.write_table(pa.table({c: [r[i] for r in HELD_OUT] for i, c in enumerate(["item_id", "outcome", "l1_unit_id", "l1_unit_row", "withheld_protected"])}), ho + f".tmp{os.getpid()}"); os.replace(ho + f".tmp{os.getpid()}", ho)
    if ARGS.bodies_only and ARGS.dump_mod:
        bd = f"{OUT}/bodies/{ARGS.tag}/u{uid}.parquet"; os.makedirs(os.path.dirname(bd), exist_ok=True)
        pq.write_table(pa.table({"item_id": [b[0] for b in BOD], "body": [b[1] for b in BOD]}), bd + f".tmp{os.getpid()}", compression="zstd"); os.replace(bd + f".tmp{os.getpid()}", bd)
    if ARGS.bodies_only:
        st.update(unit=uid, seconds=time.time() - t0, l1_bytes=nbytes, body_bytes=int(sum(r[13] for r in IT)), body_chars=int(sum(r[12] for r in IT)))
        return uid, st
    for kind, tbl, d in (("facets", fa, "facets"), ("items", it, "items")):
        dst = f"{OUT}/{d}/{ARGS.tag}/u{uid}.parquet"
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        tmp = dst + f".tmp{os.getpid()}"
        pq.write_table(tbl, tmp, compression="zstd")
        if kind == "items":
            continue
        os.replace(tmp, dst)
    if ARGS.dump_mod:
        bd = f"{OUT}/bodies/{ARGS.tag}/u{uid}.parquet"; os.makedirs(os.path.dirname(bd), exist_ok=True)
        pq.write_table(pa.table({"item_id": [b[0] for b in BOD], "body": [b[1] for b in BOD]}), bd + f".tmp{os.getpid()}", compression="zstd"); os.replace(bd + f".tmp{os.getpid()}", bd)
    # items last = unit completion marker
    tmp = fi + f".tmp{os.getpid()}"
    pq.write_table(it, tmp, compression="zstd"); os.replace(tmp, fi)
    for f in glob.glob(f"{OUT}/items/{ARGS.tag}/u{uid}.parquet.tmp*"): pass
    st.update(unit=uid, seconds=time.time() - t0, l1_bytes=nbytes, body_bytes=int(sum(r[13] for r in IT)), body_chars=int(sum(r[12] for r in IT)))
    return uid, st


if __name__ == "__main__":
    si, sc = int(os.environ.get("RESOURCE_SHARD_INDEX", 0)), int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
    cores = int(float(os.environ.get("RESOURCE_CPU_CORES", 4)))
    us = [u for i, u in enumerate(units.list_units()) if i % sc == si]
    if ARGS.units_file:
        want = set(json.load(open(ARGS.units_file))); us = [u for k, u in enumerate([u for u in units.list_units() if u[0] in want]) if k % sc == si]
    if ARGS.reverse: us = us[::-1]
    if ARGS.limit_units: us = us[: ARGS.limit_units]
    load_side(); load_dup()
    CHANGED = set(pq.read_table(NEWSIDE + "/protein_link.parquet", columns=["cid"])["cid"].to_pylist())   # T914
    rd = os.environ.get("RESOURCE_RUN_DIR", ".")
    t0 = time.time(); done = 0; agg = {"items": 0, "records": 0}
    os.makedirs(f"{OUT}/stats/{ARGS.tag}", exist_ok=True)
    with Pool(cores) as p:
        for uid, st in p.imap_unordered(build_unit, us, chunksize=1):
            done += 1
            if st:
                json.dump(st, open(f"{OUT}/stats/{ARGS.tag}/u{uid}.json", "w"))
                agg["items"] += st["items"]; agg["records"] += st["records"]
            json.dump({"at": time.time(), "completed": done, "of": len(us), "accepted": agg["items"], "rows_seen": agg["records"], "elapsed": time.time() - t0,
                       "throughput": agg["records"] / max(1e-9, time.time() - t0), "unit": "records/s"}, open(rd + "/metrics.json.tmp", "w"))
            os.replace(rd + "/metrics.json.tmp", rd + "/metrics.json")
    print("done", done, agg, time.time() - t0)
