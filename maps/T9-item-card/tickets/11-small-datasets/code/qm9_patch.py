"""T9-11 patch segment: the records the first build held as 'ref_dist_hold' (qm9.csv rows and every row, in any table, whose full InChIKey occurs in qm9.csv) are re-resolved by the NORMAL rules
(PubChem pack alias > registered protected > ZINC alias > own item); registered protected keys stay held. Own items are rendered with the same recipe small-mol v1 (smalllib.py unchanged) into a separate
additive segment patch/small-mol-qm9/. patch/qm9_reference_candidates/candidates.parquet (item_id, table, reason, l1_record_id) flags the items and is NOT applied by default.
Reads OUT/{resolve/rec_status,lk,rec}; writes OUT/patch/{small-mol-qm9,qm9_reference_candidates}, OUT/crossref/alias_qm9.parquet, OUT/stats_qm9_patch.json. Rerun-safe (atomic writes)."""
import collections, glob, hashlib, json, os, sys, time
import pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, smalllib as S, licreg

T0 = time.time(); BUILD = os.path.basename(C.OUT)
REG = licreg.load(os.path.dirname(os.path.abspath(__file__)) + "/../item-license-registry.json")
DS2SRC = {"lbdd": "lbdd", "mnet": "moleculenet"}; DS_NAME = {"lbdd": "lbdd", "mnet": "source-42887feb0c12"}; GORD = {"lbdd": 0, "mnet": 1}
code_sha = hashlib.sha256(open(os.path.dirname(os.path.abspath(__file__)) + "/smalllib.py", "rb").read()).hexdigest()
st = pq.read_table(C.OUT + "/resolve/rec_status.parquet").to_pylist()
held = [r for r in st if r["status"] == "ref_dist_hold"]
lk = pa.concat_tables([pq.read_table(f) for f in sorted(glob.glob(C.OUT + "/lk/b*.parquet"))])
L = {r: (c, z, p) for r, c, z, p in zip(lk["record_id"].to_pylist(), lk["pc_cid"].to_pylist(), lk["in_zinc"].to_pylist(), lk["prot"].to_pylist())}
held.sort(key=lambda r: (GORD[r["group"]], r["src"], int(r["ordinal"])))
owner = {}; st2 = []
for r in held:
    k = r["inchikey"]; c, z, p = L[r["record_id"]]
    if c > 0: s, a = "alias_pubchem", str(c)
    elif p: s, a = "protected_hold", ""
    elif z: s, a = "alias_zinc", ""
    elif k in owner: s, a = "own_facet_qm9", owner[k]
    else: owner[k] = r["record_id"]; s, a = "own_qm9", r["record_id"]
    st2.append(dict(group=r["group"], src=r["src"], ordinal=int(r["ordinal"]), record_id=r["record_id"], inchikey=k, status=s, aux=a))
C.write_atomic(pa.Table.from_pylist(st2), C.OUT + "/patch/qm9_reference_candidates/status_r2.parquet")
own = [r for r in st2 if r["status"] in ("own_qm9", "own_facet_qm9")]
need = {r["record_id"] for r in own}; recs = {}
for g in ("lbdd", "mnet"):
    for f in sorted(glob.glob(f"{C.OUT}/rec/{g}/*.parquet")):
        t = pq.read_table(f, columns=["record_id", "smiles"] + (["fields_json"] if g == "mnet" else []))
        fj = t["fields_json"].to_pylist() if g == "mnet" else [""] * t.num_rows
        for a, b, c in zip(t["record_id"].to_pylist(), t["smiles"].to_pylist(), fj):
            if a in need: recs[a] = (b, c)
bykey = collections.defaultdict(list)
for r in own: bykey[r["inchikey"]].append(r)
items, facets, cands = [], [], []
for key in sorted(bykey):
    rows = sorted(bykey[key], key=lambda r: (GORD[r["group"]], r["src"], r["ordinal"]))
    owner_r = next(r for r in rows if r["status"] == "own_qm9"); iid = "B:inchikey:" + key
    cand = [("%s#%s" % (r["src"], r["ordinal"]), S.facet_line(r["src"], r["ordinal"], recs[r["record_id"]][1]), r) for r in rows]
    kept = S.select(iid, [(a, b) for a, b, _ in cand]); kk = {a for a, _ in kept}
    body = S.render(key, recs[owner_r["record_id"]][0], [b for _, b in kept]); bb = body.encode("utf-8")
    lids = sorted({REG["item_license_ids"][DS2SRC[r["group"]]] for r in rows}); lic = max(lids)
    items.append(dict(item_id=iid, logical_id=iid, item_type="B", anchor_ns="inchikey", anchor_value=key, provenance="rendered", recipe_id=S.RECIPE_ID, recipe_version=S.RECIPE_VERSION,
                      recipe_code_sha256=code_sha, content_sha256=S.sha(bb), n_chars=len(body), n_bytes=len(bb), facets_total_by_kind=json.dumps({"source_record": len(cand)}),
                      facets_kept_by_kind=json.dumps({"source_record": len(kept)}), facets_truncated=len(kept) < len(cand), withheld_protected=0, withheld_license=0, evidence_best=2, evidence_worst=2,
                      license_id=lic, license_ids=lids, license_verdict=REG["license_table"][lic][0], license_mode="registry:item-license-registry.json", split=C.split_of(key),
                      exposure_group="ent:inchikey:" + key, parent_ids=["inchikey:" + key], build_id=BUILD, build_seed=S.SEED, l1_dataset=DS_NAME[owner_r["group"]],
                      l1_key=owner_r["record_id"].split(":")[0], l1_ordinal=int(owner_r["ordinal"]), n_facets=len(kept)))
    for i, (a, b, r) in enumerate(c for c in sorted(cand, key=lambda c: c[0]) if c[0] in kk):
        facets.append(dict(item_id=iid, facet_idx=i, facet_kind="source_record", l1_dataset=DS_NAME[r["group"]], l1_record_id=r["record_id"], render_key=a, facet_key=a, evidence_level=2,
                           license_id=REG["item_license_ids"][DS2SRC[r["group"]]], state="rendered"))
    for a, b, r in cand:
        cands.append(dict(item_id=iid, table=r["src"], reason="row_of_qm9_table" if r["src"] == "qm9.csv" else "key_in_qm9_table", l1_record_id=r["record_id"]))
N = len(items); PARTS = 4
for p in range(PARTS):
    sl = items[p * N // PARTS:(p + 1) * N // PARTS]
    if sl: C.write_atomic(pa.Table.from_pylist(sl), f"{C.OUT}/patch/small-mol-qm9/items/part-{p:03d}.parquet")
fid = {x["item_id"]: i for i, x in enumerate(items)}
for p in range(PARTS):
    sl = [f for f in facets if p * N // PARTS <= fid[f["item_id"]] < (p + 1) * N // PARTS]
    if sl: C.write_atomic(pa.Table.from_pylist(sl), f"{C.OUT}/patch/small-mol-qm9/facets/part-{p:03d}.parquet")
C.write_atomic(pa.Table.from_pylist(cands), C.OUT + "/patch/qm9_reference_candidates/candidates.parquet")
al = [dict(group=r["group"], src=r["src"], ordinal=r["ordinal"], record_id=r["record_id"], inchikey=r["inchikey"], status=r["status"], target=("B:pubchem_cid:" + r["aux"] if r["status"] == "alias_pubchem" else "B:inchikey:" + r["inchikey"])) for r in st2 if r["status"] in ("alias_pubchem", "alias_zinc")]
C.write_atomic(pa.Table.from_pylist(al), C.OUT + "/crossref/alias_qm9.parquet")
stats = dict(held_rows_reresolved=len(held), status=dict(collections.Counter(r["status"] for r in st2)), by_src=dict(collections.Counter((r["src"], r["status"]) .__str__() for r in st2)),
             items=N, facet_rows=len(facets), candidate_rows=len(cands), bytes=sum(i["n_bytes"] for i in items), by_split=dict(collections.Counter(i["split"] for i in items)), recipe_code_sha256=code_sha, seconds=round(time.time() - T0, 1))
C.write_json(stats, C.OUT + "/stats_qm9_patch.json"); print(json.dumps(stats))
