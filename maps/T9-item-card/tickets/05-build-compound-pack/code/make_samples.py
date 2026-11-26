"""Make recipe cpd-pack v2 samples from real data: item json (item + facets with payload) -> rendered text. Deterministic."""
import glob, json, os, sys, hashlib
import numpy as np, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cpdlib as L, units
OUT = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111"
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/samples"
side = {k: pq.read_table(f"{OUT}/side/{k}.parquet") for k in ["activity", "reaction", "protein_link", "literature", "crossref"]}
sets = {k: set(np.asarray(t["cid"]).tolist()) for k, t in side.items()}
allk = sorted(set.intersection(*sets.values()))
hub = sorted(c for c in sets["activity"] if int(np.asarray(side["activity"]["n_total"])[np.searchsorted(np.asarray(side["activity"]["cid"]), c)]) > 32)
picks = {"rich_all_kinds": allk[0], "hub_truncated": hub[0] if hub else allk[1]}
want = set(map(str, picks.values()))
found = {}
ulist = {u[0]: u for u in units.list_units()}
for f in sorted(glob.glob(OUT + "/anchor_index/u*.parquet")):
    t = pq.read_table(f, columns=["cid", "unit_row", "unit_id"])
    c = t["cid"].to_pylist()
    for w in want:
        if w in found: continue
        if w in set(c):
            i = c.index(w); uid = t["unit_id"][i].as_py(); ur = t["unit_row"][i].as_py()
            for ur2, rid, p in units.iter_unit(ulist[uid][1]):
                if ur2 == ur: found[w] = (uid, ur, rid, p); break
    if len(found) == len(want): break
for name, cid in picks.items():
    uid, ur, rid, p = found[str(cid)]
    C = [dict(facet_kind="structure", facet_key="smiles", evidence_level=3, render_key="", payload={"smiles": p["PUBCHEM_SMILES"]}, l1_dataset="pubchem-2d-sdf", l1_record_id=rid, license_id="pubchem-unregistered", state="rendered")]
    seen = set()
    for tag, rk in [("PUBCHEM_IUPAC_NAME", "a_iupac"), ("PUBCHEM_IUPAC_SYSTEMATIC_NAME", "b_systematic"), ("PUBCHEM_IUPAC_OPENEYE_NAME", "c_openeye"), ("PUBCHEM_IUPAC_CAS_NAME", "d_cas"), ("PUBCHEM_IUPAC_TRADITIONAL_NAME", "e_traditional")]:
        v = L.ws(p.get(tag) or "")
        if v and v not in seen: seen.add(v); C.append(dict(facet_kind="names", facet_key=tag, evidence_level=3, render_key=rk, payload={"name": v}, l1_dataset="pubchem-2d-sdf", l1_record_id=rid, license_id="pubchem-unregistered", state="rendered"))
    C.append(dict(facet_kind="identifiers", facet_key="inchikey", evidence_level=3, render_key="", payload={"inchikey": p["PUBCHEM_IUPAC_INCHIKEY"], "formula": p["PUBCHEM_MOLECULAR_FORMULA"], "mw": p["PUBCHEM_MOLECULAR_WEIGHT"]}, l1_dataset="pubchem-2d-sdf", l1_record_id=rid, license_id="pubchem-unregistered", state="rendered"))
    pr = {}
    for key, tag in (("XLogP3", "PUBCHEM_XLOGP3_AA"), ("TPSA", "PUBCHEM_CACTVS_TPSA"), ("heavy atoms", "PUBCHEM_HEAVY_ATOM_COUNT"), ("H-bond donors", "PUBCHEM_CACTVS_HBOND_DONOR"), ("H-bond acceptors", "PUBCHEM_CACTVS_HBOND_ACCEPTOR"), ("rotatable bonds", "PUBCHEM_CACTVS_ROTATABLE_BOND"), ("net charge", "PUBCHEM_TOTAL_CHARGE")):
        if p.get(tag) not in (None, ""): pr[key] = p[tag]
    C.append(dict(facet_kind="properties", facet_key="computed", evidence_level=3, render_key="", payload=pr, l1_dataset="pubchem-2d-sdf", l1_record_id=rid, license_id="pubchem-unregistered", state="rendered"))
    tot = {}
    for k, t in side.items():
        cc = np.asarray(t["cid"]); a, b = np.searchsorted(cc, cid, "left"), np.searchsorted(cc, cid, "right")
        for i in range(a, b):
            pl = json.loads(t["payload"][i].as_py())
            C.append(dict(facet_kind=k, facet_key=t["facet_key"][i].as_py(), evidence_level=int(t["evidence_level"][i].as_py()), render_key=pl.get("rhea", pl.get("pmid", pl.get("uniprot", pl.get("db", "")))) + ("|" + pl.get("side", pl.get("type", "")) if k in ("reaction", "activity") else ""),
                          payload=pl, l1_dataset=t["l1_dataset"][i].as_py(), l1_record_id=pl.get("rid", ""), license_id=L.SRC_LICENSE.get(t["license_src"][i].as_py(), "pubchem-unregistered"), state="rendered"))
            tot[k] = int(t["n_total"][i].as_py())
    item_id = "B:pubchem_cid:%s" % cid
    kept, total, kby, trunc = L.select(item_id, C)
    for k, v in tot.items(): total[k] = max(total.get(k, 0), v)
    for i, c in enumerate(kept): c["facet_idx"] = i
    item = dict(item_id=item_id, item_type="B", recipe_id="cpd-pack", recipe_version=2, provenance="rendered", anchor_ns="pubchem_cid", anchor_value=str(cid),
                exposure_group="ent:pubchem_cid:%s" % cid, parent_ids=["pubchem_cid:%s" % cid], l1_unit_id=uid, l1_unit_row=ur, facets_total_by_kind=total, facets_kept_by_kind=kby)
    body = L.render_v2(str(cid), kept)
    json.dump({"item": item, "facets": kept}, open(f"{D}/in/B_compound_{cid}_{name}.json", "w"), indent=1, sort_keys=True, ensure_ascii=False)
    open(f"{D}/out/B_compound_{cid}_{name}.txt", "w", encoding="utf-8", newline="").write(body)
    print(name, cid, len(body), total, kby)
