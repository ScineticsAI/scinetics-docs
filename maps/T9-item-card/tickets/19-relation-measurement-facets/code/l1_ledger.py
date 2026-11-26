"""T9-19 ledger: one state per L1 record of the four groups; denominator = v2 catalog `records` (explicit path in t919.py).
State of a record = its R3 status when that is not `candidate`, else the B1 ledger state (rendered / duplicate_row / truncated_cap / truncated_budget / screen_text13 / screen_secret).
Checks: each record_id exactly once; counts per group equal the catalog; epistasis records of unreadable units are counted from the catalog (no record ids exist).
Duplicate keys are errors, not last-wins. Output OUT/ledger/ledger.json (+ ledger/final/<group>.parquet)."""
import collections, glob, json, os, sys
import pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t919 as T
R = T.OUT + "/resolve"; out = {}; tot_cat = tot_led = 0
G = {"jglaser-binding-affinity": ("jg_status", ["ligand_affinity"]), "open-alphaseq": ("aseq_status", ["aseq"]), "protein-epistasis": ("epi_status", ["stab"]), "bindingdb": ("bdb_status", ["bdb_measure"])}
for g, (stf, kinds) in G.items():
    cat = T.catalog(g); cat_n = sum(int(r["records"]) for r in cat)
    st = pq.read_table(f"{R}/{stf}.parquet"); ids = st["record_id"].to_pylist(); status = st["status"].to_pylist(); detail = st["detail"].to_pylist()
    assert len(set(ids)) == len(ids), "duplicate record_id in resolve status of " + g
    b1 = {}
    for k in kinds:
        for f in sorted(glob.glob(f"{T.OUT}/ledger/{k}/b*.parquet")):
            t = pq.read_table(f)
            for r, s, it in zip(t["record_id"].to_pylist(), t["state"].to_pylist(), t["item_id"].to_pylist()):
                if r in b1: raise SystemExit("duplicate key in B1 ledger: " + r)
                b1[r] = (s, it)
    held = set(pq.read_table(f"{T.OUT}/part/bdb_measure_held/stereo_layer_held.parquet")["record_id"].to_pylist()) if g == "bindingdb" else set()
    final = []; cnt = collections.Counter()
    for r, s, d in zip(ids, status, detail):
        if s == "candidate" and r in held: s2, it = "stereo_layer_held", ""
        elif s == "candidate":
            if r not in b1: raise SystemExit("candidate without B1 state: " + r)
            s2, it = b1.pop(r)
        else: s2, it = s, ""
        final.append((r, s2, it, d)); cnt[s2] += 1
    if b1: raise SystemExit("B1 ledger has %d records that are not candidates, e.g. %s" % (len(b1), next(iter(b1))))
    unread = 0
    if g == "protein-epistasis":
        u = pq.read_table(f"{R}/epi_unreadable_units.parquet"); unread = sum(u["records"].to_pylist())
        if unread: cnt["source_unreadable_unit"] += unread
    n = len(ids) + unread
    out[g] = dict(catalog_records=cat_n, ledger_records=n, difference=cat_n - n, states=dict(cnt), represented=cnt.get("rendered", 0))
    tot_cat += cat_n; tot_led += n
    T.write_atomic(pa.table({"record_id": [f[0] for f in final], "state": [f[1] for f in final], "item_id": [f[2] for f in final], "detail": [f[3] for f in final]}), f"{T.OUT}/ledger/final/{g}.parquet")
out["total"] = dict(catalog_records=tot_cat, ledger_records=tot_led, difference=tot_cat - tot_led)
T.write_json(out, T.OUT + "/ledger/ledger.json"); print(json.dumps(out, indent=1))
assert tot_cat == tot_led
