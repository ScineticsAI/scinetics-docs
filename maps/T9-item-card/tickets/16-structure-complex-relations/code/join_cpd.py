"""Join rendered facet rows to compound-pack items, apply screens, write the segment and the ledger.
usage: join_cpd.py KIND WORK OUT [shard_index shard_count]
KIND = qc_b3lyp: raw rows OUT-or-WORK/raw/qc/*.parquet (cid, record_id, ordinal, inchikey, text, n_atoms, n_heavy, n_kept, state, reason)
Inputs: WORK/idx/cpd_items.parquet (cpd_index.py). Output: OUT/seg/<KIND>/part-<shard>.parquet, OUT/ledger/<KIND>/part-<shard>.parquet,
OUT/stats/<KIND>-<shard>.json.
Ledger states (one per source record): 1 rendered, 2 bad_record, 3 no_item (cid not a compound-pack item), 4 isolation_hold_item (item held by T9-05 protected-molecule patch),
 5 duplicate_anchor (another record of the same CID is rendered), 6 screen_text13 (protected text hit, facet dropped), 7 screen_secret (secret pattern, facet dropped),
 8 protected_inchikey (record InChIKey in the protected register but item not in the held set), 9 cid_inchikey_conflict (connectivity block of the record InChIKey differs from the item key of the same CID: not rendered).
Segment column match_level: full (all three blocks equal) or connectivity-only (stereo/isotope blocks differ).
Screens: text13 (screen-v1 Screener, exact hits drop the facet), secret patterns (counts only), protected full InChIKey of the record itself."""
import duckdb, glob, json, os, re, sys, time
import pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t16lib as L
sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
from ops.pool_mvp_v1 import screen_v1 as S

kind, work, out = sys.argv[1:4]
si = int(sys.argv[4]) if len(sys.argv) > 4 else int(os.environ.get("RESOURCE_SHARD_INDEX", 0))
sc = int(sys.argv[5]) if len(sys.argv) > 5 else int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
CFG = {"qc_b3lyp": dict(raw=out + "/raw/qc/*.parquet", ev=3, lic="pubchemqc-b3lyp", ds="pubchemqc-jcim2017-b3lyp")}[kind]
SECRET = [re.compile(p, re.I) for p in [r"BEGIN [A-Z ]*PRIVATE KEY", r"\b(password|passwd|pwd|secret|api[_-]?key|token)\s*[=:]\s*\S", r"\bAKIA[0-9A-Z]{16}\b", r"bearer\s+[A-Za-z0-9+/=_-]{40,}"]]
NBK = 16
con = duckdb.connect(); os.makedirs(work + "/_tmp/p%d" % os.getpid(), exist_ok=True); con.execute("PRAGMA temp_directory='%s/_tmp/p%d'" % (work, os.getpid())); con.execute("PRAGMA threads=%s; PRAGMA memory_limit='%s'" % (os.environ.get("T916_THREADS", 4), os.environ.get("T916_MEM", "16GB")))
prot = set(r[0] for r in con.execute("SELECT inchikey FROM read_parquet('%s/patch/isolation_hold/protected_keys.parquet')" % L.CPD).fetchall())
SC = S.Screener(S.B + "/screen-v1")
os.makedirs(out + "/seg/" + kind, exist_ok=True); os.makedirs(out + "/ledger/" + kind, exist_ok=True); os.makedirs(out + "/stats", exist_ok=True)
for b in range(NBK):
    if b % sc != si:
        continue
    fseg = "%s/seg/%s/part-%02d.parquet" % (out, kind, b); fled = "%s/ledger/%s/part-%02d.parquet" % (out, kind, b)
    if os.path.exists(fseg) and os.path.exists(fled):
        continue
    t0 = time.time()
    rows = con.execute("""SELECT r.record_id, r.ordinal, r.cid, r.inchikey, r.text, r.n_atoms, r.n_heavy, r.n_kept, r.state, i.item_id, i.base_sha256, i.split, i.held, i.recipe_version, i.inchikey ik_item,
         row_number() OVER (PARTITION BY r.cid ORDER BY r.record_id) rk
         FROM read_parquet('%s') r LEFT JOIN read_parquet('%s/idx/cpd_items.parquet') i ON i.cid = r.cid WHERE r.cid %% %d = %d""" % (CFG["raw"], work, NBK, b)).fetchall()
    led, seg = [], []
    st = {}
    for rid, od, cid, ik, text, na, nh, nk, state, item_id, bsha, split, held, rv, ik_item, rk in rows:
        if state != "ok": s = 2
        elif item_id is None: s = 3
        elif held: s = 4
        elif rk > 1: s = 5
        elif ik in prot: s = 8
        elif ik and ik_item and ik[:14] != ik_item[:14]: s = 9      # the record's molecule (connectivity block) differs from the pack item of the same CID
        else:
            s = 1
            r = SC.text(text)
            if r is not None and r[0] == "HIT_EXACT": s = 6
            elif any(p.search(text) for p in SECRET): s = 7
        st[s] = st.get(s, 0) + 1
        led.append((rid, s))
        if s == 1:
            seg.append(dict(item_id=item_id, anchor_ns="pubchem_cid", anchor_value=str(cid), kind=kind, base_sha256=bsha.hex() if isinstance(bsha, (bytes, bytearray)) else bsha, base_recipe="cpd-pack",
                            base_recipe_version=str(rv), append_text=text, append_sha256=L.sha256_hex(text), n_bytes=len(text.encode()), split=split, evidence_level=CFG["ev"],
                            license_id=CFG["lic"], src_dataset=CFG["ds"], src_record_id=rid, match_level=('full' if ik == ik_item else 'connectivity-only'), n_atoms=na, n_heavy=nh, n_kept=nk, truncated=bool(nh > L.MAX_HEAVY), build_id=L.BUILD_ID, seed=L.SEED))
    pq.write_table(pa.Table.from_pylist(seg) if seg else pa.table({"item_id": pa.array([], pa.string())}), fseg + ".tmp", compression="zstd"); os.replace(fseg + ".tmp", fseg)
    pq.write_table(pa.table({"record_id": [a for a, _ in led], "state": pa.array([b_ for _, b_ in led], pa.int8())}), fled + ".tmp", compression="zstd"); os.replace(fled + ".tmp", fled)
    json.dump(dict(bucket=b, states=st, rows=len(rows), seconds=round(time.time() - t0, 1)), open("%s/stats/%s-%02d.json" % (out, kind, b), "w"))
    print(b, len(rows), st, round(time.time() - t0, 1), flush=True)
