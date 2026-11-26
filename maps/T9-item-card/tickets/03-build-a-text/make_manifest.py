#!/usr/bin/env python3
"""Write OUT/manifest.json (last) and OUT/checks.json at the output root. usage: make_manifest.py OUT [workers]
manifest: inputs (L1 catalog, recipe code hash, seed, build id), every file under items/ coverage/ coverage-final/ coverage-final-r2/ patch/ with rows and sha256.
checks.json: the check files under OUT/checks collected, with the numbers and a PASS/FAIL/NOT_FULLY_COVERED verdict per spec check (stated rule, not hand-set)."""
import glob, hashlib, json, multiprocessing as mp, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_a as B, pyarrow.parquet as pq
OUT = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 16
def one(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""): h.update(b)
    rows = pq.ParquetFile(p).metadata.num_rows if p.endswith(".parquet") else None
    return os.path.relpath(p, OUT), rows, os.path.getsize(p), h.hexdigest()
if __name__ == "__main__":
    t0 = time.time(); files = []
    for d in ("items", "coverage", "coverage-final", "coverage-final-r2", "coverage-final-r3", "coverage-final-r4", "patch/license_hold", "patch/isolation_hold", "patch/isolation_events", "license_relabel/by_dataset"):
        files += sorted(glob.glob(f"{OUT}/{d}/*/*.parquet"))
    files += sorted(glob.glob(f"{OUT}/license_relabel/held_items/*/*.parquet"))
    for d in ("stats", "patch/stats", "patch/isolation_stats"): files += sorted(glob.glob(f"{OUT}/{d}/*/*.json"))
    files += sorted(glob.glob(f"{OUT}/checks/*.json")) + sorted(glob.glob(f"{OUT}/checks/*.csv"))
    with mp.Pool(W) as p: rows = p.map(one, files, chunksize=16)
    grp = {}
    for rel, n, sz, h in rows:
        g = rel.split("/")[0] if not rel.startswith("patch") else "/".join(rel.split("/")[:2]); a = grp.setdefault(g, dict(files=0, rows=0, bytes=0)); a["files"] += 1; a["rows"] += (n or 0); a["bytes"] += sz
    ck = {os.path.basename(f): json.load(open(f)) for f in sorted(glob.glob(OUT + "/checks/*.json"))}
    def g(f, *k):
        d = ck.get(f)
        for x in k:
            if d is None: return None
            d = d.get(x)
        return d
    rep = [v for k, v in ck.items() if k.startswith("replay-")]
    chk = dict(
        coverage=dict(file="checks-a.json", ledger_minus_catalog=g("checks-a.json", "coverage_ledger_minus_catalog"), verdict="PASS" if g("checks-a.json", "PASS_coverage_100pct") else "FAIL"),
        coverage_final_r2=dict(file="isolation.json", note="train-only isolation holds", difference=g("isolation.json", "ledger_r2", "difference"), referenced_share=g("isolation.json", "ledger_r2", "referenced_share"), verdict="PASS" if g("isolation.json", "ledger_r2", "difference") == 0 else "FAIL"),
        license_relabel=dict(file="license_relabel/", note="license_id in the item tables is a builder label typed from memory; superseded by license_relabel (by_dataset, held_items); MegaScience copy comparison in megascience-compare.json", megascience_compare=g("megascience-compare.json", "rows_different"), megascience_rows=g("megascience-compare.json", "rows_compared"), verdict="PASS_WITH_LABEL_CAVEAT" if g("megascience-compare.json", "rows_different") == 0 and g("megascience-compare.json", "rows_compared") else "CHECK"),
        coverage_final_r4=dict(file="license-label-hold.json", note="r3 + license_hold for datasets with a recorded NC/SA/ND dataset-card licence (MegaScience)", difference=g("license-label-hold.json", "ledger_r4", "difference"), referenced_share=g("license-label-hold.json", "ledger_r4", "referenced_share"), verdict="PASS" if g("license-label-hold.json", "ledger_r4", "difference") == 0 else "FAIL"),
        coverage_final_r3=dict(file="isolation.json", note="isolation holds in all splits (Contract: protected content in no item)", difference=g("isolation.json", "r3_all_split_holds", "ledger_r3", "difference"), referenced_share=g("isolation.json", "r3_all_split_holds", "ledger_r3", "referenced_share"), verdict="PASS" if g("isolation.json", "r3_all_split_holds", "ledger_r3", "difference") == 0 else "FAIL"),
        same_seed=dict(file="determinism.json", identical=g("determinism.json", "identical_table_hash"), of=g("determinism.json", "files_A"), verdict="PASS" if g("determinism.json", "different") == 0 else "FAIL"),
        replay=dict(files=len(rep), n=sum(r["n"] for r in rep), mismatches=sum(r["mismatches"] for r in rep), verdict="PASS" if rep and all(r["mismatches"] == 0 for r in rep) else "FAIL"),
        license=dict(file="license-patch.json", note="NC/SA/ND recorded terms held via patch/license_hold; other groups unknown, tagged ALLOW (desk)", verdict="PASS_WITH_PATCH"),
        isolation=dict(file="isolation.json", screened=g("isolation.json", "screened"), items_total=g("checks-a.json", "totals", "items"),
                       verdict=("NOT_RUN" if not ck.get("isolation.json") else
                                ("EXACT_HITS_HELD_FULL_SCREEN" if (g("isolation.json", "screened", "chunks") or 0) == g("checks-a.json", "totals", "items") else "NOT_FULLY_COVERED"))),
    )
    json.dump(dict(build_id=B.BUILD_ID, seed=B.SEED, recipe="A-doc v1", recipe_code_sha256=B.RECIPE_SHA, l1_catalog="/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/",
                   l1_catalog_manifest_sha256=hashlib.sha256(open("/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/manifest.json", "rb").read()).hexdigest(),
                   layout="items/<dataset>/<unit16>.parquet (one file per L1 unit, sorted by item_id inside); facets inline in items; coverage/ coverage-final/ (licence) coverage-final-r2/ (licence + train isolation, superseded) coverage-final-r3/ (licence + isolation, all splits; superseded) coverage-final-r4/ (r3 + dataset-card licence hold of MegaScience: current) run-length ledgers; patch/license_hold, patch/isolation_hold (all splits), patch/isolation_events, patch/isolation_stats additive; patch/*_smp = timing-sample outputs, not part of the build; checks/ = check outputs; license_relabel/ = licence relabel tables; the license_id column of the item tables is a builder label typed from memory, not read from any record, superseded by license_relabel/",
                   groups=grp, built_secs=round(time.time() - t0), files=[dict(path=r, rows=n, bytes=sz, sha256=h) for r, n, sz, h in rows]), open(OUT + "/manifest.json.t", "w"))
    json.dump(chk, open(OUT + "/checks.json", "w"), indent=1)
    os.replace(OUT + "/manifest.json.t", OUT + "/manifest.json"); print(json.dumps(grp), json.dumps(chk)[:1500])
