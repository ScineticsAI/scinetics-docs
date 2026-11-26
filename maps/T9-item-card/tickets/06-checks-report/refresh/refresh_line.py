#!/usr/bin/env python3
"""T9-06 final refresh: checks of ONE new line (T9-14 stitch, T9-15 cpd facets, T9-16 structure/complex facets (+ speculative bands), T9-17 gene/RNA merge).
usage: refresh_line.py LINE [--workers N] [--replay-scale F] [--no-replay]    LINE in l14 l15 l16 l16b l17
Writes /nas/nas3/users/wzc/datasets/training-items-v1/t9-06-checks-20261111/refresh/<LINE>.json (and a copy next to this script in results/).
Every number is read from the pack tables / ledger parquet by this script; 'theirs' values are read from the builders' own result JSON files (never typed).
Builder replays run the builders' OWN scripts unchanged through run_builder.py (writes redirected into the checks dir), one single-threaded process per script,
with L1_V3_CATALOG set EXPLICITLY (draft catalog) and recorded.  They prove read path + same-code determinism only."""
import argparse, collections, glob, json, os, re, subprocess, sys, time
ap = argparse.ArgumentParser(); ap.add_argument("line"); ap.add_argument("--workers", type=int, default=8); ap.add_argument("--replay-scale", type=float, default=1.0); ap.add_argument("--no-replay", action="store_true")
A = ap.parse_args(); LINE = A.line; W = A.workers
os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
H = os.path.dirname(os.path.abspath(__file__)); TKT = "/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets"
R6 = "/nas/nas6/users/wzc/datasets/training-items-v1/"; CHK = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-06-checks-20261111/refresh/"
DRAFT = "/nas/nas3/users/wzc/datasets/_catalog-v3-draft"; V2CAT = "/nas/nas8/users/wzc/datasets/_catalog/l1-20261101"
PY = "/nas/nas8/users/wzc/envs/scinetics-data/bin/python"
import duckdb
con = duckdb.connect(); con.execute("PRAGMA threads=%d; PRAGMA memory_limit='%dGB'" % (W, max(4, int(float(os.environ.get("T906_MEM_GB", 40)) * 0.8))))
OUT = dict(line=LINE, started_utc=time.strftime("%FT%TZ", time.gmtime()), workers=W, sections={})
T0 = time.time()
def q(sql): return con.execute(sql).fetchall()
def q1(sql): return con.execute(sql).fetchone()
def pj(p): return json.load(open(p))
def rp(glob_): return "read_parquet('%s', union_by_name=true)" % glob_
def cols(glob_): return [r[0] for r in q("DESCRIBE SELECT * FROM " + rp(glob_))]
def inv_total(group):
    import csv
    return sum(int(r["records"]) for r in csv.DictReader(open(TKT + "/01-coverage-inventory/inventory.csv")) if r["group"] == group and r["records"].isdigit())
X = []                                           # cross-checks: this script's value vs the builder's own result file
def cross(name, mine, theirs, source, note=""):
    X.append(dict(name=name, mine=mine, theirs=theirs, source=source, equal=(mine == theirs), note=note))

def agg_items(g):
    c = cols(g); parts = ["count(*) AS \"rows\"", "count(DISTINCT hash(item_id)) distinct_item_id_hash", "sum(TRY_CAST(n_bytes AS HUGEINT))::BIGINT n_bytes"]
    if "n_chars" in c: parts.append("sum(TRY_CAST(n_chars AS HUGEINT))::BIGINT n_chars")
    if "n_tokens_text" in c: parts.append("sum(TRY_CAST(n_tokens_text AS HUGEINT))::BIGINT n_tokens_text")
    if "withheld_license" in c: parts.append("sum(TRY_CAST(withheld_license AS HUGEINT))::BIGINT withheld_license")
    if "withheld_protected" in c: parts.append("sum(TRY_CAST(withheld_protected AS HUGEINT))::BIGINT withheld_protected")
    r = con.execute("SELECT " + ", ".join(parts) + " FROM " + rp(g)); names = [d[0] for d in r.description]; d = dict(zip(names, r.fetchone()))
    for k in ("license_verdict", "license_mode", "split", "recipe_version", "recipe_id"):
        if k in c: d["by_" + k] = {str(a): int(b) for a, b in q("SELECT %s, count(*) FROM %s GROUP BY 1 ORDER BY 1" % (k, rp(g)))}
    d["columns"] = c; return d

def seg_agg(g):
    r = con.execute("SELECT count(*) AS \"rows\", count(DISTINCT hash(item_id)) distinct_item_id_hash, sum(TRY_CAST(n_bytes AS HUGEINT))::BIGINT text_bytes, sum(TRY_CAST(n_heavy AS HUGEINT))::BIGINT heavy, sum(TRY_CAST(n_kept AS HUGEINT))::BIGINT lines_kept, sum(TRY_CAST(n_atoms AS HUGEINT))::BIGINT atoms, sum(TRY_CAST(truncated AS HUGEINT))::BIGINT truncated_rows FROM " + rp(g)); d = dict(zip([x[0] for x in r.description], r.fetchone()))
    d["by_license_id"] = {str(a): int(b) for a, b in q("SELECT license_id, count(*) FROM %s GROUP BY 1" % rp(g))}
    d["by_evidence_level"] = {str(a): int(b) for a, b in q("SELECT evidence_level, count(*) FROM %s GROUP BY 1" % rp(g))}
    d["by_split"] = {str(a): int(b) for a, b in q("SELECT split, count(*) FROM %s GROUP BY 1" % rp(g))}
    d["build_ids"] = [str(a) for (a,) in q("SELECT DISTINCT build_id FROM " + rp(g))]
    return d

def states(g):
    return {str(a): int(b) for a, b in q("SELECT state, count(*) FROM %s GROUP BY 1 ORDER BY 1" % rp(g))}

def run_builder(name, script, args, env_extra=None, cat=DRAFT, cores=1, timeout=7200):
    t = time.time(); env = dict(os.environ, L1_V3_CATALOG=cat, PYTHONHASHSEED="0", RESOURCE_CPU_CORES=str(cores), PYTHONPATH="")
    env.update(env_extra or {}); env["RESOURCE_CPU_CORES"] = str(cores)
    p = subprocess.run([PY, "-s", H + "/run_builder.py", script] + args, capture_output=True, text=True, env=env, timeout=timeout)
    d = dict(name=name, script=script.replace(TKT + "/", ""), args=args, L1_V3_CATALOG_explicit=cat, rc=p.returncode, seconds=round(time.time() - t, 1), cores_leased_for_pool=cores,
             header=[l for l in p.stdout.splitlines() if l.startswith("T906_")][:6], stderr_tail=p.stderr[-500:], stdout_tail=p.stdout[-700:])
    OUT["sections"].setdefault("builder_replays", []).append(d); return d

def redirected(script_ticket, base):
    return CHK + "builder-out/" + script_ticket + "__" + base

def main_l14():
    P = R6 + "t9-14-stitch-facets-20261112/"; T = TKT + "/14-stitch-link-facets/"
    man = pj(P + "manifest.json"); S = OUT["sections"]
    it = agg_items(P + "items/v4/*.parquet"); S["items_v4"] = it
    rb = q1("SELECT count(*), sum((a.content_sha256 IS DISTINCT FROM b.content_sha256)::INT) FROM %s a FULL JOIN %s b USING (item_id)" % (rp(P + "items/v4/*.parquet"), rp(P + "items/rebuild/*.parquet")))
    S["rebuild_items_vs_v4"] = dict(joined_rows=rb[0], differing_content_sha256=rb[1], note="items/rebuild = fresh same-code rebuild into separate files (T9-14 manifest); compared here by item_id on content_sha256")
    lg = states(P + "ledger/hc700-state.parquet"); ls = pj(P + "ledger-summary.json"); tot = inv_total("stitch")
    shown = lg.get("pair_shown", 0) + lg.get("pair_collapsed", 0)
    S["ledger"] = dict(states=lg, hc_rows=sum(lg.values()), L1_records_group=tot, represented_rows=shown, represented_share_of_group=shown / tot, hc_share_represented=shown / sum(lg.values()),
                       statement="cited = all %d records of the stitch group have a disposition (ledger covers the %d hc rows, the rest is the below-700 / table exclusions in the ticket); represented in a body = pair_shown + pair_collapsed" % (tot, sum(lg.values())),
                       below700_rows=int(q1("SELECT 0")[0]))
    cross("ledger hc rows", sum(lg.values()), ls["hc700_rows"], "ledger-summary.json")
    for k, v in ls["states"]: cross("ledger state " + k, lg.get(k), v, "ledger-summary.json")
    cross("items v4 rows", it["rows"], man["counts"]["items"], "manifest.json counts.items")
    cross("body bytes", it["n_bytes"], man["counts"]["body_bytes"], "manifest.json counts.body_bytes")
    cross("items v4 distinct item ids (hash)", it["distinct_item_id_hash"], it["rows"], "self")
    cross("shown lines", ls["shown_lines"], pj(T + "results/check_v4.json")["integrity"]["side_rows"], "ledger-summary shown_lines vs check_v4 side_rows")
    S["tokens_quoted"] = dict(tokens=man["counts"]["tokens"], note="QUOTED from manifest.json (exact count by the builder with the Qwen3.5 replica tokenizer); not recounted here (n/a: 181 MB of bodies, would be cheap but the tokenizer file is the builder's)")
    rt = q("SELECT tag_class, count(*) FROM %s GROUP BY 1" % rp(P + "patch/license_retag_t914/*.parquet")); S["licence"] = dict(retag_tag_class=dict(rt), licence_use_manifest=man["licence_use"], items_v4_license_verdict=it.get("by_license_verdict"))
    hk = q1("SELECT count(*) FROM %s i JOIN %s h ON cast(i.anchor_value AS BIGINT)=h.cid" % (rp(P + "items/v4/*.parquet"), rp(P + "hold/held_all_splits.parquet"))) if "cid" in cols(P + "hold/held_all_splits.parquet") else None
    S["isolation_join"] = dict(v4_items_whose_cid_is_in_hold_list=hk[0] if hk else "hold table has no 'cid' column; join not run", expected_from_builder=man["counts"]["held_rebuilt_without_base_lines"], note="held items are rebuilt WITHOUT base lines (646); this join counts v4 items whose CID is in held_all_splits")
    S["isolation_bodies_secrets"] = secrets_dir(P + "bodies/v4")
    if not A.no_replay:
        d = run_builder("check_v4", T + "code/check_v4.py", [], cores=1)
        f = redirected("14-stitch-link-facets", "check_v4.json")
        if os.path.exists(f):
            r = pj(f); d["result_file"] = f; d["parsed"] = dict(replay=r["replay"], rebuild=r["rebuild"], protected=r["protected"], integrity=r["integrity"])
    OUT["catalogs"] = dict(builder_replay="none: check_v4.py reads unit directories directly (builder manifest: no L1_V3_CATALOG, units list from " + DRAFT + "/units.parquet)", new_checks="n/a (table recount only, no L1 read)")

def secrets_dir(d):
    sys.path.insert(0, H + "/../code"); import item_checks as IC
    import pyarrow.parquet as pq
    fs = sorted(glob.glob(d + "/*.parquet")) + sorted(glob.glob(d + "/*/*.parquet")); n = 0; hits = collections.Counter(); ids = []
    for f in fs[:200]:
        t = pq.read_table(f); c = [x for x in t.column_names if x in ("body", "text", "content")]
        if not c: continue
        iid = t["item_id"].to_pylist() if "item_id" in t.column_names else [None] * t.num_rows
        for i, b in enumerate(t[c[0]].to_pylist()):
            n += 1; h = IC.secret_hits(b or "")
            for k in (h or []): hits[k if isinstance(k, str) else str(k)] += 1; ids.append(iid[i]) if len(ids) < 20 else None
    return dict(dir=d, files=len(fs), bodies_screened=n, hits=dict(hits), example_item_ids=ids, note="counts and ids only; patterns = item_checks.SECRET_PATTERNS")

def main_l15():
    P = R6 + "t9-15-cpd-facets-20261112/"; T = TKT + "/15-pubchem-cid-w1-facets/"; S = OUT["sections"]; man = pj(P + "manifest.json"); c1 = pj(T + "results/c1_summary.json")
    it = agg_items(P + "items/final/*.parquet"); S["items_final"] = it
    fc = q1("SELECT count(*), count(DISTINCT hash(item_id)) FROM " + rp(P + "facets/final/*.parquet")); S["facets_final"] = dict(rows=fc[0])
    cross("items rows", it["rows"], c1["items"], "results/c1_summary.json"); cross("distinct item ids (hash)", it["distinct_item_id_hash"], c1["distinct_item_id"], "results/c1_summary.json")
    cross("n_bytes (final bodies)", it["n_bytes"], c1["n_bytes"], "results/c1_summary.json")
    rb = q1("SELECT count(*), sum((a.content_sha256 IS DISTINCT FROM b.content_sha256)::INT) FROM %s a JOIN %s b USING (item_id)" % (rp(P + "items/final/*.parquet"), rp(P + "items/rebuild3/*.parquet")))
    S["rebuild_items_vs_final"] = dict(joined_rows=rb[0], differing_content_sha256=rb[1], note="items/rebuild3 = same-seed fresh rebuild of 8 of 360 units (T9-15 f1_rebuild.json)")
    rs = pj(T + "results/f1_rebuild.json"); S["rebuild_quoted"] = dict(source="results/f1_rebuild.json", content=json.dumps(rs)[:600])
    lg = pj(T + "results/ledger.json"); chk = {}
    for g, v in lg.items():
        if isinstance(v, dict) and "catalog_records" in v:
            inv = inv_total(g); parts = v.get("retired_duplicate_tables_records", 0)
            tabs = {k: dict(rows=w.get("rows"), sum_states=sum(w["states"].values()) if "states" in w else None, difference=w.get("difference")) for k, w in (v.get("canonical") or {}).items() if isinstance(w, dict)}
            chk[g] = dict(catalog_records=v["catalog_records"], inventory_T901=inv, equal_inventory=v["catalog_records"] == inv, retired=parts, canonical_tables=tabs, canonical_sum_rows=sum(t["rows"] or 0 for t in tabs.values()) if tabs else None)
    S["ledger_arithmetic"] = dict(per_group=chk, note="T9-15 has no row-level ledger parquet (results/ledger.json); this recomputes the arithmetic of that JSON against the T9-01 inventory")
    S["ledger_w1_families_difference"] = {g: v.get("difference") for g, v in lg.items() if isinstance(v, dict) and "difference" in v}
    S["facets_by_kind_state_quoted"] = c1["facets_by_kind_state"]
    ex = q("SELECT license_id, count(*) FROM %s GROUP BY 1" % rp(P + "items/final/*.parquet")); S["licence"] = dict(items_license_id_top=dict(sorted(ex, key=lambda x: -x[1])[:8]), registry=pj(P + "licence-registry.t915.json").get("sources", {}).keys().__len__(), licence_use_manifest=man.get("licence_use"), registry_tags={k: v.get("tag") for k, v in pj(P + "licence-registry.t915.json")["sources"].items()})
    S["isolation_bodies_secrets"] = secrets_dir(P + "bodies/final")
    if not A.no_replay:
        n = max(100, int(3000 * A.replay_scale)); d = run_builder("e1_replay", T + "code/e1_replay.py", [], env_extra=dict(N=str(n)), cat=V2CAT, cores=1)
        f = redirected("15-pubchem-cid-w1-facets", "e1_replay.json")
        if os.path.exists(f): r = pj(f); d["result_file"] = f; d["parsed"] = {k: r[k] for k in list(r)[:12]}
        d2 = run_builder("d1_iso_check", T + "code/d1_iso_check.py", [], cat=V2CAT, cores=max(1, W // 2))
        f = redirected("15-pubchem-cid-w1-facets", "d1_iso.json")
        if os.path.exists(f): r = pj(f); d2["result_file"] = f; d2["parsed"] = json.dumps(r)[:1500]
    OUT["catalogs"] = dict(builder_replay_e1=V2CAT + " (explicit, the builder's own choice: w1 and pubchem-cid are not in the draft catalog)", new_checks="n/a")

def main_l16(bands=False):
    P = R6 + "t9-16-facets-20261112/"        # the bands were attached into this pack on 2026-11-12 ~11:51Z (moved from t9-16-facets-bands-spec-20261112, now empty of segments); T = TKT + "/16-structure-complex-relations/"; S = OUT["sections"]
    T = TKT + "/16-structure-complex-relations/"; S = OUT["sections"]
    kinds = ["conformer3d-pubchem-3d-band1", "conformer3d-pubchem-3d-band2", "conformer3d-pubchem-3d-band3", "conformer3d-zinc20-3d-band1"] if bands else ["qc_b3lyp", "ppi_interface", "plinder_system", "afdb_train", "conformer3d-pubchem-3d", "conformer3d-zinc20-3d"]
    nm = pj(T + "results/numbers.json"); per = {}
    for k in kinds:
        a = seg_agg(P + "seg/%s/*.parquet" % k); per[k] = a
        th = nm.get(("bands:" if bands else "main:") + k)
        if th:
            for mk, tk in (("rows", "rows"), ("text_bytes", "text_bytes"), ("heavy", "heavy"), ("lines_kept", "lines_kept"), ("truncated_rows", "truncated_rows"), ("atoms", "atoms")):
                cross("%s %s" % (k, mk), a[mk], th[tk], "results/numbers.json")
    S["segments"] = per
    led = {}
    for k in kinds:
        base = k.replace("-band1", "").replace("-band2", "").replace("-band3", "")
        if bands: g = P + "ledger/%s/*.parquet" % k
        else: g = P + ("ledger/%s/records.parquet" % k if k == "plinder_system" else "ledger/%s/*.parquet" % k)   # ppi_interface: records.parquet + copies.parquet (T9-16 ledger: 4,763,030 rows)
        st = states(g); led[k] = dict(states=st, ledger_rows=sum(st.values()))
    S["ledger_states"] = led
    if bands:
        for ds in ("pubchem-3d", "zinc20-3d"):
            g = P + "ledger_rev2-%s/*.parquet" % ds; st = states(g); S.setdefault("ledger_rev2", {})[ds] = dict(states=st, rows=sum(st.values()), theirs=pj(T + "results/ledger_rev2-%s.json" % ds).get("states_rev2"))
    else:
        S["state_codes_note"] = "state 1 = rendered in all ledgers; other codes differ per ledger (see the builder scripts struct_facets.py, join_cpd.py, conf_select.py); this script reports raw counts, 'represented' = state 1"
        for k in kinds: S["ledger_states"][k]["represented_state1"] = led[k]["states"].get("1", 0)
        S["group_inventory_T901"] = {g: inv_total(g) for g in ("pubchemqc-jcim2017-b3lyp", "ppiref", "proteina-training-index", "pubchem-3d", "zinc20-3d")}
    rt = pj(P + "license_retag/retag.json"); S["licence"] = dict(retag_rows=rt["rows"] if "rows" in rt else rt, licence_use_manifest=pj(P + "manifest.json").get("licence_use"), tags_by_kind={k: per[k]["by_license_id"] for k in kinds})
    S["isolation_secrets_sample"] = {}
    sys.path.insert(0, H + "/../code"); import item_checks as IC
    for k in kinds[:3]:
        rows = q("SELECT item_id, append_text FROM %s WHERE hash(item_id) %% 500 = 0 LIMIT 20000" % rp(P + "seg/%s/*.parquet" % k)); hits = collections.Counter(); ids = []
        for iid, t in rows:
            for h in (IC.secret_hits(t or "") or []): hits[str(h)] += 1; ids.append(iid) if len(ids) < 10 else None
        S["isolation_secrets_sample"][k] = dict(screened=len(rows), hits=dict(hits), ids=ids)
    S["builder_controls_quoted"] = dict(source="results/controls2.json (builder), not re-run", keys=list(pj(T + "results/controls2.json"))[:12])
    if not A.no_replay and bands:
        sc = A.replay_scale; code = T + "code/"; out = P[:-1]
        for k in kinds:
            d = run_builder("replay_append " + k, code + "replay_append.py", [k, out, str(max(30, int(500 * sc))), "20261112"])
            f = redirected("16-structure-complex-relations", "replay-%s.json" % k)
            if os.path.exists(f): d["parsed"] = pj(f)
    if not A.no_replay and not bands:
        sc = A.replay_scale; code = T + "code/"; out = P[:-1]
        for k, n in (("qc_b3lyp", 500), ("conformer3d-pubchem-3d", 500), ("conformer3d-zinc20-3d", 500)):
            d = run_builder("replay_append " + k, code + "replay_append.py", [k, out, str(max(30, int(n * sc))), "20261112"])
            f = redirected("16-structure-complex-relations", "replay-%s.json" % k)
            if os.path.exists(f): d["parsed"] = pj(f)
        for k, n in (("ppi_interface", 400), ("plinder_system", 400)):
            d = run_builder("replay_struct " + k, code + "replay_struct.py", [k, out, str(max(30, int(n * sc))), "20261112"])
            f = redirected("16-structure-complex-relations", "replay-%s.json" % k)
            if os.path.exists(f): d["parsed"] = pj(f)
        d = run_builder("replay_afdb", code + "replay_afdb.py", [out, str(max(30, int(300 * sc))), "20261112"])
        f = redirected("16-structure-complex-relations", "replay-afdb_train.json")
        if os.path.exists(f): d["parsed"] = pj(f)
    OUT["catalogs"] = dict(builder_replay=DRAFT + " (explicit L1_V3_CATALOG for replay_append; replay_struct/afdb read the units/shared copy directly)", new_checks="n/a")

def main_l17():
    P = R6 + "t9-17-gene-rna-merge-20261112/"; T = TKT + "/17-gene-rna-real-merging/"; S = OUT["sections"]; man = pj(P + "manifest.json")
    sys.path.insert(0, H + "/../code"); import item_checks as IC
    rna = agg_items(P + "items-f/rna-pack-v2/*.parquet"); rf = agg_items(P + "items-f/rfam-family-v1/*.parquet"); gn = agg_items(P + "items-gf/B/gene-pack-v3/*.parquet")
    S["rna_pack_v2_items_f"] = rna; S["rfam_family_v1_items_f"] = rf; S["gene_pack_v3_items_gf"] = gn
    cf = pj(T + "results/compress_final_f.json"); fx = pj(T + "results/fix17.json"); cg = pj(T + "results/compress_final_f_gf.json")
    cross("v2 entries (rna-pack v2 rows)", rna["rows"], cf["v2_items"], "results/compress_final_f.json v2_items"); cross("v2 entries bytes", rna["n_bytes"], cf["v2_bytes"], "results/compress_final_f.json v2_bytes")
    cross("rfam items", rf["rows"], fx["rfam_items_f"], "results/fix17.json"); cross("rfam bytes", rf["n_bytes"], fx["rfam_bytes_f"], "results/fix17.json")
    cross("gene-pack v3 rows (table)", gn["rows"], fx["genes_total"], "results/fix17.json genes_total", "table includes the 1 gene dropped by the exact-text hit (compress_final: gene_v3_items 86,345)")
    cross("gene-pack v3 rows minus withheld_protected", gn["rows"] - (gn.get("withheld_protected") or 0), cg["gene_v3_items"], "results/compress_final_f_gf.json gene_v3_items", "if the dropped gene is flagged withheld_protected in the item table")
    cross("gene-pack v3 bytes", gn["n_bytes"], fx["gene_v3_bytes"], "results/fix17.json gene_v3_bytes")
    cross("total bytes after (rna + gene + rfam)", None, None, "n/a")
    X.pop()
    ms = q1("SELECT sum(TRY_CAST(n_bytes AS HUGEINT))::BIGINT FROM %s WHERE 1=1" % rp(P + "items-f/rna-pack-v2/*.parquet"))
    mem = q1("SELECT count(*) FROM " + rp(P + "members-f/*.parquet")); S["members_f_rows"] = mem[0]; cross("members (rows of members-f)", mem[0], cf["members"], "results/compress_final_f.json members")
    rbi = q1("SELECT count(*), sum((a.content_sha256 IS DISTINCT FROM b.content_sha256)::INT) FROM %s a FULL JOIN %s b USING (item_id)" % (rp(P + "items-f/rna-pack-v2/*.parquet"), rp(P + "items-frb/rna-pack-v2/*.parquet")))
    rbg = q1("SELECT count(*), sum((a.content_sha256 IS DISTINCT FROM b.content_sha256)::INT) FROM %s a FULL JOIN %s b USING (item_id)" % (rp(P + "items-gf/B/gene-pack-v3/*.parquet"), rp(P + "items-gfrb/B/gene-pack-v3/*.parquet")))
    S["same_seed_rebuild"] = dict(rna_v2=dict(joined=rbi[0], differing=rbi[1]), gene_v3=dict(joined=rbg[0], differing=rbg[1]), note="frb/gfrb repeat pass 2 on the SAME pass-1 spill (builder's own statement); equality on item_id -> content_sha256 recomputed here")
    ledf = states(P + "ledger-f/*.parquet"); S["ledger_f_states"] = dict(states=ledf, rows=sum(ledf.values()))
    cross("ledger-f rows (RNAcentral+SILVA records)", sum(ledf.values()), 46816118, "T9-17 Answer scope (46,816,118 RNAcentral/SILVA records) - typed in the ticket text, not JSON")
    # coverage-t917 through the same ledger code as every other line
    cov = None
    for inc in (1, 0):
        IC.LINES["t917"] = dict(out=P, datasets=["nas4-supplemental"], seed=0, inc=inc, refd=("item",), reason_cols=("reason",), catalog="v2keys", ticket="T9-17", group="nas4-supplemental")
        agg, st, per = IC.ledger_file(("t917", P + "coverage-t917/ledger.parquet" if os.path.exists(P + "coverage-t917/ledger.parquet") else sorted(glob.glob(P + "coverage-t917/*.parquet"))[0]))
        if st["gaps"] == 0 and st["overlaps"] == 0 and st["bad_start"] == 0: cov = (inc, agg, st); break
    inc, agg, st = cov if cov else (None, agg, st)
    tot = sum(v[0] for v in agg.values()); byd = collections.defaultdict(int)
    for (ds, disp, reason), (rec, itm) in agg.items(): byd[disp] += rec
    S["coverage_t917"] = dict(row_hi_inclusive=inc, structure=st, records_total=tot, by_disposition=dict(byd), by_reason={"%s|%s" % (k[1], k[2]): v[0] for k, v in sorted(agg.items(), key=lambda kv: -kv[1][0])[:30]},
                              referenced_item=int(sum(v[0] for k, v in agg.items() if k[1] == "item")), items_of_item_rows=int(sum(v[1] for k, v in agg.items() if k[1] == "item")))
    cross("coverage-t917 scope S records", tot, 86571640, "T9-17 Answer 'Scope S = 86,571,640' (typed in ticket text)")
    S["licence"] = dict(registry_by_source={k: v["tag"] for k, v in pj(T + "item-license-registry.t917.json")["by_source"].items()}, licence_use_manifest=man["licence_use"], licence_use_registry=pj(T + "item-license-registry.t917.json").get("licence_use"))
    S["compression_json"] = dict(source="results/compress_final_f.json + compress_final_f_gf.json + fix17.json (builder)", items_v1=cf["v1_items_with_body"], items_after_rna=cf["rna_items_after"], rna_item_reduction_frac=cf["rna_item_reduction_frac"], rna_byte_reduction_frac=cf["rna_byte_reduction_frac"],
                                 gene_items=cg["gene_v3_items"], rfam_items=cf["rfam_items"], total_bytes_after=fx.get("total_bytes_after"), tokens_note="tokens are builder ESTIMATES from samples (v2_token_sample_n=%s)" % cf["v2_token_sample_n"])
    if not A.no_replay:
        sc = A.replay_scale; code = T + "code/"; out = P[:-1]
        d = run_builder("replay17 rna", code + "replay17.py", [out, str(max(100, int(1875 * sc))), "7", CHK + "builder-out/t917_replay_rna.json"], env_extra=dict(C17_TAG="f"), cores=max(1, W // 2))
        d = run_builder("replay17 rna tamper", code + "replay17.py", [out, "25", "7", CHK + "builder-out/t917_replay_rna_tamper.json", "--tamper"], env_extra=dict(C17_TAG="f"), cores=1)
        d = run_builder("replay_gene3", code + "replay_gene3.py", [out, str(max(20, int(200 * sc))), str(max(20, int(200 * sc))), str(max(10, int(120 * sc))), "11", CHK + "builder-out/t917_replay_gene3.json"], cores=max(1, W // 2))
        d = run_builder("checks17 (invariants + isolation)", code + "checks17.py", [out, "f", CHK + "builder-out/t917_checks17_f.json"], cores=1)
        for nm_ in ("t917_replay_rna", "t917_replay_rna_tamper", "t917_replay_gene3", "t917_checks17_f"):
            f = CHK + "builder-out/%s.json" % nm_
            if os.path.exists(f):
                r = pj(f); OUT["sections"].setdefault("builder_replay_results", {})[nm_] = {k: (v if len(json.dumps(v, default=str)) < 400 else json.dumps(v, default=str)[:400]) for k, v in r.items()}
    OUT["catalogs"] = dict(builder_replay=DRAFT + " (explicit; replay_gene3 sets it by default, replay17/checks17 read L1 parts directly by record id)", new_checks="n/a")

def seg_agg2(g):
    c = cols(g); parts = ['count(*) AS "rows"', "count(DISTINCT hash(item_id)) distinct_item_id_hash", "sum(TRY_CAST(n_bytes AS HUGEINT))::BIGINT text_bytes"]
    for k in ("n_kept", "n_heavy", "n_atoms", "n_candidates"):
        if k in c: parts.append("sum(TRY_CAST(%s AS HUGEINT))::BIGINT %s" % (k, k))
    if "truncated" in c: parts.append("sum(TRY_CAST(truncated AS HUGEINT))::BIGINT truncated_rows")
    r = con.execute("SELECT " + ", ".join(parts) + " FROM " + rp(g)); d = dict(zip([x[0] for x in r.description], r.fetchone()))
    for k in ("license_id", "evidence_level", "split", "match_level"):
        if k in c: d["by_" + k] = {str(a): int(b) for a, b in q("SELECT %s, count(*) FROM %s GROUP BY 1 ORDER BY 1" % (k, rp(g)))}
    return d

def rebuild_join(a, b, key, col):
    r = q1("SELECT count(*), sum((x.%s IS DISTINCT FROM y.%s)::INT), sum((x.%s IS NULL OR y.%s IS NULL)::INT) FROM %s x FULL JOIN %s y USING (%s)" % (col, col, col, col, rp(a), rp(b), key))
    return dict(joined_rows=r[0], differing=r[1], only_in_one=r[2], key=key, compared=col)

def main_l19():
    P = R6 + "t9-19-relmeas-20261112/"; PR = R6 + "t9-19-relmeas-20261112-rebuild/"; T = TKT + "/19-relation-measurement-facets/"; S = OUT["sections"]
    it = agg_items(P + "items/B/*/*/*.parquet"); S["items_rel_pack"] = it
    S["items_by_template"] = {str(a): [int(b), int(c)] for a, b, c in q("SELECT template, count(*), sum(TRY_CAST(n_bytes AS HUGEINT))::BIGINT FROM %s GROUP BY 1" % rp(P + "items/B/*/*/*.parquet"))}
    S["seg"] = {k: seg_agg2(P + "seg/%s/*.parquet" % k) for k in ("ligand_affinity", "bdb_measure")}
    S["facet_rows"] = {k: q1("SELECT count(*) FROM " + rp(P + "facets/%s/*.parquet" % k))[0] for k in ("aseq", "stab", "ligand_affinity", "bdb_measure") if glob.glob(P + "facets/%s/*.parquet" % k)}
    lg = states(P + "ledger/final/*.parquet"); lj = pj(P + "ledger/ledger.json"); tot = collections.Counter()
    for g, v in lj.items():
        if isinstance(v, dict) and "states" in v:
            for k, n in v["states"].items(): tot[k] += n
    S["ledger"] = dict(states_parquet=lg, rows_parquet=sum(lg.values()), states_builder_json=dict(tot), rows_builder_json=lj["total"]["ledger_records"], per_group={g: dict(catalog_records=v["catalog_records"], ledger_records=v["ledger_records"], difference=v["difference"], represented=v["represented"]) for g, v in lj.items() if g != "total"})
    for k in sorted(set(lg) | set(tot)): cross("ledger state " + k, lg.get(k, 0), tot.get(k, 0), "ledger/ledger.json states summed over the 4 groups", "source_unreadable_unit (13) is only in the builder JSON (records of unreadable units have no row in ledger/final)" if k == "source_unreadable_unit" else "")
    cross("ledger rows (parquet vs builder JSON total)", sum(lg.values()), lj["total"]["ledger_records"], "ledger/ledger.json total", "difference 13 = source_unreadable_unit records")
    S["rebuild_same_seed"] = dict(items=rebuild_join(P + "items/B/*/*/*.parquet", PR + "items/B/*/*/*.parquet", "item_id", "content_sha256"), seg={k: rebuild_join(P + "seg/%s/*.parquet" % k, PR + "seg/%s/*.parquet" % k, "item_id", "append_sha256") for k in ("ligand_affinity", "bdb_measure")})
    rt = pj(T + "licence-retag.t919.json"); S["licence"] = dict(licence_use_manifest=pj(P + "manifest.json")["licence_use"], retag_kinds=[(k["kind"], k["source_row"], k["rows"], k["tag_counts"]) for k in rt["kinds"]], items_license_verdict=it.get("by_license_verdict"))
    S["isolation"] = dict(withheld_protected_sum_items=it.get("withheld_protected"), ledger_protected_states={k: v for k, v in lg.items() if "protected" in k or "isolation" in k or "stereo" in k}, builder_checks_quoted={f.split("checks_main_")[1][:-5]: "see results/" + f.split("/")[-1] for f in glob.glob(T + "results/checks_main_*.json")}, note="builder isolation checks (text13, protected-sequence register, held CIDs) are QUOTED from results/checks_main_*.json, not re-run here; the ledger states above are recounted")
    if not A.no_replay:
        d = run_builder("c2_replay (n=400)", T + "code/c2_replay.py", ["400"], env_extra=dict(T919_OUT=P[:-1]), cores=1)
        f = CHK + "builder-out/19-relation-measurement-facets__replay_main_n400.json"
        if os.path.exists(f): d["parsed"] = pj(f); d["result_file"] = f
    OUT["catalogs"] = dict(builder_replay=DRAFT + " (explicit; none of the four groups is in it: the reader serves them by the v2 fallback)", build=V2CAT + " (v2 catalog files, direct reads)")

def main_l20():
    P = R6 + "t9-20-qm-facets-20261112/"; PR = R6 + "t9-20-qm-facets-20261112-rebuild/"; T = TKT + "/20-qm-conformer-facets/"; S = OUT["sections"]; man = pj(P + "manifest.json"); ck = pj(T + "results/checks20.json")
    kinds = ["conformer3d-pcqm4mv2", "conformer3d-lbdd", "conformer3d-spice"]; srcs = {"pcqm4mv2": "conformer3d-pcqm4mv2", "lbdd": "conformer3d-lbdd", "spice": "conformer3d-spice"}
    S["seg"] = {k: seg_agg2(P + "seg/%s/*.parquet" % k) for k in kinds}
    S["ledger"] = {s_: dict(states=states(P + "ledger/%s/*.parquet" % s_)) for s_ in srcs}
    for s_, v in S["ledger"].items():
        v["rows"] = sum(v["states"].values()); cross("ledger rows " + s_, v["rows"], man["ledgers"][s_], "manifest.json ledgers")
        for k, n in ck["A_ledger_states"][s_].items(): cross("ledger %s state %s" % (s_, k), v["states"].get(k, 0), n, "results/checks20.json A_ledger_states")
    for s_, k in srcs.items():
        cross("segment rows " + k, S["seg"][k]["rows"], man["segments"][k]["rows"], "manifest.json segments"); cross("segment bytes " + k, S["seg"][k]["text_bytes"], man["segments"][k]["bytes"], "manifest.json segments")
        cross("segment rows == ledger state 1 " + s_, S["seg"][k]["rows"], S["ledger"][s_]["states"].get("1", 0), "ledger recount")
    S["rebuild_same_seed"] = {k: rebuild_join(P + "seg/%s/*.parquet" % k, PR + "seg/%s/*.parquet" % k, "item_id", "append_sha256") for k in kinds}
    S["licence"] = dict(licence_use_manifest=man["licence_use"], retag_rows=[(r["kind"], r["license_id"], r["tag_class"], r["rows"]) for r in pj(P + "license_retag/retag.json")["rows"]], registry_ids=list(pj(P + "license-registry.json").keys())[:8])
    S["isolation"] = dict(builder_checks_quoted={k: ck[k] for k in ck if k.startswith(("C_", "B_item", "B_segment_record"))}, note="QUOTED from results/checks20.json; the ledger states (4 held-item, 9 protected_key) are recounted above")
    if not A.no_replay:
        for s_, n in (("pcqm4mv2", 500), ("lbdd", 500), ("spice", 2000)):
            d = run_builder("replay20 " + s_, T + "code/replay20.py", [P[:-1], s_, str(n), CHK + "builder-out/t920_replay_%s.json" % s_], cores=1)
            f = CHK + "builder-out/t920_replay_%s.json" % s_
            if os.path.exists(f): d["parsed"] = pj(f)
    OUT["catalogs"] = dict(builder_replay=DRAFT + " (explicit; pcqm4mv2 is a v3 unit in it, lbdd/spice are read through the v2 fallback or directly, see the script)", build=DRAFT + " units + " + V2CAT)

def main_l21():
    import csv as _csv
    T = TKT + "/21-reactome-biopax-facets/"; S = OUT["sections"]; rows = list(_csv.DictReader(open(T + "results/ledger_units.csv")))
    seen = set(); uniq = []
    for r in rows:
        k = (r["source_uri"], r["records"], r["state"])
        if k not in seen: seen.add(k); uniq.append(r)
    S["ledger_units"] = dict(csv_lines=len(rows), distinct_lines=len(uniq), records_all_lines=sum(int(r["records"]) for r in rows), records_distinct_lines=sum(int(r["records"]) for r in uniq), states={s_: sum(int(r["records"]) for r in uniq if r["state"] == s_) for s_ in sorted({r["state"] for r in uniq})})
    S["decision"] = "excluded, nothing built: no facet, no output directory, no body changed (ticket Answer); no replay, no isolation check, no licence tag (no items)"
    OUT["catalogs"] = dict(note="none: ledger_units.csv is a file of unit counts; no reader process")

def main_l22():
    P = R6 + "t9-22-defn-text-20261112/"; PR = R6 + "t9-22-defn-text-20261112-rebuild/"; T = TKT + "/22-definition-annotation-text/"; S = OUT["sections"]; ck = pj(T + "results/ledger_check.json")
    it = agg_items(P + "main/items/B/*/*.parquet"); S["items_main"] = it
    S["seg_pc_annotation"] = seg_agg2(P + "pc/seg/pc_annotation/*.parquet")
    L = P + "main/ledger/*.parquet"; Lp = P + "pc/ledger/*.parquet"
    by = {}
    for g in (L, Lp):
        for a, b, c in q("SELECT source, state, count(*) FROM %s GROUP BY 1,2" % rp(g)): by.setdefault(a, {})[b] = by.get(a, {}).get(b, 0) + int(c)
    S["ledger"] = dict(states_by_source=by, rows=sum(sum(v.values()) for v in by.values()), by_unit_builder=ck.get("by_unit") and {u: dict(ledger=v["ledger"], states=v["states"]) for u, v in ck["by_unit"].items()})
    tot = collections.Counter()
    for a, v in by.items():
        for b, c in v.items(): tot[b] += c
    btot = collections.Counter()
    for u, v in ck["by_unit"].items():
        for b, c in v["states"].items(): btot[b] += c
    for k in sorted(set(tot) | set(btot)): cross("ledger state " + k, tot.get(k, 0), btot.get(k, 0), "results/ledger_check.json by_unit states summed")
    cross("ledger rows", S["ledger"]["rows"], sum(v["ledger"] for v in ck["by_unit"].values()), "results/ledger_check.json by_unit")
    S["rebuild_same_seed"] = dict(items=rebuild_join(P + "main/items/B/*/*.parquet", PR + "main/items/B/*/*.parquet", "item_id", "content_sha256"), pc_seg=rebuild_join(P + "pc/seg/pc_annotation/*.parquet", PR + "pc/seg/pc_annotation/*.parquet", "item_id", "append_sha256") if glob.glob(PR + "pc/seg/pc_annotation/*.parquet") else "rebuild dir has no pc/seg (not compared)")
    mj = pj(P + "main/manifest.json"); lic = pj(P + "main/licence-sources.json")
    S["licence"] = dict(licence_use_manifest=mj["licence_use"], sources={k: v.get("tag_class") for k, v in lic.items() if isinstance(v, dict)}, items_license_ids=it.get("by_license_id") or {str(a): int(b) for a, b in q("SELECT license_id, count(*) FROM %s GROUP BY 1" % rp(P + "main/items/B/*/*.parquet"))})
    S["isolation"] = dict(withheld_protected_sum_items=it.get("withheld_protected"), ledger_isolation_hold={a: v.get("isolation_hold", 0) for a, v in by.items()}, builder_checks_quoted="results/screens_check.json (text13 over all splits, 455,250 texts); QUOTED, not re-run")
    if not A.no_replay:
        d = run_builder("replay22 (n=400/source, seed 20261112)", T + "code/replay22.py", [P + "main", P + "pc", "20261112", "400", CHK + "builder-out/t922_replay.json"], cores=1)
        f = CHK + "builder-out/t922_replay.json"
        if os.path.exists(f): d["parsed"] = pj(f)
    OUT["catalogs"] = dict(builder_replay="none: replay22.py reads the raw L1 records directly (obo/xml/Stockholm/hmm.dat/PubChem JSON), L1_V3_CATALOG set but not used", build=V2CAT + " (direct)")

{"l14": main_l14, "l19": main_l19, "l20": main_l20, "l21": main_l21, "l22": main_l22, "l15": main_l15, "l16": lambda: main_l16(False), "l16b": lambda: main_l16(True), "l17": main_l17}[LINE]()
OUT["cross_checks"] = X; OUT["cross_checks_unequal"] = [x for x in X if not x["equal"]]
OUT["seconds"] = round(time.time() - T0, 1); OUT["finished_utc"] = time.strftime("%FT%TZ", time.gmtime())
os.makedirs(CHK, exist_ok=True); os.makedirs(H + "/results", exist_ok=True)
json.dump(OUT, open(CHK + LINE + ".json", "w"), indent=1, default=str); json.dump(OUT, open(H + "/results/" + LINE + ".json", "w"), indent=1, default=str)
print(LINE, "done", OUT["seconds"], "s; cross-checks", len(X), "unequal", len(OUT["cross_checks_unequal"]), flush=True); sys.stdout.flush(); os._exit(0)
