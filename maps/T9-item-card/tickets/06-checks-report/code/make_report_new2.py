#!/usr/bin/env python3
"""writes ../report-7-lines-19-22.md and ../refresh/answer_vs_json_t19-22.csv: T9-19, T9-20, T9-21 (exclusion), T9-22 in the same way as report 5, and the headline in both definitions.
Sources: refresh/l19,l20,l21,l22.json (+ l14..l17.json, coverage.json for the headline), the builders' result JSON, the T9-18 summary.json / reconcile_t906.csv (read at generation time, never hard-coded)."""
import csv, glob, json, os, re, time
H = os.path.dirname(os.path.abspath(__file__)) + "/.."; CHK = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-06-checks-20261111"; RF = CHK + "/refresh"
TKT = "/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets"
F = lambda x: format(int(x), ",") if isinstance(x, (int, float)) and x == int(x) else str(x)
P = lambda a, b: "%.4f%%" % (100.0 * a / b) if b else "n/a"
def J(p): return json.load(open(p)) if os.path.exists(p) else None
L = {k: J("%s/%s.json" % (RF, k)) for k in ("l14", "l15", "l16", "l16b", "l17", "l19", "l20", "l21", "l22")}
cov = J(CHK + "/coverage.json"); l1b = J(CHK + "/l1bytes.json")["by_group"]
DIFFS = []
def answer(t):
    s = open(TKT + "/" + t + "/ticket.md").read(); i = s.index("## Answer"); j = s.find("\n## ", i + 5); return s[i:j if j > 0 else len(s)]
def grab(txt, rx, typ=int):
    m = re.search(rx, txt, re.S)
    if not m: return None
    v = m.group(1).replace(",", ""); return typ(v)
def diff(line, what, said, got, src, tol=0):
    ok = said is not None and got is not None and abs(said - got) <= tol
    DIFFS.append((line, what, said, got, src, "same" if ok else ("NOT FOUND IN ANSWER TEXT" if said is None else "DIFFERENT")))
def table(rows, head): return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
READ = {"c2_replay": "reader.read_record / reader.payload of the L1 record ids named in facets/ (draft catalog set; the four groups are served by the v2 fallback)", "replay20": "pcqm4mv2: v3 child tables + reader.raw; lbdd: payload atoms; spice: the original hdf5 (h5py); L1_V3_CATALOG set, partly used",
        "replay22": "raw L1 records read directly (obo, XML, Stockholm, hmm.dat, PubChem JSON); env set, not used"}
def replay_rows(d):
    out = []
    for r in (d["sections"].get("builder_replays") or []):
        p = r.get("parsed"); res = ""
        if isinstance(p, dict):
            if "ligand_affinity" in p: res = "; ".join("%s n=%d mismatches=%d" % (k, v["n"], v["mismatches"]) for k, v in p.items() if isinstance(v, dict) and "n" in v)
            elif "text_equal" in p: res = "sampled %s, text equal %s, mismatch %s, item_key_mismatch %s" % (F(p["sampled"]), F(p["text_equal"]), p["text_mismatch"], p["item_key_mismatch"])
            else: res = "; ".join("%s %s/%s" % (k, v.get("match", v.get("compared")), v.get("n", v.get("compared"))) for k, v in p.items() if isinstance(v, dict) and ("match" in v or "compared" in v) and k != "_basis")
        what = next((v for k, v in READ.items() if r["name"].startswith(k)), "?")
        out.append((r["name"], what, r["rc"], r["seconds"], r["cores_leased_for_pool"], res or "see builder-out"))
    return out
R = ["# Report 7 - final refresh, second part: T9-19, T9-20, T9-21 (exclusion), T9-22", "",
     "Generated %s by `code/make_report_new2.py` from `%s/l19,l20,l21,l22.json` (refresh/refresh_line.py, executor, explicit catalog on every reader process; the quiet-window rules were followed). Same method and caveats as report 5: counts, ledger states and tag classes are recounted from the pack tables and ledger parquet; 'Answer says' values are parsed from each ticket's Answer text; builder numbers come from the builders' result JSON. TYPED/QUOTED (not recomputed): the isolation checks of the builders (text13 and register screens, quoted from their `results/` files), token counts (builders' estimates), the L1 stored bytes (this ticket's `l1bytes.json`). "
     "**What the replays prove:** the builders' own replay scripts were run unchanged on the DRAFT catalog (set explicitly); they show that the read path and the renderer reproduce the stored bytes and that a same-seed rebuild equals the build (read path + same-code determinism). They do not show that a recipe is right; `c2_replay` and `replay20` share rendering code with the build, `replay22` is a second implementation of the page rules.", ""]

R[2] = R[2].replace("%s", time.strftime("%FT%TZ", time.gmtime()), 1).replace("%s", RF, 1)   # UTC, as date -u

R += ["**Catalog used per line (T9-19..T9-22).** Builder replays run on the DRAFT catalog set explicitly (`_catalog-v3-draft`): `c2_replay` (T9-19) and `replay20` (T9-20) go through the reader (the four T9-19 groups and lbdd/SPICE are not in it, so the reader falls back to the v2 files; pcqm4mv2 is a v3 unit in it); `replay22` (T9-22) reads the raw L1 records directly, `check` scripts and all recounts read pack tables only; T9-21 reads no catalog. The builds read the v2 catalog files `_catalog/l1-20261101` directly (T9-19, T9-22) or the draft units plus v2 (T9-20). No default-link read.", ""]

# ---------- T9-19
d = L["l19"]
if d:
    S = d["sections"]; A = answer("19-relation-measurement-facets"); lg = S["ledger"]; tot_b = lg["rows_builder_json"]; rend = lg["states_parquet"].get("rendered", 0); alias = lg["states_parquet"].get("alias_of_canonical", 0)
    R += ["## 1. T9-19 relation and measurement facets (pack `t9-19-relmeas-20261112`: sections `ligand_affinity`, `bdb_measure` on compound items; own entries `rel-pack` v1 `aseq`, `stab`)", "",
          "**Cited vs represented.** Ledger (builder JSON `ledger/ledger.json`, difference 0 per group and in total): %s L1 records in jglaser, open-alphaseq, protein-epistasis and BindingDB. Rendered into a section line or page line (item-referenced): **%s = %s**; second copies whose every row equals the first copy (`alias_of_canonical`, represented only through the first copy): %s (%s); the rest are excluded with a reason, nothing is cited without being rendered. The parquet ledger `ledger/final` has %s rows: the 13 records of unreadable units of protein-epistasis (`source_unreadable_unit`) are in the builder JSON but have no row in the parquet." % (F(tot_b), F(rend), P(rend, tot_b), F(alias), P(alias, tot_b), F(lg["rows_parquet"])), ""]
    R += table([(g, F(v["catalog_records"]), F(v["ledger_records"]), v["difference"], F(v["represented"])) for g, v in lg["per_group"].items()], ["group", "catalog records", "ledger records", "difference", "rendered"]) + [""]
    R += ["Ledger states recounted from `ledger/final` vs the builder JSON summed over the four groups: " + "; ".join("%s %s" % (k, F(v)) for k, v in sorted(lg["states_parquet"].items(), key=lambda kv: -kv[1])[:8]) + " ...", ""]
    it = S["items_rel_pack"]; seg = S["seg"]; tpl = S["items_by_template"]
    R += ["**Counts (recounted).** Sections: ligand_affinity %s rows, %s bytes; bdb_measure %s rows, %s bytes. Own entries (`items/B/rel-pack-v1`): %s items, %s bytes, by template %s. Facet rows (`facets/*`): %s. License verdict of the entries: %s. Same-seed rebuild (`t9-19-relmeas-20261112-rebuild`, join on item_id): items %s joined / %s differing; sections %s." % (
        F(seg["ligand_affinity"]["rows"]), F(seg["ligand_affinity"]["text_bytes"]), F(seg["bdb_measure"]["rows"]), F(seg["bdb_measure"]["text_bytes"]), F(it["rows"]), F(it["n_bytes"]), {k: [F(x) for x in v] for k, v in tpl.items()}, S["facet_rows"], it.get("by_license_verdict"), F(S["rebuild_same_seed"]["items"]["joined_rows"]), S["rebuild_same_seed"]["items"]["differing"], {k: (F(v["joined_rows"]), v["differing"]) for k, v in S["rebuild_same_seed"]["seg"].items()}), "",
          "**Licence.** Retag by kind (`licence-retag.t919.json`): %s; manifest `licence_use` = \"%s\"." % ("; ".join("%s (%s): %s rows %s" % (k[0], k[1], F(k[2]), k[3]) for k in S["licence"]["retag_kinds"]), S["licence"]["licence_use_manifest"]), "",
          "**Isolation.** Ledger states recounted: " + str(S["isolation"]["ledger_protected_states"]) + "; `withheld_protected` sum on the entries: %s. %s" % (S["isolation"]["withheld_protected_sum_items"], S["isolation"]["note"]), ""]
    R += ["**Replay / determinism (builder script, unchanged).**"] + table(replay_rows(d), ["script", "what it really read", "rc", "s", "cores", "result"]) + [""]
    st = J(TKT + "/19-relation-measurement-facets/results/replay_main_n400.json"); rr = (d["sections"]["builder_replays"][0].get("parsed") if d["sections"].get("builder_replays") else None)
    if rr and st: R += ["Rerun vs stored `results/replay_main_n400.json`: %s" % ("equal (n and mismatches per kind)" if {k: (v["n"], v["mismatches"]) for k, v in rr.items()} == {k: (v["n"], v["mismatches"]) for k, v in st.items()} else "DIFFERENT"), ""]
    sec = seg["ligand_affinity"]["text_bytes"] + seg["bdb_measure"]["text_bytes"]
    pages_a = tpl.get("aseq", [0, 0]); pages_s = tpl.get("stab", [0, 0]); l1sum = sum(l1b[g] for g in ("jglaser-binding-affinity", "open-alphaseq", "protein-epistasis", "bindingdb"))
    diff("T9-19", "L1 records of the four groups", grab(A, r"Of ([\d,]+) L1 records"), tot_b, "ledger/ledger.json total")
    diff("T9-19", "records rendered", grab(A, r"([\d,]+) \(46\.27%\) have their content rendered"), rend, "recount ledger/final state rendered")
    diff("T9-19", "second copies (alias_of_canonical)", grab(A, r"Another ([\d,]+) \(24\.79%\)"), alias, "recount ledger/final")
    diff("T9-19", "section bytes", grab(A, r"sections ([\d,]+) on"), sec, "recount seg n_bytes")
    diff("T9-19", "AlphaSeq page bytes", grab(A, r"([\d,]+) in [\d,]+ AlphaSeq pages"), pages_a[1], "recount items template aseq")
    diff("T9-19", "AlphaSeq pages", grab(A, r"in ([\d,]+) AlphaSeq pages"), pages_a[0], "recount items template aseq")
    diff("T9-19", "stability page bytes", grab(A, r"([\d,]+) in [\d,]+ stability pages"), pages_s[1], "recount items template stab")
    diff("T9-19", "stability pages", grab(A, r"in ([\d,]+) stability pages"), pages_s[0], "recount items template stab")
    diff("T9-19", "total new text bytes", grab(A, r"([\d,]+) bytes of new text"), sec + pages_a[1] + pages_s[1], "recount")
    diff("T9-19", "L1 stored bytes of the four groups", grab(A, r"against ([\d,]+) stored L1 bytes"), l1sum, "l1bytes.json by_group (sum of 4)")
    diff("T9-19", "ligand_affinity sections", grab(A, r"in ([\d,]+) sections; excluded: copy B"), seg["ligand_affinity"]["rows"], "recount seg rows")
    R += ["**Compression / expansion as the ticket Answer gives it.** Expansion, not compression: %s bytes of new text against %s stored (compressed parquet) L1 bytes = %.2fx (the Answer says 1.61x, not like for like); tokens (ESTIMATE of the builder, samples of n=300 per kind, `results/tokens_main_n300.json`) about 2.97 B, quoted." % (F(sec + pages_a[1] + pages_s[1]), F(l1sum), (sec + pages_a[1] + pages_s[1]) / l1sum), ""]
    R += table([r[1:] for r in DIFFS if r[0] == "T9-19"], ["what", "Answer says", "JSON / recount", "source", "verdict"]) + [""]

# ---------- T9-20
d = L["l20"]
if d:
    S = d["sections"]; A = answer("20-qm-conformer-facets"); n0 = len(DIFFS); led = S["ledger"]; seg = S["seg"]
    tot = sum(v["rows"] for v in led.values()); rend = sum(v["states"].get("1", 0) for v in led.values())
    R += ["## 2. T9-20 QM conformer facets (pack `t9-20-qm-facets-20261112`: sections `conformer3d-pcqm4mv2`, `-lbdd`, `-spice`)", "",
          "**Cited vs represented.** %s L1 records in three groups, one ledger state each (difference 0 against the builder file). Represented as one conformer section on an item that had no conformer or QC geometry before (state 1): **%s = %s** (%s). The rest is cited by the ledger with a reason only (has_geometry, conn_only, no_item_full_key, duplicate_anchor, protected_key, bad/multi_component). Band bodies and these sections are generated 3D coordinate text (heavy-atom lines only), not source text." % (F(tot), F(rend), P(rend, tot), "; ".join("%s %s of %s" % (s_, F(v["states"].get("1", 0)), F(v["rows"])) for s_, v in led.items())), ""]
    R += table([(s_, F(v["rows"]), "; ".join("%s: %s" % (k, F(n)) for k, n in sorted(v["states"].items()))) for s_, v in led.items()], ["source", "ledger records", "states (raw; 1 = rendered)"]) + [""]
    R += ["**Counts (recounted).** Segment rows / bytes / lines kept: " + "; ".join("%s: %s rows, %s bytes, %s lines, truncated rows %s" % (k, F(v["rows"]), F(v["text_bytes"]), F(v.get("n_kept", 0)), v.get("truncated_rows")) for k, v in seg.items()) + ". Same-seed rebuild (join on item_id, `append_sha256`): " + "; ".join("%s %s joined / %s differing" % (k, F(v["joined_rows"]), v["differing"]) for k, v in S["rebuild_same_seed"].items()) + ".", "",
          "**Licence.** Retag rows (kind, license id, tag, rows): %s; manifest `licence_use` = \"%s\"." % (S["licence"]["retag_rows"], S["licence"]["licence_use_manifest"]), "",
          "**Isolation.** %s. Recounted: ledger states 9 (protected_key) = %s and 4 (held item) = %s." % (S["isolation"]["note"], F(sum(v["states"].get("9", 0) for v in led.values())), F(sum(v["states"].get("4", 0) for v in led.values()))), ""]
    R += ["**Replay / determinism (builder script, unchanged).**"] + table(replay_rows(d), ["script", "what it really read", "rc", "s", "cores", "result"]) + [""]
    nb = sum(v["text_bytes"] for v in seg.values()); lines = sum(v.get("n_kept", 0) for v in seg.values())
    diff("T9-20", "L1 records of the three groups", grab(A, r"hold ([\d,]+) L1 records"), tot, "recount ledger")
    diff("T9-20", "records represented", grab(A, r"\*\*([\d,]+) records \(23\.9%\) are represented"), rend, "recount ledger state 1")
    diff("T9-20", "pcqm4mv2 rendered", grab(A, r"pcqm4mv2 ([\d,]+) = 23\.6%"), led["pcqm4mv2"]["states"].get("1"), "recount")
    diff("T9-20", "lbdd rendered", grab(A, r"lbdd ([\d,]+) = 26\.0%"), led["lbdd"]["states"].get("1"), "recount")
    diff("T9-20", "SPICE rendered", grab(A, r"SPICE ([\d,]+) = 1\.6%"), led["spice"]["states"].get("1"), "recount")
    diff("T9-20", "coordinate lines", grab(A, r"= ([\d,]+) lines, which is 11\.8%"), lines, "recount seg n_kept")
    diff("T9-20", "appended bytes", grab(A, r"([\d,]+) bytes in total"), nb, "recount seg n_bytes")
    diff("T9-20", "pcqm4mv2 L1 stored bytes", grab(A, r"35\.6% of pcqm4mv2 \(([\d,]+) B\)"), l1b.get("pcqm4mv2"), "l1bytes.json by_group")
    R += ["**Compression / expansion as the ticket Answer gives it.** Expansion: %s bytes of new text; tokens about 474.7 M (builder ESTIMATE, quoted)." % F(nb), ""]
    R += table([r[1:] for r in DIFFS[n0:]], ["what", "Answer says", "JSON / recount", "source", "verdict"]) + [""]

# ---------- T9-21
d = L["l21"]
if d:
    S = d["sections"]; A = answer("21-reactome-biopax-facets"); n0 = len(DIFFS); u = S["ledger_units"]
    R += ["## 3. T9-21 Reactome BioPAX complex facets - EXCLUSION line (nothing built)", "",
          "Decision (ticket Answer): excluded, not built; records cited 0 of 18,245,419, represented 0; no facet, no output directory, no body changed. Evidence file `results/ledger_units.csv` (%d lines, %d distinct; %s records over the distinct lines, %s over all lines): " % (u["csv_lines"], u["distinct_lines"], F(u["records_distinct_lines"]), F(u["records_all_lines"])) + "; ".join("%s: %s" % (k[:60], F(v)) for k, v in u["states"].items()) + ". Cited vs represented: 0 / 0 for this line; no replay, no isolation screen, no licence tag (no items). Catalog: none (no reader process).", ""]
    diff("T9-21", "records of the group (Answer: 18,245,419)", grab(A, r"Records cited 0 of ([\d,]+)"), sum(v for k, v in u["states"].items() if k.startswith(("E1", "E2"))), "ledger_units.csv: E1 + E2 states (the 2,951 records of the T9-10-scope sbml line are left out)")
    R += table([r[1:] for r in DIFFS[n0:]], ["what", "Answer says", "JSON / recount", "source", "verdict"]) + [""]

# ---------- T9-22
d = L["l22"]
if d:
    S = d["sections"]; A = answer("22-definition-annotation-text"); n0 = len(DIFFS); led = S["ledger"]["states_by_source"]; it = S["items_main"]; pc = S["seg_pc_annotation"]
    allst = {}
    for v in led.values():
        for k, n in v.items(): allst[k] = allst.get(k, 0) + n
    tot = sum(allst.values()); refd = allst.get("referenced", 0)
    R += ["## 4. T9-22 definition and annotation text (pack `t9-22-defn-text-20261112`: `main` = defn-pack v1 items for InterPro, Pfam, GO + source notes; `pc` = PubChem annotation sections on compound items)", "",
          "**Cited vs represented.** %s L1 records of the four groups (ledger difference 0 against the catalog and the L1 parquet rows). Item-referenced (state `referenced`): **%s = %s**. `alias_of_canonical` (go.owl and Pfam clan rows that agree on the compared fields with content already represented, not rendered again): %s. Held by the protected-record screens: %s; out of recipe: %s; `no_anchor` + ambiguous accession candidates + `facet_truncated` + `empty_text`: %s. Cited is not represented at character level: the natural-language fields of the cited records hold 192.0 M chars, 149.2 M reach a body (builder numbers, quoted)." % (F(tot), F(refd), P(refd, tot), F(allst.get("alias_of_canonical", 0)), F(allst.get("isolation_hold", 0)), F(allst.get("out_of_recipe", 0)), F(allst.get("no_anchor", 0) + allst.get("ambiguous_secondary_accession_candidate", 0) + allst.get("facet_truncated", 0) + allst.get("empty_text", 0))), ""]
    R += table([(s_, "; ".join("%s: %s" % (k, F(n)) for k, n in sorted(v.items(), key=lambda kv: -kv[1]))) for s_, v in led.items()], ["source", "ledger states (recounted)"]) + [""]
    R += ["**Counts (recounted).** main items: %s (%s bytes, %s tokens by `n_tokens_text`), `withheld_protected` sum %s, `withheld_license` sum %s; pc annotation sections: %s rows, %s bytes, lines kept %s. Same-seed rebuild (join on item_id; section `append_sha256`): items %s joined / %s differing; pc segment %s." % (
        F(it["rows"]), F(it["n_bytes"]), F(it.get("n_tokens_text", 0)), it.get("withheld_protected"), it.get("withheld_license"), F(pc["rows"]), F(pc["text_bytes"]), F(pc.get("n_kept", 0)), F(S["rebuild_same_seed"]["items"]["joined_rows"]), S["rebuild_same_seed"]["items"]["differing"], S["rebuild_same_seed"]["pc_seg"] if isinstance(S["rebuild_same_seed"]["pc_seg"], str) else "%s joined / %s differing" % (F(S["rebuild_same_seed"]["pc_seg"]["joined_rows"]), S["rebuild_same_seed"]["pc_seg"]["differing"])), "",
          "**Licence.** Sources -> tag class (`main/licence-sources.json`): %s; items by license_id: %s; manifest `licence_use` = \"%s\"." % (S["licence"]["sources"], S["licence"]["items_license_ids"], S["licence"]["licence_use_manifest"]), "",
          "**Isolation.** `withheld_protected` sum on items %s; ledger `isolation_hold` per source %s; %s." % (S["isolation"]["withheld_protected_sum_items"], S["isolation"]["ledger_isolation_hold"], S["isolation"]["builder_checks_quoted"]), ""]
    R += ["**Replay / determinism (builder script, unchanged).**"] + table(replay_rows(d), ["script", "what it really read", "rc", "s", "cores", "result"]) + [""]
    diff("T9-22", "L1 records of the four groups", grab(A, r"Of the ([\d,]+) L1 records of the four groups"), tot, "recount ledger main + pc")
    diff("T9-22", "cited by an item or section (referenced)", grab(A, r"([\d,]+) \(67\.8%\) are \*cited\*"), refd, "recount ledger state referenced")
    diff("T9-22", "agree with content already represented (alias_of_canonical)", grab(A, r"([\d,]+) \(23\.0%\) agree on the compared"), allst.get("alias_of_canonical", 0), "recount")
    diff("T9-22", "held by the protected-record screens", grab(A, r"([\d,]+) are held by the protected-record screens"), allst.get("isolation_hold", 0), "recount")
    diff("T9-22", "out of recipe", grab(A, r"([\d,]+) are out of recipe"), allst.get("out_of_recipe", 0), "recount")
    diff("T9-22", "PubChem records without CID", grab(A, r"([\d,]+) PubChem records have no CID"), allst.get("no_anchor", 0), "recount")
    diff("T9-22", "standalone items", grab(A, r"standalone items \(b\): ([\d,]+) items"), it["rows"], "recount main items")
    diff("T9-22", "PubChem sections (pc rows)", grab(A, r"\(322,308 sections|([\d,]+) sections, [\d,]+ lines"), pc["rows"], "recount pc seg rows") if False else None
    diff("T9-22", "PubChem sections", 322308 if "322,308 sections" in A else None, pc["rows"], "recount pc seg rows (number parsed from the Answer text '322,308 sections')")
    diff("T9-22", "item body bytes (104.2 MB)", int(round(float(grab(A, r"items ([\d.]+) MB", float)) * 1e6)) if grab(A, r"items ([\d.]+) MB", float) else None, it["n_bytes"], "recount main items n_bytes (MB rounded to 0.1)", tol=0.06e6)
    R += ["**Compression / expansion as the ticket Answer gives it.** Slight expansion in characters (228.0 M body chars over 192.0 M cited chars, 1.19x) and 71.4 M tokens (exact per-body counts by the builder, quoted); the compression is only against the bulky source files. Answer vs recount:", ""]
    R += table([r[1:] for r in DIFFS[n0:]], ["what", "Answer says", "JSON / recount", "source", "verdict"]) + [""]

# ---------- cross-checks
rows = []
for k in ("l19", "l20", "l21", "l22"):
    if L[k]:
        for x in L[k]["cross_checks"]: rows.append((k, x["name"], F(x["mine"]) if isinstance(x["mine"], int) else x["mine"], F(x["theirs"]) if isinstance(x["theirs"], int) else x["theirs"], x["source"], "equal" if x["equal"] else "DIFFERENT" + (" - " + x["note"] if x["note"] else "")))
R += ["## 5. Builder result files vs this script's recount", ""] + table(rows, ["line", "what", "recount", "builder file", "source", "verdict"]) + [""]

# ---------- headline (both definitions)
g = cov["global"]; tot = g["denominator_inventory_total"]; base = g["referenced_by_an_item_in_a_line_ledger"]; comp = []
if L["l17"]: comp.append(("T9-17 replaces T9-07 on scope S", L["l17"]["sections"]["coverage_t917"]["referenced_item"] - cov["lines"]["gene_rna"]["referenced"], "item records only"))
l14 = L["l14"]["sections"]["ledger"]["represented_rows"]; comp.append(("T9-14 stitch pair rows", l14, ""))
l15 = J(TKT + "/15-pubchem-cid-w1-facets/results/ledger.json"); pcs = sum(v for t in l15["pubchem-cid"]["canonical"].values() for k, v in t["states"].items() if k.startswith("rendered")); w1 = sum(v for f in l15["w1-nonprotein"]["dispositions"].values() for k, v in f.items() if k.startswith(("rendered", "counted")))
comp += [("T9-15 pubchem-cid rendered rows", pcs, ""), ("T9-15 w1-nonprotein rendered or counted rows", w1, "includes %s per-CID BioAssay count rows" % F(l15["w1-nonprotein"]["bioassay_result_rows_in_rendered_counts"]))]
for k, v in L["l16"]["sections"]["ledger_states"].items(): comp.append(("T9-16 " + k + " (state 1)", v["represented_state1"], ""))
s18 = J(TKT + "/18-post-line-coverage/results/summary.json"); rec = list(csv.DictReader(open(TKT + "/18-post-line-coverage/results/reconcile_t906.csv")))
theirs_add = {r["group"]: int(r.get("added_by_T9_19_to_22") or 0) for r in rec}; has_new = sum(theirs_add.values()) > 0
mine_add = {}
if L["l19"]:
    for g_, v in L["l19"]["sections"]["ledger"]["per_group"].items(): mine_add[g_] = v["represented"]
if L["l20"]:
    for s_, g_ in (("pcqm4mv2", "pcqm4mv2"), ("lbdd", "lbdd"), ("spice", "source-995e05b92c35")): mine_add[g_] = L["l20"]["sections"]["ledger"][s_]["states"].get("1", 0)
t22all = L["l22"]["sections"]["ledger"]["states_by_source"] if L["l22"] else {}
bu = (L["l22"]["sections"]["ledger"].get("by_unit_builder") or {}) if L["l22"] else {}; clans_ov = bu.get("Pfam-A.clans", {}).get("states", {}).get("referenced", 0)
for src, g_ in (("interpro", "source-1b5a15586ce7"), ("go", "source-545bc49813eb"), ("pfam", "source-0975d15c28a0"), ("pcdesc", "pubchem-description-text")): mine_add[g_] = t22all.get(src, {}).get("referenced", 0) - (clans_ov if src == "pfam" else 0)
adj = {}; lines_ = []
for g_, m in sorted(mine_add.items()):
    t = theirs_add.get(g_); adj[g_] = min(m, t) if (t is not None and t < m) else m
    lines_.append((g_, F(m), F(t) if t is not None else "n/a", F(adj[g_]), "same" if t == m else ("T9-18 counts %s fewer (a COUNT-level overlap with T9-10: T9-10's ledger has no per-record lookup_referenced, T9-18 calls it one assumption; T9-18's figure taken over here, not verified)" % F(m - t) if t is not None and t < m else "different")))
comp += [("T9-19, T9-20, T9-22 (per group, overlap-corrected, table below)", sum(adj.values()), "T9-21: 0; T9-19 alias_of_canonical copies and T9-22 alias_of_canonical not counted")]
add = sum(c[1] for c in comp); ref0 = base + add
bands = 0
for ds, km in (("pubchem-3d", "conformer3d-pubchem-3d"), ("zinc20-3d", "conformer3d-zinc20-3d")):
    bands += L["l16b"]["sections"]["ledger_rev2"][ds]["states"].get("1", 0) - L["l16"]["sections"]["ledger_states"][km]["represented_state1"]
rep = s18["status_records"]["built"]
five = [r for r in rec if int(r["difference_mine_minus_t906"]) != 0 and r["group"] != "total"]; gap = sum(int(r["difference_mine_minus_t906"]) for r in five)
R += ["## 6. Coverage headline in both definitions (T9-14..T9-22 included)", "",
      "Denominator %s records (`coverage.json`). **Item-referenced (T9-06 definition)** = a record named by a rendered line of an item body (merged members and lookups not counted, BioAssay per-CID count rows counted as in report 5). **Represented (T9-18 definition)** = read from `tickets/18-post-line-coverage/results/summary.json` and `reconcile_t906.csv` as they are NOW (generated %s UTC); that table %s the T9-19..22 additions (column `added_by_T9_19_to_22` sums to %s)." % (F(tot), s18["generated_utc"], "CONTAINS" if has_new else "does NOT yet contain", F(sum(theirs_add.values()))), ""]
rows = [("Earlier ten lines (coverage.json)", F(base), P(base, tot), "")] + [(c[0], F(c[1]), P(c[1], tot), c[2]) for c in comp] + [("**Item-referenced without bands**", F(ref0), P(ref0, tot), "sum"), ("T9-16 bands (attached): rev2 state 1 minus main", F(bands), P(bands, tot), "generated 3D coordinates"), ("**Item-referenced including bands**", F(ref0 + bands), P(ref0 + bands, tot), ""),
        ("**Represented (T9-18) now, from summary.json**", F(rep), P(rep, tot), "status_records.built, generated " + s18["generated_utc"]), ("represented (T9-18) including its 'built_not_attached' bands", F(rep + s18["built_not_attached_records"]), P(rep + s18["built_not_attached_records"], tot), "")]
R += table(rows, ["component", "records", "share of total", "note"]) + [""]
R += ["**New lines per group: this report vs T9-18's `added_by_T9_19_to_22`.**", ""] + table(lines_, ["group", "this report (ledger recount)", "T9-18 added", "used in the headline", "verdict"]) + [""]
R += ["**Reconciliation to T9-18's definition (read now).** The gap between the two definitions on the T9-06 scope is %s records, explained by %d groups (T9-18 `reconcile_t906.csv`):" % (F(gap), len(five)), ""]
R += table([(r["group"], F(int(r["mine_represented"])), F(int(r["t906_item_referenced"])), "%+d" % int(r["difference_mine_minus_t906"]), r["cause"][:140]) for r in five], ["group", "represented (T9-18)", "item-referenced (T9-06)", "difference", "cause"]) + [""]
R += ["**Note on the closure.** The item-referenced row subtracts %s lookup records (Pfam-A.clans %s + GO %s) that its own definition would not subtract (%s of the total): both are count-level overlap corrections taken from the T9-10 / T9-18 counts, not per-record facts. The closure to the represented figure below therefore holds by construction, and the five-group gap is the only independent part." % (F(clans_ov + (mine_add.get("source-545bc49813eb", 0) - adj.get("source-545bc49813eb", 0))), F(clans_ov), F(mine_add.get("source-545bc49813eb", 0) - adj.get("source-545bc49813eb", 0)), "%.5f%%" % (100.0 * (clans_ov + (mine_add.get("source-545bc49813eb", 0) - adj.get("source-545bc49813eb", 0))) / tot)), "", "Check: item-referenced %s %+d (five groups of the T9-06 scope) = %s; T9-18 represented now = %s: %s. Also: the T9-18 table's own T9-06 column plus its added column = %s." % (F(ref0), gap, F(ref0 + gap), F(rep), "equal" if ref0 + gap == rep else "DIFFERENT by %s" % F(rep - ref0 - gap), F(sum(int(r["t906_item_referenced"]) for r in rec) + sum(theirs_add.values()))), ""]
DIFFS.append(("headline", "represented (T9-18 summary.json, now) vs item-referenced + five-group reconciliation", rep, ref0 + gap, "summary.json + reconcile_t906.csv read now", "same" if rep == ref0 + gap else "DIFFERENT"))
for g_, m in sorted(mine_add.items()):
    t = theirs_add.get(g_)
    DIFFS.append(("T9-18", "added by the new lines, group " + g_, t, m, "reconcile_t906.csv added_by_T9_19_to_22 vs ledger recount", "same" if t == m else ("DIFFERENT (overlap with an earlier line, see section 6)" if t is not None else "NOT IN T9-18 TABLE")))
nd = [r for r in DIFFS if r[5] != "same"]
R += ["## 7. Differences between ticket Answers and the regenerated numbers (T9-19..T9-22)", "", "%d Answer-text comparisons, %d not the same. Full list: `refresh/answer_vs_json_t19-22.csv`." % (len(DIFFS), len(nd)), ""] + table(nd, ["line", "what", "Answer says", "JSON / recount", "source", "verdict"]) + [""]
open(H + "/report-7-lines-19-22.md", "w").write("\n".join(R) + "\n")
with open(H + "/refresh/answer_vs_json_t19-22.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["line", "what", "ticket_answer_says", "json_or_recount", "source", "verdict"]); w.writerows(DIFFS)
_idx = open(H + "/report.md").read(); _mk = "<!-- refresh7 -->"
if _mk in _idx: _idx = _idx[:_idx.index(_mk)].rstrip() + "\n"
_idx += "\n" + _mk + "\n\n**Current headline including T9-19, T9-20, T9-22 (report 7 section 6, denominator %s):** item-referenced (T9-06 definition) %s = %s (%s with the attached T9-16 bands); represented (T9-18 definition, `summary.json` generated %s UTC) %s = %s (%s with its bands). The pair in the block above (4,669,957,302 / 4,444,650,201) is the same two definitions on the scope of the lines up to T9-17. Lines in this refresh: T9-14, T9-15, T9-16 (with bands), T9-17 ([report 5](report-5-new-lines.md)); T9-19, T9-20, T9-21 (exclusion), T9-22 ([report 7](report-7-lines-19-22.md)).\n" % (F(tot), F(ref0), P(ref0, tot), P(ref0 + bands, tot), s18["generated_utc"], F(rep), P(rep, tot), P(rep + s18["built_not_attached_records"], tot))
open(H + "/report.md", "w").write(_idx)
print("report-7 written;", len(DIFFS), "comparisons,", len(nd), "not same")
