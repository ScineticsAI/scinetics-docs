"""T9-19 stage B1: render one anchor bucket of one kind (rerun-safe: skipped when the bucket's ledger file exists; ledger is written last).
usage: b1_build.py KIND   with RESOURCE_SHARD_INDEX/COUNT over the 64 buckets, Pool over RESOURCE_CPU_CORES. Needs PYTHONHASHSEED=0 (re-exec) for the screen-v1 text hash.
Appended kinds write seg/<kind>/b<NN>.parquet (spec columns) and facets rows; own-entry kinds write items/B/rel-pack-v1/<kind>/b<NN>.parquet and facets."""
import os, sys
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"; os.execv(sys.executable, [sys.executable, "-s"] + sys.argv)
import json, re, time, collections
from multiprocessing import Pool
import pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import t919 as T, relib as L
kind = sys.argv[1]; NBK = 64
KS = "_rel" if T.REL else ""     # released segment: kind names and page ids carry a marker, the main segments are not touched
PG = "r" if T.REL else ""
SECRET = [re.compile(p, re.I) for p in [r"BEGIN [A-Z ]*PRIVATE KEY", r"\b(password|passwd|pwd|secret|api[_-]?key|token)\s*[=:]\s*\S", r"\bAKIA[0-9A-Z]{16}\b", r"bearer\s+[A-Za-z0-9+/=_-]{40,}"]]
SC = None
CFG = {"ligand_affinity": dict(ds="jglaser-binding-affinity", lic="M03", ev=2), "bdb_measure": dict(ds="bindingdb", lic="C02", ev=1),
       "aseq": dict(ds="open-alphaseq", lic="M04", ev=2), "stab": dict(ds="protein-epistasis", lic="M05", ev=2)}[kind]
LICTAG = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/../licence-registry.t919.json"))["sources"][CFG["lic"]]["tag_class"]
STRICT = {"CLEAN_ALLOW": 0, "INTERNAL_RESEARCH_USER_APPROVED": 1}


def hit(text):
    r = SC.text(text)
    return (r is not None and r[0] == "HIT_EXACT") or any(p.search(text) for p in SECRET)


def screen_lines(header, kept, tail=""):
    """drop lines one at a time while the text is a text13 exact hit or has a secret pattern; returns (kept, dropped [(rk, reason)])"""
    drops = []; guard = 0
    def txt(ks): return header + "".join(l + "\n" for _, l in ks)
    while kept and hit(txt(kept)) and guard < 500:
        guard += 1; pick = None
        for j in range(len(kept)):
            if not hit(txt(kept[:j] + kept[j + 1:])): pick = j; break
        if pick is None: pick = len(kept) - 1
        rk, ln = kept[pick]; reason = "screen_secret" if any(p.search(ln) for p in SECRET) else "screen_text13"
        drops.append((rk, reason)); kept = kept[:pick] + kept[pick + 1:]
    return kept, drops


def do(b):
    global SC
    led_f = f"{T.OUT}/ledger/{kind}/b{b:02d}.parquet"
    if os.path.exists(led_f): return b, 0, "skip"
    if SC is None:
        from ops.pool_mvp_v1 import screen_v1 as S
        SC = S.Screener(S.B + "/screen-v1")
    t0 = time.time(); t = pq.read_table(f"{T.OUT}/part/{kind}/b{b:02d}.parquet").to_pylist()
    LED = []; FAC = []; SEG = []; ITM = []
    if kind in ("ligand_affinity", "bdb_measure"):
        by = collections.defaultdict(list)
        for r in t: by[r["cid"]].append(r)
        for cid in sorted(by):
            rs = by[cid]; item_id = rs[0]["item_id"]
            if kind == "ligand_affinity": rows = [(r["record_id"], L.line_ligand(r["seq"], r["affinity_uM"], r["neg_log10"])) for r in rs]
            else: rows = [(r["record_id"], L.line_bdb({k[2:] if k.startswith("c:") else k: v for k, v in r.items()}, r["level"])) for r in rs]
            lv = {r["record_id"]: r["level"] for r in rs}
            kept, drop = L.select_append(item_id, kind, rows)
            kept, sd = screen_lines(L.HDR[kind], kept)
            drop.update(dict(sd))
            for rk, _ in kept: LED.append((rk, "rendered", item_id))
            for rk, why in drop.items(): LED.append((rk, why, item_id))
            if not kept: continue
            text = L.render_append(kind, kept)
            levels = {lv[rk] for rk, _ in kept}
            for j, (rk, ln) in enumerate(kept): FAC.append((item_id, j, rk, L.sha(ln), lv[rk]))
            r0 = rs[0]
            SEG.append(dict(item_id=item_id, anchor_ns="pubchem_cid", anchor_value=str(cid), kind=kind + KS, base_sha256=r0["base_sha256"].lower(), base_recipe="cpd-pack", base_recipe_version=r0["base_recipe_version"],
                            append_text=text, append_sha256=L.sha(text), n_bytes=len(text.encode()), split=r0["split"], evidence_level=CFG["ev"] if "connectivity-only" not in levels else 2, license_id=LICTAG,
                            src_dataset=CFG["ds"], src_record_id=kept[0][0], n_candidates=len(rs), n_kept=len(kept), truncated=len(kept) < len(rs), match_level="connectivity-only" if levels == {"connectivity-only"} else ("mixed" if "connectivity-only" in levels else "full"),
                            build_id=T.BUILD_ID, seed=L.SEED))
        os.makedirs(f"{T.OUT}/seg/{kind}", exist_ok=True)
        T.write_atomic(pa.Table.from_pylist(SEG) if SEG else pa.table({"item_id": pa.array([], pa.string())}), f"{T.OUT}/seg/{kind}/b{b:02d}.parquet")
    else:
        by = collections.defaultdict(list)
        for r in t: by[r["anchor"]].append(r)
        ns = "aseq_seq" if kind == "aseq" else "stab_domain"
        for a in sorted(by):
            rs = by[a]
            if kind == "aseq":
                rs.sort(key=lambda r: (r["matalpha_sha"], r["matalpha_desc"] or "", r["record_id"]))
                lines = [(r["record_id"], L.aseq_line(r, a.startswith("seq:"))) for r in rs]
                mseq = next((r["mata_seq"] for r in rs if r["mata_seq"]), "")
                hdr = lambda p, n: L.aseq_header(a, mseq, p, n)
            else:
                rs.sort(key=lambda r: (r["src"], r["record_id"]))
                lines = [(r["record_id"], L.stab_line(os.path.basename(r["src"]).rsplit(".", 1)[0], json.loads(r["fields_json"]))) for r in rs]
                hdr = lambda p, n: L.stab_header(a, p, n)
            seen = {}; dup = []
            ul = []
            for rk, ln in lines:
                if ln in seen: dup.append(rk)
                else: seen[ln] = rk; ul.append((rk, ln))
            for rk in dup: LED.append((rk, "duplicate_row", ""))
            pages = L.pack_pages(ul, len(hdr(0, 1)) + 24); npg = len(pages)
            for pi, pg in enumerate(pages):
                item_id = "B:%s:%s#%s%d" % (ns, a, PG, pi); header = hdr(pi, npg)
                kept, sd = screen_lines(header, pg)
                for rk, why in sd: LED.append((rk, why, item_id))
                if not kept: continue
                body = header + "".join(l + "\n" for _, l in kept); bb = body.encode()
                for rk, _ in kept: LED.append((rk, "rendered", item_id))
                for j, (rk, ln) in enumerate(kept): FAC.append((item_id, j, rk, L.sha(ln), ""))
                ITM.append(dict(item_id=item_id, logical_id=item_id, item_type="B", anchor_ns=ns, anchor_value=a, chunk_idx=pi, n_chunks=npg, provenance="rendered", recipe_id="rel-pack", recipe_version=1,
                                template=kind + KS, recipe_code_sha256=L.RECIPE_SHA, content_sha256=L.sha(bb), n_chars=len(body), n_bytes=len(bb), facets_total_by_kind=json.dumps({kind: len(pg)}), facets_kept_by_kind=json.dumps({kind: len(kept)}),
                                facets_truncated=False, withheld_protected=len(sd), evidence_best=CFG["ev"], evidence_worst=CFG["ev"], license_id=LICTAG, license_ids=json.dumps([CFG["lic"]]), license_verdict=LICTAG, license_mode="t919-registry",
                                split=T.split_of(ns, a), exposure_group="ent:%s:%s" % (ns, a), parent_ids=json.dumps(["%s:%s" % (ns, a)]), build_id=T.BUILD_ID, build_seed=L.SEED, l1_dataset=CFG["ds"], l1_record_id=kept[0][0], n_facets=len(kept)))
        os.makedirs(f"{T.OUT}/items/B/rel-pack-v1/{kind}", exist_ok=True)
        T.write_atomic(pa.Table.from_pylist(ITM) if ITM else pa.table({"item_id": pa.array([], pa.string())}), f"{T.OUT}/items/B/rel-pack-v1/{kind}/b{b:02d}.parquet")
    T.write_atomic(pa.table({"item_id": [f[0] for f in FAC], "line_idx": pa.array([f[1] for f in FAC], pa.int32()), "record_id": [f[2] for f in FAC], "line_sha256": [f[3] for f in FAC], "match_level": [f[4] for f in FAC]}), f"{T.OUT}/facets/{kind}/b{b:02d}.parquet")
    T.write_atomic(pa.table({"record_id": [x[0] for x in LED], "state": [x[1] for x in LED], "item_id": [x[2] for x in LED]}), led_f)
    return b, len(t), "ok %.1fs" % (time.time() - t0)


if __name__ == "__main__":
    si, sc = int(os.environ.get("RESOURCE_SHARD_INDEX", 0)), int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
    cores = int(float(os.environ.get("RESOURCE_CPU_CORES", 2)))
    mine = [b for b in range(NBK) if b % sc == si]
    if os.environ.get("T919_LIMIT"): mine = mine[: int(os.environ["T919_LIMIT"])]
    rd_ = os.environ.get("RESOURCE_RUN_DIR", "."); t0 = time.time(); done = rows = 0
    with Pool(min(cores, len(mine))) as p:
        for b, n, st in p.imap_unordered(do, mine):
            done += 1; rows += n
            json.dump(dict(at=time.time(), completed=done, of=len(mine), rows=rows, elapsed=time.time() - t0, unit="buckets", throughput=rows / max(1e-9, time.time() - t0)), open(rd_ + "/metrics.json.tmp", "w")); os.replace(rd_ + "/metrics.json.tmp", rd_ + "/metrics.json")
            print(kind, b, n, st, flush=True)
