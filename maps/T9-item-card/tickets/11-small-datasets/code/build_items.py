"""T9-11 stage B: own items (recipe small-mol v1) for lbdd + MoleculeNet keys that are in neither the PubChem pack nor ZINC items, nor protected, nor in the qm9 reference distribution.
Reads OUT/resolve/rec_status.parquet and OUT/rec. Writes OUT/items/B/small-mol-v1/part-*.parquet, OUT/facets/part-*.parquet, OUT/patch/isolation_hold/held_keys.parquet,
OUT/crossref/alias.parquet. Rerun-safe: each output written to a temp path and renamed; TAG env selects a sibling output dir name for same-seed rebuild checks (T911_OUT)."""
import collections, glob, hashlib, json, os, sys, time
import pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, smalllib as S, licreg

T0 = time.time(); BUILD = os.path.basename(C.OUT)
REG = licreg.load(os.path.dirname(os.path.abspath(__file__)) + "/../item-license-registry.json")
DS2SRC = {"lbdd": "lbdd", "mnet": "moleculenet"}
DS_NAME = {"lbdd": "lbdd", "mnet": "source-42887feb0c12"}
code_sha = hashlib.sha256(open(os.path.dirname(os.path.abspath(__file__)) + "/smalllib.py", "rb").read()).hexdigest()
st = pq.read_table(C.OUT + "/resolve/rec_status.parquet").to_pylist()
own = [r for r in st if r["status"] in ("own", "own_facet")]
need = {r["record_id"] for r in own}
recs = {}
for g in ("lbdd", "mnet"):
    for f in sorted(glob.glob(f"{C.OUT}/rec/{g}/*.parquet")):
        cols = ["record_id", "smiles"] + (["fields_json"] if g == "mnet" else [])
        t = pq.read_table(f, columns=cols); ids = t["record_id"].to_pylist()
        sm = t["smiles"].to_pylist(); fj = t["fields_json"].to_pylist() if g == "mnet" else [""] * len(ids)
        for a, b, c in zip(ids, sm, fj):
            if a in need: recs[a] = (b, c)
bykey = collections.defaultdict(list)
for r in own: bykey[r["inchikey"]].append(r)
items, facets = [], []
for key in sorted(bykey):
    rows = sorted(bykey[key], key=lambda r: ({"lbdd": 0, "mnet": 1}[r["group"]], r["src"], int(r["ordinal"])))
    owner = next(r for r in rows if r["status"] == "own")
    iid = "B:inchikey:" + key
    cand = [("%s#%s" % (r["src"], r["ordinal"]), S.facet_line(r["src"], r["ordinal"], recs[r["record_id"]][1]), r) for r in rows]
    kept = S.select(iid, [(a, b) for a, b, _ in cand]); kept_keys = {a for a, _ in kept}
    body = S.render(key, recs[owner["record_id"]][0], [b for _, b in kept]); bb = body.encode("utf-8")
    lids = sorted({REG["item_license_ids"][DS2SRC[r["group"]]] for r in rows}); lic = max(lids)
    k0 = owner["record_id"].split(":")[0]
    items.append(dict(item_id=iid, logical_id=iid, item_type="B", anchor_ns="inchikey", anchor_value=key, provenance="rendered", recipe_id=S.RECIPE_ID, recipe_version=S.RECIPE_VERSION,
                      recipe_code_sha256=code_sha, content_sha256=S.sha(bb), n_chars=len(body), n_bytes=len(bb),
                      facets_total_by_kind=json.dumps({"source_record": len(cand)}), facets_kept_by_kind=json.dumps({"source_record": len(kept)}), facets_truncated=len(kept) < len(cand),
                      withheld_protected=0, withheld_license=0, evidence_best=2, evidence_worst=2, license_id=lic, license_ids=lids, license_verdict=REG["license_table"][lic][0],
                      license_mode="registry:item-license-registry.json", split=C.split_of(key), exposure_group="ent:inchikey:" + key, parent_ids=["inchikey:" + key],
                      build_id=BUILD, build_seed=S.SEED, l1_dataset=DS_NAME[owner["group"]], l1_key=k0, l1_ordinal=int(owner["ordinal"]), n_facets=len(kept)))
    for i, (a, b, r) in enumerate(c for c in sorted(cand, key=lambda c: c[0]) if c[0] in kept_keys):
        facets.append(dict(item_id=iid, facet_idx=i, facet_kind="source_record", l1_dataset=DS_NAME[r["group"]], l1_record_id=r["record_id"], render_key=a, facet_key=a, evidence_level=2,
                           license_id=REG["item_license_ids"][DS2SRC[r["group"]]], state="rendered"))
N = len(items); PARTS = 8
for p in range(PARTS):
    sl = items[p * N // PARTS:(p + 1) * N // PARTS]
    if sl: C.write_atomic(pa.Table.from_pylist(sl), f"{C.OUT}/items/B/small-mol-v1/part-{p:03d}.parquet")
fid = {x["item_id"]: i for i, x in enumerate(items)}
for p in range(PARTS):
    sl = [f for f in facets if p * N // PARTS <= fid[f["item_id"]] < (p + 1) * N // PARTS]
    if sl: C.write_atomic(pa.Table.from_pylist(sl), f"{C.OUT}/facets/part-{p:03d}.parquet")
held = collections.defaultdict(list)
for r in st:
    if r["status"] == "protected_hold": held[r["inchikey"]].append(r)
C.write_atomic(pa.Table.from_pylist([dict(anchor_value=k, n_records=len(v), first_record_id=v[0]["record_id"], groups=sorted({x["group"] for x in v}), split=C.split_of(k)) for k, v in sorted(held.items())]) if held else pa.table({"anchor_value": pa.array([], pa.string())}), C.OUT + "/patch/isolation_hold/held_keys.parquet")
al = [dict(group=r["group"], src=r["src"], ordinal=int(r["ordinal"]), record_id=r["record_id"], inchikey=r["inchikey"], status=r["status"],
           target=("B:pubchem_cid:" + r["aux"] if r["status"] == "alias_pubchem" else "B:inchikey:" + r["inchikey"])) for r in st if r["status"] in ("alias_pubchem", "alias_zinc")]
C.write_atomic(pa.Table.from_pylist(al), C.OUT + "/crossref/alias.parquet")
stats = dict(items=N, facets_kept=len(facets), facets_total=sum(json.loads(i["facets_total_by_kind"])["source_record"] for i in items), truncated_items=sum(i["facets_truncated"] for i in items),
             bytes=sum(i["n_bytes"] for i in items), by_split=dict(collections.Counter(i["split"] for i in items)), held_keys=len(held), alias_rows=len(al), recipe_code_sha256=code_sha, seconds=round(time.time() - T0, 1))
C.write_json(stats, C.OUT + "/stats_build.json"); print(json.dumps(stats))
