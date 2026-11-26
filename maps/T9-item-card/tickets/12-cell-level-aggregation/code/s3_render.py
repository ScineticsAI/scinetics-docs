#!/usr/bin/env python3
"""T9-12 stage 3: render items (expr-pack v1 / expr-gene v1 / run-qc v1) from the stage 1/2 summaries, screen every body (all splits), write item / facet / patch tables.
usage: s3_render.py OUT [--part exp|gene|run] ; always rebuilds the tables of the part it is asked for (no skip of existing output)."""
import os, sys
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"; os.execv(sys.executable, [sys.executable, "-s"] + sys.argv)
import json, glob, time, collections, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
import aelib as A
from ops.pool_mvp_v1 import screen_v1 as S

OUT = sys.argv[1]
PART = sys.argv[sys.argv.index("--part") + 1] if "--part" in sys.argv else "exp"
LIM = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
RC = {p: A.sha(open(os.path.join(HERE, "aelib.py"), "rb").read()) for p in ("exp", "gene", "run")}
SC = S.Screener(S.B + "/screen-v1")
LIC = {k: v for k, v in A.LICENSES.items()}
SNS = {"ae_gene": "ensembl_gene"}      # split, exposure group and parent id of a gene summary follow the gene entity (same bucket as the gene pack)


def W(path, tbl):
    os.makedirs(os.path.dirname(path), exist_ok=True); tmp = path + f".tmp{os.getpid()}"; pq.write_table(tbl, tmp, compression="zstd"); os.replace(tmp, path)


def screen(body):
    """-> list of (channel, result, evidence) and whether any HIT_EXACT"""
    r = SC.screen_body(body)
    return r, [x for x in r if x[1] == "HIT_EXACT"]


def build(kind, anchors, render, ns, recipe, lic_src, rc, extra=lambda a: {}):
    items = []; facets = []; patch = []; stats = collections.Counter(); ch = collections.Counter()
    for a in anchors:
        body, kept, tot = render(a)
        iid = f"B:{ns}:{a}"
        if not kept: stats["no_facets"] += 1; items.append(dict(item_id=iid, _empty=True)); continue
        res, hits = screen(body)
        for c, r_, _ in res: ch[(c, r_)] += 1
        # facet-level screen only when an item-level exact hit exists
        drop = set(); events = []
        if hits:
            for f in kept:
                fr, fh = screen(f.text)
                if fh: drop.add(f.kind); events += [(f.kind, x[0], x[2]) for x in fh]
            stats["item_exact_hit"] += 1
            if not drop: drop = {f.kind for f in kept}; events.append(("*", hits[0][0], hits[0][2]))
        row = dict(item_id=iid, logical_id=iid, item_type="B", anchor_ns=ns, anchor_value=a, provenance="rendered", recipe_id=recipe[0], recipe_version=recipe[1], recipe_code_sha256=rc,
                   content_sha256=A.sha(body), n_chars=len(body), n_bytes=len(body.encode("utf-8")), facets_total_by_kind=json.dumps(tot["totals"], sort_keys=True), facets_kept_by_kind=json.dumps(tot["kept"], sort_keys=True),
                   facets_truncated=bool(tot["truncated"]), withheld_protected=0, withheld_license=0, evidence_best=min(f.evidence for f in kept), evidence_worst=max(f.evidence for f in kept),
                   license_id=LIC[lic_src], license_ids=json.dumps([LIC[lic_src]]), split=A.split_of(SNS.get(ns, ns), a), exposure_group=f"ent:{SNS.get(ns, ns)}:{a}", parent_ids=json.dumps([f"{SNS.get(ns, ns)}:{a}"]), build_id=A.BUILD_ID, build_seed=A.SEED,
                   license_verdict="ALLOW", license_mode="item-layer registry; desk-approved, licence text not verified", n_facets=len(kept), body=body)
        row.update(extra(a))
        refs_total = collections.OrderedDict()
        for i, f in enumerate(kept):
            for rf in f.refs: refs_total[(rf["unit"], rf["role"])] = rf
            facets.append(dict(item_id=iid, facet_idx=i, facet_kind=f.kind, facet_key=f.key, l1_dataset=A.DATASET, refs_json=json.dumps(f.refs, sort_keys=True), n_records_summarised=sum(r_["row_hi"] - r_["row_lo"] for r_ in f.refs),
                               shown_ordinals_json=json.dumps(f.shown), rule_id=f.rule, evidence_level=f.evidence, license_id=LIC[lic_src], state="rendered", fragment_sha256=A.sha(f.text), fragment_chars=len(f.text)))
        row["n_records_summarised"] = int(sum(r_["row_hi"] - r_["row_lo"] for r_ in refs_total.values())); row["n_units_cited"] = len({k[0] for k in refs_total})
        items.append(row)
        if drop:
            body2, kept2, tot2 = render(a, drop=tuple(drop))
            patch.append(dict(item_id=iid, dropped_kinds=json.dumps(sorted(drop)), events=json.dumps(events), status="rewritten" if kept2 else "core_withheld", new_content_sha256=A.sha(body2) if kept2 else None, new_body=body2 if kept2 else None,
                              new_n_facets=len(kept2), split=row["split"], rescreen=json.dumps([x[1] for x in screen(body2)[0]] if kept2 else [])))
    return items, facets, patch, stats, ch


def main():
    t0 = time.time(); inp = A.Inputs(OUT)
    print("missing inputs", dict(inp.missing), flush=True)
    seen = {}
    for u in inp.U:      # a duplicate (experiment, kind, variant) key is an error, never last-wins
        if u["group"] == "change-seq": continue
        kk = (u["exp"], u["kind"], u["variant"])
        if kk in seen: raise ValueError(f"duplicate unit key {kk}: {seen[kk]} and {u['key']}")
        seen[kk] = u["key"]
    base = f"{OUT}/{'items_smoke' if LIM else 'items'}/{PART}"
    if PART == "exp":
        anchors = sorted(inp.E)
        items, facets, patch, stats, ch = build("exp", anchors, lambda a, drop=(): A.render_exp(a, inp.E[a], inp, drop), "ae_exp", A.R_EXP, "expression-atlas", RC["exp"],
                                                 extra=lambda a: dict(mode=inp.E[a]["mode"]))
    elif PART == "gene":
        G, n_sc = A.build_gene_tables(inp)
        print("genes", len(G), "single-cell experiments", n_sc, flush=True)
        anchors = sorted(G)
        items, facets, patch, stats, ch = build("gene", anchors, lambda a, drop=(): A.render_gene(a, G[a], n_sc, inp.sym, drop), "ae_gene", A.R_GENE, "expression-atlas", RC["gene"])
        stats["n_single_cell_experiments_used"] = n_sc
    else:
        by = collections.defaultdict(list)
        for p in sorted(glob.glob(f"{OUT}/s1/fastq/*.json")):
            j = json.load(open(p)); by[j["run"]].append(j)
        anchors = sorted(by)
        items, facets, patch, stats, ch = build("run", anchors, lambda a, drop=(): A.render_run(a, by[a], drop), "sra_run", A.R_RUN, "change-seq", RC["run"])
    if LIM: keep = set(i["item_id"] for i in items[:LIM]); items = [i for i in items if i["item_id"] in keep]; facets = [f for f in facets if f["item_id"] in keep]; patch = [p for p in patch if p["item_id"] in keep]
    empty = [i["item_id"] for i in items if i.get("_empty")]
    items = [i for i in items if not i.get("_empty")]
    ns = {"exp": "ae_exp", "gene": "ae_gene", "run": "sra_run"}[PART]
    if items:
        keys = list(items[0].keys())
        W(f"{base}/items.parquet", pa.Table.from_pylist(items, schema=None))
        W(f"{base}/facets.parquet", pa.Table.from_pylist(facets))
    if patch: W(f"{base}/patch_isolation_hold.parquet", pa.Table.from_pylist(patch))
    prot = dict(text13_grams=int(len(SC.G)), text13_items=int(len(SC.npi)), molecules_canonical=len(SC.can), molecules_flat=len(SC.ik), seq_sha256=len(SC.sha), seq_kmers=int(len(SC.KH)), pdb_ids=len(SC.pdb))
    st = dict(part=PART, protected_set_sizes=prot, recipe_code_sha256=RC[PART], items=len(items), facets=len(facets), patch=len(patch), empty_items=len(empty), stats=dict(stats), screen_channels={f"{k[0]}|{k[1]}": v for k, v in sorted(ch.items())}, secs=round(time.time() - t0, 1),
              items_sha256=A.sha(open(f"{base}/items.parquet", "rb").read()) if items else None, body_sha256_all=A.sha("\n".join(i["content_sha256"] for i in items)), facets_sha256_all=A.sha("\n".join(f["fragment_sha256"] + f["item_id"] + str(f["facet_idx"]) for f in facets)))
    os.makedirs(os.path.dirname(base), exist_ok=True); json.dump(st, open(f"{base}.stats.json", "w"), indent=1, sort_keys=True); print(json.dumps(st)[:1500], flush=True)


if __name__ == "__main__":
    main()
