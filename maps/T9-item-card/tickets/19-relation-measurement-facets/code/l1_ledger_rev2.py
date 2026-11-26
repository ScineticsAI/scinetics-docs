"""T9-19 ledger revision 2 (the first revision, ledger/final in the main root, stays as it was): the records that the isolation register held in the main build (states protected_sequence,
protected_molecule, isolation_hold_item) take the state of the released run: B1 ledger state of the released run if they were candidates (rendered -> rendered_released), else their released R3 status.
Everything else keeps its main state, including stereo_layer_held. Checks: each held record is covered exactly once; per-group sums equal the catalog; difference 0.
Run with T919_OUT=<released root>. Output <released root>/ledger/ledger_rev2.json and ledger/final-rev2/<group>.parquet."""
import collections, glob, json, os, sys
import pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t919 as T
O = T.OUT; M = T.MAIN; out = {}; tot_cat = tot = 0
G = {"jglaser-binding-affinity": ("jg", ["ligand_affinity"]), "protein-epistasis": ("epi", ["stab"]), "bindingdb": ("bdb", ["bdb_measure"]), "open-alphaseq": (None, [])}
for g, (sub, kinds) in G.items():
    cat_n = sum(int(r["records"]) for r in T.catalog(g)); m = pq.read_table(f"{M}/ledger/final/{g}.parquet").to_pylist()
    new = {}
    if sub:
        st = pq.read_table(f"{O}/resolve/{sub}_status.parquet"); rs = dict(zip(st["record_id"].to_pylist(), st["status"].to_pylist()))
        b1 = {}; held = set(pq.read_table(f"{O}/part/bdb_measure_held/stereo_layer_held.parquet")["record_id"].to_pylist()) if sub == "bdb" else set()
        for k in kinds:
            for f in glob.glob(f"{O}/ledger/{k}/b*.parquet"):
                t = pq.read_table(f)
                for r, s, it in zip(t["record_id"].to_pylist(), t["state"].to_pylist(), t["item_id"].to_pylist()):
                    assert r not in b1, "duplicate key " + r
                    b1[r] = (s, it)
        for r, s in rs.items():
            if s == "candidate" and r in held: s2, it = "stereo_layer_held", ""    # still held (BindingDB connectivity-only matches)
            elif s == "candidate": s2, it = b1.pop(r); s2 = "rendered_released" if s2 == "rendered" else s2
            else: s2, it = s, ""
            new[r] = (s2, it)
        assert not b1, "released B1 ledger has non-candidates"
    final = []; cnt = collections.Counter(); changed = 0
    for row in m:
        if row["state"] in T.HOLD_STATES:
            assert row["record_id"] in new, "held record without released state: " + row["record_id"]
            s2, it = new[row["record_id"]]; changed += 1
            final.append((row["record_id"], s2, it, row["detail"]))
        else: final.append((row["record_id"], row["state"], row["item_id"], row["detail"]))
    for r in final: cnt[r[1]] += 1
    unread = 13 if g == "protein-epistasis" else 0     # records of unreadable units (counted from the catalog, see ledger.json of the main root)
    n = len(final) + unread; cnt["source_unreadable_unit"] += unread
    assert len(new) == changed, (g, len(new), changed)
    out[g] = dict(catalog_records=cat_n, ledger_records=n, difference=cat_n - n, held_by_register_in_main=changed, states=dict(cnt), represented=cnt.get("rendered", 0) + cnt.get("rendered_released", 0), rendered_released=cnt.get("rendered_released", 0))
    tot_cat += cat_n; tot += n
    T.write_atomic(pa.table({"record_id": [f[0] for f in final], "state": [f[1] for f in final], "item_id": [f[2] for f in final], "detail": [f[3] for f in final]}), f"{O}/ledger/final-rev2/{g}.parquet")
out["total"] = dict(catalog_records=tot_cat, ledger_records=tot, difference=tot_cat - tot)
T.write_json(out, O + "/ledger/ledger_rev2.json"); print(json.dumps(out, indent=1)); assert tot_cat == tot
