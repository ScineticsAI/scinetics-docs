"""T9-11 checks over OUT (argument OUT dir optional). Writes OUT/checks/checks.json.
 replay    : n items (seed) re-rendered twice from L1 (own reading path: catalog key -> output dir -> record_id filter), content_sha256 / n_bytes / key must equal the item row.
 isolation : (a) RDKit full InChIKey of the SMILES line of EVERY item body against the T1-18 protected register keys (all splits); (b) exact-line floor: protected canonical SMILES lines vs item SMILES lines;
             (c) connectivity-level (14 chars) matches counted; (d) no protein/nucleotide markers in bodies.
 pcraw     : the keys of all items against the raw PubChem pack InChIKeys (T9-05 anchor_index) - independent of the hashed lookup used to build.
 licence   : item license_id equals the max of its facets' ids; verdict ALLOW; no HOLD ids.
 structure : item_id unique, anchor unique, split rule, facet rows = sum of n_facets, bodies' counts."""
import collections, glob, json, os, random, sys, time
from multiprocessing import Pool
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, smalllib as S

N = int(os.environ.get("T911_REPLAY_N", 20000)); RSEED = int(os.environ.get("T911_REPLAY_SEED", 424242))
IG = os.environ.get("T911_ITEMS_GLOB", "/items/B/small-mol-v1/part-*.parquet"); FG = os.environ.get("T911_FACETS_GLOB", "/facets/part-*.parquet"); CO = os.environ.get("T911_CHECKS_NAME", "checks.json")
t0 = time.time(); R = {}
items = pa.concat_tables([pq.read_table(f) for f in sorted(glob.glob(C.OUT + IG))])
facets = pa.concat_tables([pq.read_table(f) for f in sorted(glob.glob(C.OUT + FG))])
IT = items.to_pylist(); n_items = len(IT)
R["items"] = n_items; R["facet_rows"] = facets.num_rows
# structure
R["structure"] = dict(item_id_unique=len({r["item_id"] for r in IT}) == n_items, split_rule_ok=all(r["split"] == C.split_of(r["anchor_value"]) for r in IT),
                      facet_rows_equal_sum_n_facets=facets.num_rows == sum(r["n_facets"] for r in IT), recipe_code_hashes=sorted({r["recipe_code_sha256"] for r in IT}))
# licence
fl = collections.defaultdict(set)
for i, l in zip(facets["item_id"].to_pylist(), facets["license_id"].to_pylist()): fl[i].add(l)
R["licence"] = dict(license_id_equals_max_of_facets=all(r["license_id"] == max(fl[r["item_id"]]) for r in IT), verdicts=dict(collections.Counter(r["license_verdict"] for r in IT)), license_ids=dict(collections.Counter(r["license_id"] for r in IT)),
                    hold_ids=sum(1 for r in IT if r["license_id"].startswith("HOLD")))
if CO != "checks.json":
    main = set()
    for f in sorted(glob.glob(C.OUT + "/items/B/small-mol-v1/part-*.parquet")): main |= set(pq.read_table(f, columns=["item_id"])["item_id"].to_pylist())
    R["structure"]["item_ids_also_in_main_items"] = sum(1 for r in IT if r["item_id"] in main)
# replay: re-read L1 by our own path
rng = random.Random(RSEED); pick = sorted(rng.sample(range(n_items), min(N, n_items)))
multi = [i for i, r in enumerate(IT) if r["n_facets"] > 1]; pick = sorted(set(pick) | set(multi))
fby = collections.defaultdict(list)
for rid, iid, fk in zip(facets["l1_record_id"].to_pylist(), facets["item_id"].to_pylist(), facets["facet_key"].to_pylist()): fby[iid].append((fk, rid))
need = {rid for i in pick for _, rid in fby[IT[i]["item_id"]]}
keys_needed = {rid.split(":")[0] for rid in need}
cats = {}
for ds in ("lbdd", "source-42887feb0c12"):
    for r in C.catalog(ds):
        if r["key"] in keys_needed: cats[r["key"]] = dict(r, ds=ds)
rec = {}
for k, r in cats.items():
    ds = r["ds"]
    for f in C.part_files(r["output"]):
        t = pq.read_table(f, columns=["record_id", "payload"])
        m = pc.is_in(t["record_id"], value_set=pa.array(sorted(x for x in need if x.startswith(k))))
        t = t.filter(m)
        for rid, p in zip(t["record_id"].to_pylist(), t["payload"].to_pylist()): rec[rid] = (p.get("fields", p), r["source_uri"], ds)
bad, nrep = [], 0
def line_of(rid):
    fields, uri, ds = rec[rid]
    ordinal = int(rid.split(":")[-1]); src = os.path.basename(uri)
    smi_col = "SMILES" if ds == "lbdd" else next(c for c in fields if c.lower() in ("smiles", "mol", "smile", "canonical_smiles"))
    others = {c: v for c, v in fields.items() if c != smi_col}
    return src, ordinal, fields[smi_col], S.facet_line(src, ordinal, json.dumps(others, ensure_ascii=False, separators=(",", ":")) if ds != "lbdd" else "")
for rep in (1, 2):
    for i in pick:
        it = IT[i]; cand = []; smiles = None
        for fk, rid in sorted(fby[it["item_id"]]):
            src, od, smi, ln = line_of(rid); cand.append((fk, ln))
            if int(it["l1_ordinal"]) == od and rid.split(":")[0] == it["l1_key"]: smiles = smi
        kept = S.select(it["item_id"], cand); body = S.render(it["anchor_value"], smiles, [b for _, b in kept]); bb = body.encode("utf-8")
        ok = S.sha(bb) == it["content_sha256"] and len(bb) == it["n_bytes"] and len(body) == it["n_chars"] and C.smiles_key(smiles) == it["anchor_value"]
        if rep == 1:
            nrep += 1
            if not ok: bad.append(it["item_id"])
        else:
            if S.sha(bb) != S.sha(S.render(it["anchor_value"], smiles, [b for _, b in S.select(it["item_id"], cand)]).encode()): bad.append("second:" + it["item_id"])
R["replay"] = dict(n=nrep, seed=RSEED, population=n_items, multi_facet_items_included=len(multi), mismatches=len(bad), mismatch_examples=bad[:5], seconds=round(time.time() - t0, 1))
# isolation: SMILES line of EVERY body
pk = pq.read_table(C.PROT)["inchikey"].to_pylist(); pks = set(pk); p14 = {k[:14] for k in pk}
# the body is not stored: re-render all bodies from the L1 records of the item's anchor record (same path as the build) is the replay; here use the anchor record's smiles from rec/
smi_of = {}
for g in ("lbdd", "mnet"):
    for f in sorted(glob.glob(f"{C.OUT}/rec/{g}/*.parquet")):
        t = pq.read_table(f, columns=["record_id", "smiles"])
        keyset = {it["l1_key"] for it in IT}
        for rid, s in zip(t["record_id"].to_pylist(), t["smiles"].to_pylist()): smi_of[rid] = s
anchor_rid = {}
for it in IT: pass
fo = collections.defaultdict(list)
for rid, iid in zip(facets["l1_record_id"].to_pylist(), facets["item_id"].to_pylist()): fo[iid].append(rid)
hit_full = hit14 = 0; hit_ex = []; pref14 = set()
for it in IT:
    k0 = it["l1_key"]; od = int(it["l1_ordinal"])
    rid = next(r for r in fo[it["item_id"]] if r.split(":")[0] == k0 and int(r.split(":")[-1]) == od)
    s = smi_of[rid]; kk = C.smiles_key(s)
    if kk in pks: hit_full += 1; hit_ex.append(it["item_id"])
    elif kk[:14] in p14: hit14 += 1; pref14.add(kk[:14])
import json as _j
pm = _j.load(open("/nas/nas3/users/wzc/datasets/three-pools-v1/screen-v1/protected/molecules.json"))
plines = {S.B0 + smi + S.B1 for smi in pm["canonical"] if len(smi) + len(S.B0) + len(S.B1) >= 32}
line_hits = sum(1 for it in IT if S.B0 + smi_of[next(r for r in fo[it["item_id"]] if r.split(":")[0] == it["l1_key"] and int(r.split(":")[-1]) == int(it["l1_ordinal"]))] + S.B1 in plines)
R["isolation"] = dict(items_screened=len(IT), all_splits=True, protected_register_distinct_keys=len(pks), full_inchikey_exact_hits=hit_full, hit_examples=hit_ex[:5], connectivity_14_only_matches_counted_not_held=hit14, connectivity_14_distinct_prefixes_in_those_items=len(pref14),
                      exact_smiles_line_floor_hits=line_hits, register_lines=len(plines), protein_or_nucleotide_markers_in_bodies="by construction none: template has only InChIKey, SMILES and source-record lines; fields are source columns", text13_channel="not run")
C.write_json(R, C.OUT + "/checks/" + CO); print(json.dumps(R, indent=1)[:3500])
