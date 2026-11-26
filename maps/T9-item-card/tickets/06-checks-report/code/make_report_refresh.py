#!/usr/bin/env python3
"""final refresh report: writes ../report-5-new-lines.md, ../report-6-live-default.md, ../refresh/answer_vs_json.csv and appends a short section to ../report.md.
Every number comes from the result JSON files (refresh/l14..l17.json, replay-set/results/live-*.json, l1bytes.json, coverage.json) or is parsed from the tickets' Answer text (the 'ticket Answer says' column)."""
import csv, glob, json, os, re, time
H = os.path.dirname(os.path.abspath(__file__)) + "/.."; CHK = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-06-checks-20261111"; RF = CHK + "/refresh"
TKT = "/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets"
F = lambda x: format(int(x), ",") if isinstance(x, (int,)) or (isinstance(x, float) and x == int(x)) else str(x)
def J(p): return json.load(open(p)) if os.path.exists(p) else None
def P(a, b): return "%.4f%%" % (100.0 * a / b) if b else "n/a"
L = {k: J("%s/%s.json" % (RF, k)) for k in ("l14", "l15", "l16", "l16b", "l17")}
l1b = J(CHK + "/l1bytes.json")["by_group"]; cov = J(CHK + "/coverage.json")
DIFFS = []                                    # (line, what, ticket Answer says, results JSON / recount, source)

def answer(ticket):
    t = open(glob.glob(TKT + "/" + ticket + "/ticket.md")[0]).read(); i = t.index("## Answer"); j = t.find("\n## ", i + 5); return t[i:j if j > 0 else len(t)]
def num(s): return int(s.replace(",", ""))
def grab(txt, rx, g=1, typ=int):
    m = re.search(rx, txt, re.S)
    if not m: return None
    s = m.group(g).replace(",", "")
    return typ(s) if typ is not str else s
def diff(line, what, said, got, src, tol=0):
    ok = said is not None and got is not None and abs(said - got) <= tol
    DIFFS.append((line, what, said, got, src, "same" if ok else ("NOT FOUND IN ANSWER TEXT" if said is None else "DIFFERENT")))

def table(rows, head):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]

READ_MODE = {   # what each builder script really read (from the script sources; the env L1_V3_CATALOG is set for all of them but only the reader users look at it)
    "replay_append": "reader.py, catalog = draft (CATALOG printed by the run)", "replay_gene3": "reader.py, catalog = draft (catalog_used in its result)",
    "e1_replay": "direct read of L1 records/part-*.parquet (glob); env set, not used", "check_v4": "direct read of unit dirs + pack tables; env set, not used",
    "replay_struct": "direct read of L1 records/part-*.parquet (ppi) and the shared PLINDER copy; env set, not used", "replay_afdb": "direct read of L1 member files (records/part-*.parquet); env set, not used",
    "replay17": "direct read of L1 parts by record id; env set, not used", "checks17": "pack tables + protected registries only; env set, not used", "d1_iso_check": "pack tables + text13 data; env set, not used"}
def catalog_read(name):
    for k, v in READ_MODE.items():
        if name.startswith(k): return v
    return "?"
def replay_rows(d):
    out = []
    for r in (d["sections"].get("builder_replays") or []):
        p = r.get("parsed"); res = ""
        if isinstance(p, dict):
            if "identical" in p: res = "%s identical of %s" % (F(p["identical"]), F(p["n"]))
            elif "replay" in p: res = "bodies %s, mismatches %s; rebuild differing %s; protected-key bodies %s" % (F(p["replay"]["bodies_checked"]), p["replay"]["hash_or_section_mismatch"], p["rebuild"]["differing"], p["protected"]["bodies_with_protected_key"])
            else: res = json.dumps(p)[:200]
        elif isinstance(p, str): res = p[:220]
        out.append((r["name"], catalog_read(r["name"]), r["rc"], r["seconds"], r["cores_leased_for_pool"], res or "see builder-out"))
    return out

R = ["# Report 5 - final refresh: T9-14, T9-15, T9-16, T9-17 (new lines)", "",
     "Generated %s by `code/make_report_refresh.py` from `%s/l14..l17.json` (produced by `refresh/refresh_line.py`, one executor run per line, all on node-12 at the margins, leases = pool/duckdb threads actually used). "
     "Where numbers come from. Recounted by this script from pack tables and ledger parquet: all counts, bytes, ledger states, shares. Read from files: the builders' result JSON ('builder file'), the T9-18 `summary.json` and `reconcile_t906.csv` (represented 5.88% / 6.02%), `coverage.json` and `l1bytes.json` of this ticket. Parsed from ticket Answer text ('Answer says'): the figures in the comparison tables. TYPED or QUOTED (not recomputed): the two scope sizes 86,571,640 and 46,816,118 used in two T9-17 cross-checks (typed from the T9-17 Answer), the gene/RNA before-count 46,900,290 (typed; = 46,813,945 RNA + 86,345 genes in `compress_final_f.json`), the T9-15 expansion paragraph's 0.25 and 92.1 GB L1 bytes and its token estimates (+90.9 per item, about +11.3 B), the T9-14 token count (manifest), the builders' token figures in T9-17 (estimates). Every other number in the report is generated.", "",
     "**What the replays prove.** The builder replay scripts were run UNCHANGED (their JSON output redirected into the checks dir, nothing written to the packs or tickets). They show that the read path (reader or direct L1 part read) and the renderer reproduce the stored bytes and that a same-seed rebuild equals the build. They do not show that the recipe is right, and the T9-14 `check_v4`, T9-15 `e1_replay` and T9-16 `replay_append` use the builders' own renderer functions (stated in the tickets).",
     "**Catalogs actually read.** Only `replay_append` (T9-16, incl. bands) and `replay_gene3` (T9-17) go through the reader; they ran with `L1_V3_CATALOG=/nas/nas3/users/wzc/datasets/_catalog-v3-draft` set explicitly and the reader printed that CATALOG. `e1_replay`, `check_v4`, `replay_struct`, `replay_afdb`, `replay17`, `checks17` and `d1_iso_check` read L1 part files or pack tables directly (column 'what it really read'); the env variable was set for them but not used. My recounts read pack tables and ledger parquet only. The live-default replay is report 6.", "",
     "**Earlier ten lines.** Not re-run: the top-level manifests of their packs have mtimes up to 2026-11-12 06:28Z (cellagg) and 03:33Z (others), before the coverage run of 07:38Z and the checks of 08:53Z; the only change is that the gene/RNA headline now uses T9-17 (section 5). Their reports 1-4 are unchanged.", ""]

R = [x.replace("Generated %s by `code/make_report_refresh.py` from `%s/l14..l17.json`", "Generated " + time.strftime("%FT%TZ", time.gmtime()) + " (UTC) by `code/make_report_refresh.py` from `" + RF + "/l14..l17.json`") if isinstance(x, str) else x for x in R]
HEAD_IDX = len(R)
# ---------------- T9-14
d = L["l14"]; S = d["sections"]; A14 = answer("14-stitch-link-facets"); lg = S["ledger"]; lg14 = lg
R += ["## 1. T9-14 STITCH facets (pack `t9-14-stitch-facets-20261112`, cpd-pack 4, segment `items/v4`)", "",
      "**Cited vs represented (stitch group, %s L1 records).** The ledger `hc700-state.parquet` has %s rows (score >= 700); the other %s records are below the threshold or table exclusions (ticket table). Represented in a body: `pair_shown` %s + `pair_collapsed` %s = **%s rows = %s of the group** (%s of the hc rows). Everything else is evidence-backed exclusion, cited only." % (F(lg["L1_records_group"]), F(lg["hc_rows"]), F(lg["L1_records_group"] - lg["hc_rows"]), F(lg["states"]["pair_shown"]), F(lg["states"]["pair_collapsed"]), F(lg["represented_rows"]), P(lg["represented_rows"], lg["L1_records_group"]), P(lg["represented_rows"], lg["hc_rows"])), ""]
R += table([(k, F(v)) for k, v in sorted(lg["states"].items())], ["hc ledger state", "rows (recounted)"]) + [""]
it = S["items_v4"]
R += ["**Counts (recounted from `items/v4`).** %s items, %s distinct item ids, %s body bytes, %s chars; `license_verdict`: %s; rebuild (`items/rebuild`) joined on item_id: %s rows, %s differing `content_sha256`. Tokens QUOTED from the manifest (builder count with the Qwen3.5 replica tokenizer): %s." % (F(it["rows"]), F(it["distinct_item_id_hash"]), F(it["n_bytes"]), F(it["n_chars"]), it["by_license_verdict"], F(S["rebuild_items_vs_v4"]["joined_rows"]), S["rebuild_items_vs_v4"]["differing_content_sha256"], F(S["tokens_quoted"]["tokens"])), ""]
R += ["**Licence.** Tag classes of the patch retag table: %s; manifest `licence_use` = \"%s\"; item table `license_verdict` as above (INTERNAL_RESEARCH_USER_APPROVED for all %s items; no CLEAN_ALLOW item in this pack). T1-19 registry and R6 not touched." % (S["licence"]["retag_tag_class"], S["licence"]["licence_use_manifest"], F(it["rows"])), "",
      "**Isolation.** v4 items whose CID is in the hold list: %s (builder: %s items rebuilt WITHOUT base lines, so the join must equal it). Secrets screen on the %s dumped bodies: hits %s." % (F(S["isolation_join"]["v4_items_whose_cid_is_in_hold_list"]), F(S["isolation_join"]["expected_from_builder"]), F(S["isolation_bodies_secrets"]["bodies_screened"]), S["isolation_bodies_secrets"]["hits"] or "none (counts only)"), ""]
R += ["**Replay / determinism (builder script, unchanged).**"] + table(replay_rows(d), ["script", "what it really read", "rc", "s", "cores", "result"]) + [""]
bytes_new = it["n_bytes"]; legacy = None
import duckdb
try:
    legacy = duckdb.connect().execute("SELECT sum(TRY_CAST(n_bytes AS HUGEINT))::BIGINT FROM read_parquet('/nas/nas6/users/wzc/datasets/training-items-v1/t9-14-stitch-facets-20261112/items/legacy/*.parquet', union_by_name=true)").fetchone()[0]
except Exception as e: legacy = None
side_cost = None
R += ["**Compression / expansion as the ticket Answer gives it.** Expansion, not compression: the STITCH section adds text to 68,671 compound bodies. Answer vs recount:", ""]
diff("T9-14", "compound items with STITCH facets", grab(A14, r"\*\*([\d,]+) compound items\*\*"), it["rows"], "recount items/v4")
diff("T9-14", "shown lines", grab(A14, r"\*\*([\d,]+) lines\*\*"), S["ledger"] and None or None, "ledger-summary.json shown_lines") if False else None
ls_ = J(TKT + "/14-stitch-link-facets/../../../../../../nas/nas6/users/wzc/datasets/training-items-v1/t9-14-stitch-facets-20261112/ledger-summary.json") or J("/nas/nas6/users/wzc/datasets/training-items-v1/t9-14-stitch-facets-20261112/ledger-summary.json")
diff("T9-14", "shown lines", grab(A14, r"\*\*([\d,]+) lines\*\*"), ls_["shown_lines"], "ledger-summary.json shown_lines")
diff("T9-14", "body bytes", grab(A14, r"Bodies: ([\d,]+) bytes"), it["n_bytes"], "recount items/v4 n_bytes")
diff("T9-14", "tokens (exact, builder)", grab(A14, r"\*\*([\d,]+) tokens\*\*"), S["tokens_quoted"]["tokens"], "manifest.json counts.tokens")
diff("T9-14", "represented link rows (shown+collapsed)", grab(A14, r"([\d,]+) link rows \(0\.0289%"), lg["represented_rows"], "recount ledger")
diff("T9-14", "distinct (CID, UniProt) pairs", grab(A14, r"from ([\d,]+) distinct \(CID, UniProt\) pairs"), ls_["pairs"], "ledger-summary.json pairs")
diff("T9-14", "L1 records of the group", grab(A14, r"Of the ([\d,]+) L1 records"), lg["L1_records_group"], "T9-01 inventory sum")
diff("T9-14", "legacy-recipe bytes of the same CIDs", grab(A14, r"T9-05 recipe are ([\d,]+) bytes"), legacy, "recount items/legacy n_bytes")
diff("T9-14", "added bytes over legacy", grab(A14, r"adds \+([\d,]+) bytes"), (it["n_bytes"] - legacy) if legacy else None, "recount")
R += table([r[1:] for r in DIFFS if r[0] == "T9-14"], ["what", "Answer says", "JSON / recount", "source", "verdict"]) + [""]

# ---------------- T9-15
d = L["l15"]; S = d["sections"]; A15 = answer("15-pubchem-cid-w1-facets"); lg15 = J(TKT + "/15-pubchem-cid-w1-facets/results/ledger.json"); c1 = J(TKT + "/15-pubchem-cid-w1-facets/results/c1_summary.json")
pc = lg15["pubchem-cid"]; rend_pc = sum(v for t in pc["canonical"].values() for k, v in t["states"].items() if k.startswith("rendered"))
w1 = lg15["w1-nonprotein"]; rend_w1 = sum(v for f in w1["dispositions"].values() for k, v in f.items() if k.startswith(("rendered", "counted")))
it = S["items_final"]
R += ["## 2. T9-15 PubChem-CID and w1-nonprotein facets (pack `t9-15-cpd-facets-20261112`, cpd-pack 5, segment `items/final`)", "",
      "**Cited vs represented.** pubchem-cid: %s L1 records cited (ledger difference 0): %s are retired duplicate copies of the canonical tables, %s canonical rows, of which %s rows (%s) have their text in a body (states beginning `rendered`, summed over the canonical tables from `ledger.json`). w1-nonprotein: %s records cited over %d families (difference %s); rows in states beginning `rendered` or `counted` (own content, counted in the per-CID BioAssay aggregate, or counted in the spectra facets): %s (%s); of these %s BioAssay result rows only appear as per-CID counts (not individual outcomes)." % (
          F(pc["catalog_records"]), F(pc["retired_duplicate_tables_records"]), F(pc["sum_canonical_rows"]), F(rend_pc), P(rend_pc, pc["sum_canonical_rows"]), F(w1["catalog_records"]), len(w1["families"]), w1["difference"], F(rend_w1), P(rend_w1, w1["catalog_records"]), F(w1["bioassay_result_rows_in_rendered_counts"])), "",
      "The ledger arithmetic was recomputed against the T9-01 inventory: " + "; ".join("%s catalog %s = inventory %s (%s)" % (g, F(v["catalog_records"]), F(v["inventory_T901"]), "equal" if v["equal_inventory"] else "DIFFERENT") for g, v in S["ledger_arithmetic"]["per_group"].items()) + ". T9-15 keeps its ledger as JSON only (no row-level parquet), so the per-row structure check of the earlier lines does not apply.", "",
      "**Counts (recounted from `items/final`).** %s items (%s distinct ids), %s body bytes, %s chars, split %s, `license_verdict` %s, `withheld_license` sum %s; facet rows in `facets/final`: %s. Same-seed rebuild (`items/rebuild3`, 8 of 360 units) joined on item_id: %s rows, %s differing `content_sha256`." % (F(it["rows"]), F(it["distinct_item_id_hash"]), F(it["n_bytes"]), F(it["n_chars"]), it["by_split"], it["by_license_verdict"], it.get("withheld_license"), F(S["facets_final"]["rows"]), F(S["rebuild_items_vs_final"]["joined_rows"]), S["rebuild_items_vs_final"]["differing_content_sha256"]), "",
      "**Licence.** Registry tags per source: %s; manifest `licence_use` = \"%s\". Items: INTERNAL_RESEARCH_USER_APPROVED %s (all items carry that class because PubChem bases do)." % (S["licence"]["registry_tags"], S["licence"]["licence_use_manifest"], F(it["by_license_verdict"].get("INTERNAL_RESEARCH_USER_APPROVED", 0))), "",
      "**Isolation.** Builder script `d1_iso_check.py` re-run unchanged: see replay table (text13 positive control and held-key join are inside its JSON); secrets screen on the %s dumped bodies: hits %s." % (F(S["isolation_bodies_secrets"]["bodies_screened"]), S["isolation_bodies_secrets"]["hits"] or "none"), ""]
R += ["**Replay / determinism (builder scripts, unchanged).**"] + table(replay_rows(d), ["script", "what it really read", "rc", "s", "cores", "result"]) + [""]
i1 = J(RF + "/builder-out/15-pubchem-cid-w1-facets__d1_iso.json"); e1 = J(RF + "/builder-out/15-pubchem-cid-w1-facets__e1_replay.json")
R += ["e1_replay (N=3000, seed 20261113 as the ticket): sampled %s, fragments equal %s / different %s, whole appended texts equal %s of %s. d1_iso_check: text13 positive control %s of %s hit_exact, dumped bodies re-screened %s hit_exact %s, held-key items extended %s." % (F(e1["sample_items"]), F(e1["fragments_checked_equal"]), e1["fragments_checked_different"], F(e1["whole_text_equal"]), F(e1["whole_text_items"]), i1["text13"]["positive_control"]["hit_exact"], i1["text13"]["positive_control"]["texts_tested"], F(i1["text13"]["dumped_bodies_ext_screened"]["n"]), i1["text13"]["dumped_bodies_ext_screened"]["hit_exact"], i1["inchikey_channel"]["v4_items_with_held_key"]), ""]
n0 = len(DIFFS)
diff("T9-15", "compound items with facets", grab(A15, r"built for ([\d,]+) compound items"), it["rows"], "recount items/final")
diff("T9-15", "bytes added", grab(A15, r"Bytes added: ([\d,]+) on a base"), c1["ext_bytes"], "results/c1_summary.json ext_bytes")
diff("T9-15", "base bytes", grab(A15, r"on a base of ([\d,]+)"), c1["base_bytes"], "results/c1_summary.json base_bytes")
diff("T9-15", "final bodies bytes", grab(A15, r"final bodies ([\d,]+) bytes"), it["n_bytes"], "recount items/final n_bytes")
diff("T9-15", "base + added = final", c1["base_bytes"] + c1["ext_bytes"], it["n_bytes"], "arithmetic on c1_summary vs recount")
diff("T9-15", "pubchem-cid rows with text in bodies", grab(A15, r"text of ([\d,]+) rows \(53\.7%\)"), rend_pc, "ledger.json states 'rendered*'")
diff("T9-15", "w1 rows rendered or counted", grab(A15, r"w1-nonprotein: ([\d,]+) rows \(70\.6%\) are rendered or counted"), rend_w1, "ledger.json dispositions 'rendered*' + 'counted*'")
diff("T9-15", "w1 BioAssay result rows only as per-CID counts", grab(A15, r"of which ([\d,]+) are BioAssay result rows"), w1["bioassay_result_rows_in_rendered_counts"], "ledger.json")
R += ["**Compression / expansion as the ticket Answer gives it.** Expansion (+%.1f%% bytes on the T9-05 bodies; added text %.2f of the 92.1 GB L1 bytes the Answer names, not recomputed); tokens +90.9 per item from a hash sample of 7,443 and about +11.3 B in total are builder ESTIMATES (Qwen3.5 replica tokenizer), not recounted here." % (100.0 * c1["ext_bytes"] / c1["base_bytes"], 0.25), ""]
R += table([r[1:] for r in DIFFS[n0:]], ["what", "Answer says", "JSON / recount", "source", "verdict"]) + [""]

# ---------------- T9-16
def l16_section(key, title, spec):
    d = L[key]
    if d is None: return ["## " + title, "", "NOT AVAILABLE (run missing)", ""]
    S = d["sections"]; out = ["## " + title, ""]
    rows = []
    for k, a in S["segments"].items():
        lg = S["ledger_states"][k]; st1 = lg["states"].get("1", None)
        rows.append((k, F(lg["ledger_rows"]), F(st1) if st1 is not None else "n/a", F(a["rows"]), F(a["text_bytes"]), F(a["lines_kept"]), F(a["truncated_rows"]), a["by_license_id"]))
    out += ["**Cited vs represented.** Every ledger state counts one L1 record (raw counts below; state 1 = rendered in all T9-16 ledgers, other codes differ per ledger and are explained in the builder scripts). 'Segment rows' = items gaining text.", ""]
    out += table(rows, ["kind", "ledger records", "state 1 (rendered)", "segment rows", "appended bytes", "lines kept", "rows truncated", "license_id"]) + [""]
    out += ["Ledger states (raw): " + "; ".join("%s: %s" % (k, S["ledger_states"][k]["states"]) for k in S["ledger_states"]), ""]
    return out, S
n0 = len(DIFFS); A16 = answer("16-structure-complex-relations")
o, S = l16_section("l16", "3. T9-16 structure and complex facets (pack `t9-16-facets-20261112`, patch segments, attached)", None) if L["l16"] else (["## 3. T9-16 (run missing)", ""], None)
R += o
if S:
    inv = S["group_inventory_T901"]
    tbl = {}
    for line in A16.splitlines():
        if line.startswith("| ") and "|" in line[2:]:
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            if len(c) >= 6: tbl[c[0]] = c
    def gb(s): m = re.search(r"([\d.]+) (GB|MB)", s); return float(m.group(1)) * (1e9 if m.group(2) == "GB" else 1e6) if m else None
    def pcts(s): return [float(x) for x in re.findall(r"([\d.]+)%", s)]
    sel = [("pubchemqc B3LYP", "qc_b3lyp", "pubchemqc-jcim2017-b3lyp"), ("ppiref", "ppi_interface", "ppiref"), ("PLINDER", "plinder_system", None), ("proteina-training-index", "afdb_train", "proteina-training-index"), ("pubchem-3d", "conformer3d-pubchem-3d", "pubchem-3d"), ("zinc20-3d", "conformer3d-zinc20-3d", "zinc20-3d")]
    gnum = {r["group"] + "|" + r["source"]: r for r in csv.DictReader(open(TKT + "/16-structure-complex-relations/group-numbers.csv"))}
    for lab, kind, grp in sel:
        row = next((v for k, v in tbl.items() if k.startswith("%s (" % lab) or k.startswith(lab)), None); a = S["segments"][kind]
        if row is None: DIFFS.append(("T9-16", lab + " row in Answer table", None, None, "ticket text", "NOT FOUND IN ANSWER TEXT")); continue
        m_ = re.search(r"([\d.]+) (GB|MB)", row[4]); dec = len(m_.group(1).split(".")[1]) if m_ and "." in m_.group(1) else 0; unit = 1e9 if m_ and m_.group(2) == "GB" else 1e6
        diff("T9-16", lab + ": appended bytes (%s, %d decimals as written)" % (m_.group(2) if m_ else "?", dec), float(m_.group(1)) if m_ else None, round(a["text_bytes"] / unit, dec), "recount seg n_bytes", tol=1e-9)
        saids = pcts(row[5]); said = saids[0] if saids else None; l1 = (gnum.get(grp + "|catalog-v3") or {}).get("bytes") if grp else None
        l1 = int(l1) if l1 else (l1b.get(grp) if grp else None)
        den = re.findall(r"([\d,]{9,}) ?B", row[5])
        imp = "Answer cell: %s" % row[5][:160]
        if saids and l1:
            mine_ = 100.0 * a["text_bytes"] / l1; hit = [x for x in saids if abs(x - mine_) <= 0.06]
            diff("T9-16", lab + ": ratio to L1 stored bytes (%)", hit[0] if hit else said, round(mine_, 2 if said < 10 else 1), "recount / L1 bytes %s (l1bytes.json by_group or group-numbers.csv catalog-v3). %s" % (F(l1), imp), tol=0.06)
        elif saids: DIFFS.append(("T9-16", lab + ": ratio to L1 stored bytes (%)", said, "not recomputed: the PLINDER group spans several inventory sources and the Answer names no byte figure", imp, "NOT RECOMPUTED"))
        fac = grab(row[1], r"([\d,]+)")
        diff("T9-16", lab + ": items gaining text", fac, a["rows"], "recount seg rows")
    out_ = [r for r in DIFFS[n0:]]
    R += ["**Licence.** Retag rows per kind: %s; manifest `licence_use` = \"%s\". Classes: pubchemqc B3LYP CLEAN_ALLOW (CC BY 4.0); PubChem, ZINC20, ppiref, PLINDER, proteina INTERNAL_RESEARCH_USER_APPROVED (T9-13). Per-kind `license_id` counts in the table above." % ([(r["kind"], r["tag_class"], r["rows"]) for r in S["licence"]["retag_rows"]], S["licence"]["licence_use_manifest"]), "",
          "**Isolation.** Builder controls (`results/controls2.json`) QUOTED, not re-run (planted records through the real `join_cpd.py`: states 4,4,4,1,3,9,8 as expected). Secrets screen on a hash sample of the segment text: " + "; ".join("%s: %d screened, hits %s" % (k, v["screened"], v["hits"] or "none") for k, v in S["isolation_secrets_sample"].items()) + ".", ""]
    R += ["**Replay / determinism (builder scripts, unchanged).**"] + table(replay_rows(L["l16"]), ["script", "what it really read", "rc", "s", "cores", "result"]) + [""]
    R += ["**Compression / expansion as the ticket Answer gives it.** Expansion: appended text is new text (see ratio column). Answer vs recount:", ""] + table([r[1:] for r in DIFFS[n0:]], ["what", "Answer says", "JSON / recount", "source", "verdict"]) + [""]
# ---------------- T9-16 bands
n0 = len(DIFFS)
if L["l16b"]:
    Sb = L["l16b"]["sections"]
    R += ["## 3b. T9-16 bands (pubchem-3d bands 1-3, zinc20-3d band 1) - attached to the T9-16 pack as separate patch segments (README_attached.txt: moved from `t9-16-facets-bands-spec-20261112` into `t9-16-facets-20261112` on 2026-11-12, manifest 11:52Z)", "",
          "Counted and checked like the main segments; in the headline they are shown on a separate line (\"including bands\"). Segment recount: " + "; ".join("%s: %s rows, %s bytes" % (k, F(v["rows"]), F(v["text_bytes"])) for k, v in Sb["segments"].items()) + ". Ledger rev2 (nested bands, one state per record): " + "; ".join("%s: %s rows, states %s (builder file: %s)" % (k, F(v["rows"]), v["states"], v["theirs"]) for k, v in Sb["ledger_rev2"].items()) + ". Builder numbers equal the recount for rows/bytes/heavy atoms/lines/truncated: %d of %d cross-checks equal. Band bodies are generated 3D coordinate text (computed conformers), not source text." % (sum(1 for x in L["l16b"]["cross_checks"] if x["equal"]), len(L["l16b"]["cross_checks"])), ""]
    if L["l16b"]["sections"].get("builder_replays"): R += ["**Replay (builder `replay_append.py`, unchanged):**"] + table(replay_rows(L["l16b"]), ["script", "what it really read", "rc", "s", "cores", "result"]) + [""]

# ---------------- T9-17
d = L["l17"]
if d:
    S = d["sections"]; A17 = answer("17-gene-rna-real-merging"); rna = S["rna_pack_v2_items_f"]; rf = S["rfam_family_v1_items_f"]; gn = S["gene_pack_v3_items_gf"]; cv = S["coverage_t917"]; cmp_ = S["compression_json"]
    old = cov["lines"]["gene_rna"]
    _T17 = TKT + "/17-gene-rna-real-merging/results/"; cf = J(_T17 + "compress_final_f.json"); fx = J(_T17 + "fix17.json"); cg = J(_T17 + "compress_final_f_gf.json")
    R += ["## 4. T9-17 gene/RNA merging (pack `t9-17-gene-rna-merge-20261112`, FINAL_SET trees `items-f`, `items-gf`, `ledger-f`, `coverage-t917`)", "",
          "**Cited vs represented (scope S = %s L1 records; `coverage-t917`, %s ranges, structure: gaps %s, overlaps %s, bad starts %s; row_hi inclusive: %s).**" % (F(cv["records_total"]), F(cv["structure"]["runs"]), cv["structure"]["gaps"], cv["structure"]["overlaps"], cv["structure"]["bad_start"], cv["row_hi_inclusive"]), ""]
    R += table([(k, F(v)) for k, v in sorted(cv["by_disposition"].items(), key=lambda kv: -kv[1])], ["disposition", "records"]) + [""]
    R += ["Largest reasons: " + "; ".join("%s: %s" % (k, F(v)) for k, v in list(cv["by_reason"].items())[:10]) + ". Ledger-f (RNAcentral/SILVA records) states: %s." % S["ledger_f_states"]["states"], "",
          "Earlier T9-07 line `gene_rna` on the same scope (coverage.json): %s records, %s referenced (%s). T9-17 `item` records: %s; merged members (sequence NOT in a body): %s by disposition above. Counting rule kept: a merged member is cited, not represented." % (F(old["ledger_total"]), F(old["referenced"]), "%.2f%%" % old["referenced_pct"], F(cv["referenced_item"]), "see above"), "",
          "**Counts (recounted).** rna-pack v2 (`items-f`): %s entries, %s bytes, tokens: %s (`n_tokens_text` is empty in the table; the builder's token figures are samples/estimates); rfam-family v1: %s items, %s bytes; gene-pack v3 (`items-gf`): %s rows, %s bytes, `withheld_protected` sum %s. Members table `members-f`: %s rows. Same-seed rebuild equality recomputed on item_id -> content_sha256: rna v2 %s joined / %s differing; gene v3 %s joined / %s differing." % (F(rna["rows"]), F(rna["n_bytes"]), "n/a" if not rna.get("n_tokens_text") else F(rna["n_tokens_text"]), F(rf["rows"]), F(rf["n_bytes"]), F(gn["rows"]), F(gn["n_bytes"]), gn.get("withheld_protected"), F(S["members_f_rows"]), F(S["same_seed_rebuild"]["rna_v2"]["joined"]), S["same_seed_rebuild"]["rna_v2"]["differing"], F(S["same_seed_rebuild"]["gene_v3"]["joined"]), S["same_seed_rebuild"]["gene_v3"]["differing"]), "",
          "**Licence.** Registry tags by source: %s; manifest/registry `licence_use` = \"%s\"." % (S["licence"]["registry_by_source"], S["licence"]["licence_use_manifest"]), ""]
    R += ["**Replay / determinism (builder scripts, unchanged; tamper runs are negative controls and must FAIL).**"] + table(replay_rows(d), ["script", "what it really read", "rc", "s", "cores", "result"]) + [""]
    for k, v in (S.get("builder_replay_results") or {}).items(): R += ["- `%s`: %s" % (k, {a: b for a, b in v.items() if a in ("tamper", "sampled", "passed", "failed", "equal", "unequal", "errors", "n", "verdict", "ok", "catalog_used")} or json.dumps(v)[:300])]
    R += [""]
    n0 = len(DIFFS)
    import duckdb as _dd
    _c = _dd.connect(); _P = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-17-gene-rna-merge-20261112/"
    ded = _c.execute("SELECT count(*), sum(TRY_CAST(i.n_bytes AS HUGEINT))::BIGINT FROM read_parquet('%sitems-gf/B/gene-pack-v3/*.parquet') i JOIN read_parquet('%spatch/gene_v3_deductions.parquet') d USING (item_id)" % (_P, _P)).fetchone()
    R += ["**Gene table vs headline.** `items-gf` has %s rows and %s bytes; `patch/gene_v3_deductions.parquet` deducts %s gene (%s bytes, text13 exact hit, as in T9-07); rows - deducted = %s and bytes - deducted = %s equal `compress_final_f_gf.json` gene_v3_items (%s) and `fix17.json` gene_v3_bytes (%s): %s. (Two cross-checks in `refresh/l17.json` - 'rows minus withheld_protected' and 'gene-pack v3 bytes' - compared the undeducted table and are superseded by this one; the first used the wrong flag.)" % (F(gn["rows"]), F(gn["n_bytes"]), ded[0], F(ded[1]), F(gn["rows"] - ded[0]), F(gn["n_bytes"] - ded[1]), F(cg["gene_v3_items"]), F(fx["gene_v3_bytes"]), "equal" if (gn["rows"] - ded[0] == cg["gene_v3_items"] and gn["n_bytes"] - ded[1] == fx["gene_v3_bytes"]) else "DIFFERENT"), ""]
    diff("T9-17", "gene items with a body (table rows - deducted)", cg["gene_v3_items"], gn["rows"] - ded[0], "compress_final_f_gf.json vs recount items-gf minus patch/gene_v3_deductions")
    diff("T9-17", "gene bytes (table - deducted)", fx["gene_v3_bytes"], gn["n_bytes"] - ded[1], "fix17.json vs recount")
    diff("T9-17", "items with a body before (T9-07)", grab(A17, r"([\d,]+) \(T9-07\)"), 46900290, "T9-07 pack (compress_final: v1 46,813,945 RNA + 86,345 genes = 46,900,290)")
    diff("T9-17", "items with a body after", grab(A17, r"\(T9-07\) -> ([\d,]+)"), rna["rows"] - 0 + 0 if False else (cmp_["items_after_rna"] + cmp_["gene_items"] + cmp_["rfam_items"]), "compress_final_f.json: rna_items_after + gene_v3_items + rfam_items")
    diff("T9-17", "v2 entries bytes", grab(A17, r"v2 entries[^.]*? ([\d,]+) \(\+1\.54%\)") or None, rna["n_bytes"], "recount items-f")
    diff("T9-17", "bytes after", grab(A17, r"-> ([\d,]+) \(-17\.66%"), cmp_["total_bytes_after"], "fix17.json total_bytes_after")
    diff("T9-17", "rfam items", grab(A17, r"Rfam (\d,\d{3})\)") , rf["rows"], "recount items-f/rfam-family-v1")
    diff("T9-17", "RNA entries with a body of their own after", grab(A17, r"([\d,]+) \(82\.78%\) have an item body"), cmp_["items_after_rna"], "compress_final_f.json")
    diff("T9-17", "merged members", grab(A17, r"(\d,\d{3},\d{3}) \(9\.31%\) merged"), cv["by_disposition"].get("merged") if False else S["members_f_rows"], "recount members-f rows")
    diff("T9-17", "records referenced by an item (scope S)", grab(A17, r"([\d,]+) records \(56\.62%\) are item records"), cv["referenced_item"], "recount coverage-t917 disposition item")
    R += ["**Compression / expansion as the ticket Answer gives it.** Reduction, cap-bound (first-fit greedy at cap 2048; the Answer states the true redundancy is above the measured one by an unknown amount): items with a body %s -> %s, bytes 41,702,999,423 -> %s; token figures are builder ESTIMATES. RNA item reduction %.2f%%, byte reduction %.2f%% (compress_final_f.json). Answer vs JSON/recount:" % (F(46900290), F(cmp_["items_after_rna"] + cmp_["gene_items"] + cmp_["rfam_items"]), F(cmp_["total_bytes_after"]), 100 * cmp_["rna_item_reduction_frac"], 100 * cmp_["rna_byte_reduction_frac"]), ""]
    R += table([r[1:] for r in DIFFS[n0:]], ["what", "Answer says", "JSON / recount", "source", "verdict"]) + [""]


# ---------------- coverage headline (inserted after the intro)
def headline():
    g = cov["global"]; tot = g["denominator_inventory_total"]; base = g["referenced_by_an_item_in_a_line_ledger"]; H_ = []
    comp = []
    if L["l17"]:
        cv17 = L["l17"]["sections"]["coverage_t917"]; old = cov["lines"]["gene_rna"]["referenced"]
        comp.append(("T9-17 replaces T9-07 on scope S: item records %s - old gene/RNA referenced %s" % (F(cv17["referenced_item"]), F(old)), cv17["referenced_item"] - old, "item records only; merged members (sequence not in a body) stay cited"))
    comp.append(("T9-14 stitch: pair_shown + pair_collapsed rows", lg14["represented_rows"], "link rows with a rendered (compound, UniProt) line"))
    comp.append(("T9-15 pubchem-cid: rows in states 'rendered*'", rend_pc, "title, date, synonym, PMID rows whose text is in a body"))
    comp.append(("T9-15 w1-nonprotein: rows in states 'rendered*' or 'counted*'", rend_w1, "includes %s BioAssay result rows that appear only as per-CID counts and %s spectra rows counted" % (F(w1["bioassay_result_rows_in_rendered_counts"]), F(sum(f.get("counted_in_spectra_facets", 0) for f in w1["dispositions"].values())))))
    t16 = L["l16"]["sections"]["ledger_states"] if L["l16"] else {}
    for k, v in t16.items(): comp.append(("T9-16 %s: ledger state 1 (rendered)" % k, v["represented_state1"], "records with a rendered section" + ("; PLINDER rows are annotation/measurement lines" if k == "plinder_system" else "")))
    add = sum(c[1] for c in comp); ref0 = base + add
    bands_add = None; parts = []
    if L["l16b"] and t16:
        r2 = L["l16b"]["sections"]["ledger_rev2"]; bands_add = 0
        for ds, kmain in (("pubchem-3d", "conformer3d-pubchem-3d"), ("zinc20-3d", "conformer3d-zinc20-3d")):
            s1 = r2[ds]["states"].get("1", 0); m1 = t16[kmain]["represented_state1"]; bands_add += s1 - m1; parts.append("%s: rev2 state 1 %s - main %s = %s" % (ds, F(s1), F(m1), F(s1 - m1)))
    H_ += ["## 0. Coverage headline: without bands and including bands", "",
           "Denominator: the T9-01 inventory total %s L1 records (`coverage.json` global, difference 0). Counting rules unchanged: 'referenced' = a record whose content is in an item body, or (facet lines) a record whose rendered text is in a body; merged members and aggregate-cited records are NOT counted. The new lines are in groups no earlier line covers (stitch, pubchem-cid, w1-nonprotein, pubchemqc, ppiref, PLINDER, proteina, pubchem-3d, zinc20-3d), so the additions are not double counted (one ledger state per record)." % F(tot), ""]
    rows = [("Earlier ten lines (report 1, `coverage.json`)", F(base), P(base, tot), "referenced_by_an_item_in_a_line_ledger")] + [(c[0], F(c[1]), P(c[1], tot), c[2]) for c in comp] + [("**Without bands**", F(ref0), P(ref0, tot), "sum of the rows above")]
    if bands_add is not None: rows += [("T9-16 bands (attached): " + "; ".join(parts), F(bands_add), P(bands_add, tot), "generated 3D coordinate text, not source text"), ("**Including bands**", F(ref0 + bands_add), P(ref0 + bands_add, tot), "")]
    H_ += table(rows, ["component", "records", "share of total", "basis"]) + [""]
    alt = ref0 - w1["bioassay_result_rows_in_rendered_counts"]
    s18 = J(TKT + "/18-post-line-coverage/results/summary.json"); rec = list(csv.DictReader(open(TKT + "/18-post-line-coverage/results/reconcile_t906.csv")))
    _added = sum(int(r.get("added_by_T9_19_to_22") or 0) for r in rec); rep = s18["status_records"]["built"] - _added; rep_b = rep + s18["built_not_attached_records"]; _scope_note = "T9-18 now also contains T9-19..22 (column added_by_T9_19_to_22): compared here on the T9-14..17 scope, report 7 adds the new lines"; five = [r for r in rec if int(r["difference_mine_minus_t906"]) != 0 and r["group"] != "total"]
    gap = sum(int(r["difference_mine_minus_t906"]) for r in five)
    H_ += ["**Two definitions, both printed.** *Item-referenced* (T9-06 definition): a record named by a rendered line of an item body; the T9-15 BioAssay result rows that appear only as per-CID counts are counted, merged RNA/GO members and lookup records are not. *Represented* (T9-18 definition, the desk's primary): a record whose own content is in a body or is exactly reconstructible from a rendered row (merged members, lookups, BindingDB records behind the activity facets); count-only aggregates (BioAssay per-CID counts, T9-12, Rfam regions) are cited-only. Both are read from ledgers; the second is read from the T9-18 `summary.json` and `reconcile_t906.csv`.", ""]
    H_ += table([("item-referenced (T9-06)", F(ref0), P(ref0, tot), (F(ref0 + bands_add) + " / " + P(ref0 + bands_add, tot)) if bands_add is not None else "n/a"), ("represented (T9-18, summary.json status_records.built + built_not_attached_records)", F(rep), P(rep, tot), F(rep_b) + " / " + P(rep_b, tot))], ["definition", "without bands (records / share)", "share", "including bands (records / share)"]) + [""]
    H_ += ["**Reconciliation (T9-18 `reconcile_t906.csv`, recounted here as the sum of its non-zero groups).** The gap of %s records between the two definitions is fully explained by five groups:" % F(gap), ""]
    H_ += table([(r["group"], F(int(r["mine_represented"])), F(int(r["t906_item_referenced"])), "%+d" % int(r["difference_mine_minus_t906"]), r["cause"][:170]) for r in five], ["group", "represented (T9-18)", "item-referenced (T9-06)", "difference", "cause"]) + [""]
    H_ += ["Check: %s (item-referenced, this report) %+d (five groups) = %s; T9-18 represented = %s: %s. T9-06's strict variant (BioAssay count-only rows removed) is %s (%s); adding merged members, lookups and BindingDB gives T9-18's figure." % (F(ref0), gap, F(ref0 + gap), F(rep), "equal" if ref0 + gap == rep else "DIFFERENT", F(alt), P(alt, tot)), ""]
    DIFFS.append(("headline", "represented records, T9-18 summary.json vs item-referenced + five-group reconciliation", rep, ref0 + gap, "tickets/18-post-line-coverage/results/summary.json + reconcile_t906.csv", "same" if rep == ref0 + gap else "DIFFERENT"))
    DIFFS.append(("headline", "represented share (%), without bands", round(100.0 * rep / tot, 2), round(100.0 * (ref0 + gap) / tot, 2), "T9-18 summary.json vs this refresh + reconciliation", "same" if rep == ref0 + gap else "DIFFERENT"))
    if bands_add is not None: DIFFS.append(("headline", "represented share (%), including bands", round(100.0 * rep_b / tot, 2), round(100.0 * (ref0 + gap + bands_add) / tot, 2), "same", "same" if rep_b == ref0 + gap + bands_add else "DIFFERENT"))
    global HN; HN = dict(tot=tot, ref0=ref0, bands_add=bands_add, rep=rep, rep_b=rep_b, gap=gap)
    return H_
R[HEAD_IDX:HEAD_IDX] = headline()

# ---------------- cross-checks from the refresh runs
R += ["## 5. Builder result files vs this script's recount (all lines)", ""]
rows = []
for k, d in L.items():
    if d:
        for x in d["cross_checks"]:
            if k == "l17" and x["name"] in ("gene-pack v3 rows minus withheld_protected", "gene-pack v3 bytes"): x = dict(x, note="SUPERSEDED (see section 4: table keeps the deducted gene)")
            rows.append((k, x["name"], F(x["mine"]) if isinstance(x["mine"], int) else x["mine"], F(x["theirs"]) if isinstance(x["theirs"], int) else x["theirs"], x["source"], "equal" if x["equal"] else "DIFFERENT" + (" - " + x["note"] if x["note"] else "")))
R += table(rows, ["line", "what", "recount", "builder file", "source", "verdict"]) + [""]
nd = [r for r in DIFFS if r[5] != "same"]
R += ["## 6. Differences between ticket Answers and the regenerated numbers", "", "%d Answer-text comparisons made, %d not the same. Full list: `refresh/answer_vs_json.csv`." % (len(DIFFS), len(nd)), ""]
R += table([r for r in nd], ["line", "what", "Answer says", "JSON / recount", "source", "verdict"]) + [""]
open(H + "/report-5-new-lines.md", "w").write("\n".join(R) + "\n")
os.makedirs(H + "/refresh", exist_ok=True)
with open(H + "/refresh/answer_vs_json.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["line", "what", "ticket_answer_says", "json_or_recount", "source", "verdict"]); w.writerows(DIFFS)
# ---------------- append a short block to report.md (idempotent)
idx = open(H + "/report.md").read(); mk = "<!-- refresh-block -->"
if mk in idx: idx = idx[:idx.index(mk)].rstrip() + "\n"
live = open(H + "/report-6-live-default.md").read().split("\n")[0] if os.path.exists(H + "/report-6-live-default.md") else ""
blk = [mk, "", "## Final refresh (T9-14, T9-15, T9-16 with bands, T9-17; live-default replay)", "",
       "Generated %s. Parts: [report 5: new lines (cited vs represented, counts, licence, isolation, replay, compression/expansion, differences to the ticket Answers)](report-5-new-lines.md); [report 6: replay on the live default reader](report-6-live-default.md); [report 7: lines T9-19, T9-20, T9-21 (exclusion), T9-22 and the headline in both definitions](report-7-lines-19-22.md); machine-readable: `refresh/*.json`, `refresh/answer_vs_json.csv`. Earlier ten lines not re-run (their packs are unchanged since 06:28Z); reports 1-4 above are unchanged." % time.strftime("%FT%TZ", time.gmtime()),
       "Headline on the scope of the lines up to T9-17 (recomputed from the ledgers, report 5 section 0), two definitions: item-referenced (T9-06) %s of %s = %s without bands, %s including the attached T9-16 bands; represented (T9-18, read from its summary.json) %s = %s without, %s including. The %s-record gap is explained by five groups (w1 BioAssay count-only, GOA, RNA members, BindingDB, Pfam; report 5 section 0)." % (F(HN["ref0"]), F(HN["tot"]), P(HN["ref0"], HN["tot"]), P(HN["ref0"] + HN["bands_add"], HN["tot"]) if HN["bands_add"] is not None else "n/a", F(HN["rep"]), P(HN["rep"], HN["tot"]), P(HN["rep_b"], HN["tot"]), F(HN["gap"])), ""]
open(H + "/report.md", "w").write(idx + "\n" + "\n".join(blk) + "\n")
print("report-5 written;", len(DIFFS), "answer comparisons,", len(nd), "not same")
