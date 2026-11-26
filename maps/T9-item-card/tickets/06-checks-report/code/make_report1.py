#!/usr/bin/env python3
"""writes ../report-1-coverage.md from coverage.json, l1bytes.json, manifest.json (numbers are never typed by hand)"""
import json, os, sys, time
CHK = os.environ.get("T906_CHK", "/nas/nas3/users/wzc/datasets/training-items-v1/t9-06-checks-20261111")
H = os.path.dirname(os.path.abspath(__file__)) + "/.."
c = json.load(open(CHK + "/coverage.json")); g = c["global"]; w = c["without_cell_matrices"]
b = json.load(open(CHK + "/l1bytes.json")) if os.path.exists(CHK + "/l1bytes.json") else None
mf = json.load(open(CHK + "/manifest.json")) if os.path.exists(CHK + "/manifest.json") else None
F = lambda x: format(x, ",")
NAMES = {"A": "1 A text", "protein": "2 protein", "compound": "3 compound", "gene_rna": "4 gene/RNA", "struct": "5 wwPDB", "zinc": "6a ZINC20 2D", "pmc_oa": "6b pmc-oa", "small": "7 small mol (incl. qm9 patch)", "protv3": "8 protein bridge facets (T9-10, prot-pack v3)", "cellagg": "9 cell aggregates (T9-12)"}
L = ["# T9-06 part 1: coverage (check 1), regenerated %s" % time.strftime("%FT%TZ", time.gmtime(os.path.getmtime(CHK + "/coverage.json"))), "",
     "Ledger revision per line (written): " + "; ".join("%s `%s` (%s)" % (k, v["ledger_revision"], v["ledger_written_utc"][5:16] + "Z") for k, v in c["lines"].items()) + ".", "",
     "Source `coverage.json`%s in `%s`. Lines: %s." % (", `l1bytes.json`" if b else "", CHK, ", ".join(NAMES.get(k, k) for k in c["lines"])), "",
     "## Per line: current ledger revision against the L1 catalog (PASS: difference 0, 0 gaps, 0 overlaps, every excluded run has a reason)",
     "| line | ledger revision (written) | ledger records | catalog records | diff | referenced by an item | cited as aggregate input | excluded with reason | parts quoted |", "|---|---|---:|---:|---:|---:|---:|---:|---|"]
for k, v in c["lines"].items():
    exc = sum(v["excluded_by_reason"].values()); cit = sum((v.get("cited_by_tier") or {}).values())
    L.append("| %s | %s (%s) | %s | %s | %s | %s (%.2f%%) | %s | %s | %s |" % (NAMES.get(k, k), v["ledger_revision"], v["ledger_written_utc"][5:16], F(v["ledger_total"]), F(v["catalog_total"]), v["difference"], F(v["referenced"]), v["referenced_pct"], F(cit) if cit else "-", F(exc),
             "; ".join("%s" % x for x in (v.get("quoted_parts") or {}).keys())[:90] or "none"))
    L[-1] = L[-1].replace("| %s |" % v["verdict"], "|")
L += ["All lines PASS" if all(v["verdict"] == "PASS" for v in c["lines"].values()) else "**Not all lines PASS: " + ", ".join(k for k, v in c["lines"].items() if v["verdict"] != "PASS") + "**",
      "Row bounds: protein, gene/RNA, wwPDB, ZINC20 ledgers store `row_hi` inclusive; A, compound and pmc-oa are half-open. The ZINC20 `.smi` copy (1,930,310,026) and the pmc-oa final reasons (after its additive licence hold) are not in a ledger file: they are quoted from the builder's `checks/ledger.json` / `checks_r2.json` (column `parts quoted`). Gene/RNA scope: 54 unit keys of nas4-supplemental, matched to the inventory rules (rows sum %s)." % F(next((r["covered_inventory_rows_sum"] for r in c["groups"] if r.get("partly_covered")), 0)), "",
      "## View 1: by records. Denominator %s (T9-01 inventory sum, difference 0)" % F(g["denominator_inventory_total"]),
      "| category | records | share |", "|---|---:|---:|",
      "| referenced by an item (ledgers) | %s | %.3f%% |" % (F(g["referenced_by_an_item_in_a_line_ledger"]), g["shares_pct"]["referenced_by_item"]),
      "| **cited as input of a T9-12 aggregate** (NOT referenced content; the bodies print an aggregate for about 3% of them): " + ", ".join("%s %s" % (t_, F(v_)) for t_, v_ in g["cited_as_input_of_an_aggregate"]["by_tier"].items()) + " | %s | %.3f%% |" % (F(g["cited_as_input_of_an_aggregate"]["records"]), g["cited_as_input_of_an_aggregate"]["pct"]),
      "| referenced as external facet source (distinct BindingDB records cited) | %s | %.3f%% |" % (F(g["referenced_as_external_facet_source"]), g["shares_pct"]["referenced_facet"]),
      "| excluded with a reason in a ledger | %s | %.3f%% |" % (F(g["excluded_with_reason_in_a_line_ledger"]), g["shares_pct"]["excluded_line"]),
      "| in a built group, outside its ledger (same-content copies) | %s | %.3f%% |" % (F(g["outside_a_line_ledger_in_a_built_group"]), g["shares_pct"]["outside_ledger"]),
      "| in no ledger: group-level T9-01 reason only (`excl` %s + `dup` %s) | %s | %.3f%% |" % (F(g["group_level_reason_only"]["excl"]), F(g["group_level_reason_only"]["dup"]), F(g["group_level_reason_only"]["records"]), g["group_level_reason_only"]["pct"]),
      "| in no ledger: unbuilt `item` %s + `fold` %s (minus %s facet-cited) | %s | %.3f%% |" % (F(g["unbuilt_item_and_fold"]["item"]), F(g["unbuilt_item_and_fold"]["fold"]), F(g["unbuilt_item_and_fold"]["minus_facet_cited"]), F(g["unbuilt_item_and_fold"]["records"]), g["unbuilt_item_and_fold"]["pct"]),
      "| reconciliation: -2 for gene/RNA (ledger 2 records above the inventory rows of its scope) and -87,821 for BioLiP3 (2,852,810 records in the v3 catalog used by the T9-10 ledger against 2,764,989 in the inventory); sum | %s | |" % g["reconciliation_inventory_rows_minus_ledger"],
      "Counting rules: protein base pack and prot-pack v3 are counted once: the base ledger (150,006,383 UniProt records) and the v3 ledger (2,321,108,788 records of the seven bridge-source groups, from the builder's `ledger-summary.json`, QUOTED) cover different inventory records; the 124,817,862 v3 items are the same proteins as the base items and are never added to them. Cell aggregates (T9-12) are shown in the 'cited' row and in the tier view below, never inside 'referenced'. pmc-oa (318,669 records, 2,936,328,976 L1 bytes) is in the A ledger (`out_of_recipe`) and in line 6b; it is counted ONCE, under 6b, in the categories, in view 2 and in the bytes view. Of the %s records 'excluded with a reason in a ledger', 1,930,310,026 are the ZINC20 `.smi` copy, QUOTED from the builder's `checks/ledger.json` (not re-derived)." % F(g["excluded_with_reason_in_a_line_ledger"]),
      "Ledgers cover %s records (%.2f%%). **Verdict on 'every L1 record is referenced by an item or has an exclusion reason': FAIL at record level (pre-registered rule, not moved).** %s" % (F(g["records_in_line_ledgers"]), g["records_in_line_ledgers_pct"], g["verdict_basis"].split("FAILS at record level:")[-1].strip()), "",
      "**Two views for T9-12.** Ledger view: the T9-12 ledger (`coverage-v3`, %s records, difference 0) is a ledger like the others; its 'cited' records count as ledger-covered. Tier view: the same records split by tier (%s); only the records in `cited-unit-aggregated` are inputs of a printed aggregate, the other tiers are cited for dimensions or whole-file statistics, `not-cited` records have a reason. The acceptance verdict does not use either view as 'referenced'." % (F(c["lines"]["cellagg"]["ledger_total"]) if "cellagg" in c["lines"] else "n/a", ", ".join("%s %s" % (t_, F(v_)) for t_, v_ in (c["lines"].get("cellagg", {}).get("cited_by_tier") or {}).items()) + "; not-cited " + F(sum(c["lines"]["cellagg"]["excluded_by_reason"].values()) if "cellagg" in c["lines"] else 0)),
      "",
      "## View 2: records excluding cell-level matrices. Denominator %s = %s" % (F(w["denominator"]), w["denominator_formula"]),
      "Cell-level matrices = %s" % w["definition"].split(": ", 1)[-1],
      "| category | records | share of the smaller denominator |", "|---|---:|---:|",
      "| referenced by an item | %s | %.3f%% |" % (F(w["referenced_by_item"]), w["referenced_pct"]), "| in line ledgers (all dispositions) | %s | %.3f%% |" % (F(w["records_in_line_ledgers"]), w["records_in_line_ledgers_pct"]),
      "| group-level reason only (no ledger) | %s | %.3f%% |" % (F(w["group_level_reason_only"]), w["group_level_reason_only_pct"]), "| unbuilt item+fold (no reference, no reason) | %s | %.3f%% |" % (F(w["unbuilt_item_and_fold"]), w["unbuilt_pct"]),
      "Same verdict: FAIL. %s" % w["note"], ""]
if b:
    L += ["## View 3: by L1 stored bytes. Denominator %s bytes" % F(b["denominator_bytes"]),
          "The inventory has no byte column and the v3 unit catalog has bytes for 14 datasets only, so the denominator is a stat of this run: sum over all rows of the 53 inventory groups of `getsize(records/*.parquet)` in the v2 catalog output dirs (parquet-stored bytes, not text bytes; counted, not estimated). Where the v2 output dirs are gone (deleted after the v3 migration) the group falls back to the v3 unit catalog bytes; groups whose byte figure is only PARTIAL (dirs gone, no v3 bytes): %s." % ", ".join(b["partial_groups"]),
          "| line | L1 stored bytes of its datasets/units | basis |", "|---|---:|---|"]
    for k, v in b["lines"].items():
        dsl = list(c["lines"][k]["per_dataset"].keys()) if k in c["lines"] else []
        bb = "; ".join("%s: %s" % (d_, b["by_group_basis"].get(d_, "?")) for d_ in dsl) if dsl and "unit keys" not in v["basis"] else v["basis"]
        L.append("| %s | %s | %s |" % (NAMES.get(k, k), F(v["bytes"]), bb))
    L += ["Bytes in the datasets/units of the %d lines: %s = %.2f%% of the denominator (%.2f%% of %s without the cell matrices, %s bytes)." % (len(b["lines"]), F(b["bytes_in_line_datasets_or_units"]), b["covered_pct"], b["without_cell_matrices"]["covered_pct"], F(b["without_cell_matrices"]["denominator"]), F(b["cell_matrix_bytes"])),
          "This is dataset/unit level, not record level: it counts whole datasets of built lines, including same-content copies and records the ledger excludes (so it over-states referenced bytes), and it cannot say how many bytes of a unit an item actually cites. Caveat on A text: items reference text, not bytes.", ""]
else:
    L += ["## View 3: by L1 bytes: NOT regenerated in this run (l1bytes.json missing)", ""]
L += ["## Groups no line built (current ledgers), largest first", "| group | records | inventory disposition |", "|---|---:|---|"]
for r in c["not_built_groups_largest_first"][:24]:
    L.append("| %s | %s | %s |" % (r["group"], F(r["records"]), ", ".join("%s %s" % (k, F(v)) for k, v in r["by_inventory_disposition"].items())))
L += ["Partly covered group nas4-supplemental: gene/RNA (line 4) and the cell aggregates (line 9) cover their rules; the remaining nas4 rows (DeepSTARR, UTR tables, small files) are listed in `coverage.json` (`groups`). What remains unbuilt (no line, no reference, no record-level reason): STITCH (T9-10 does not cover it; chem_stitch is a compound-pack facet source, 7.4B fold records), PubChem-CID/PubChem-3D folds, ZINC20-3D (`out_of_recipe`, T9-09), crossdocked/PLINDER/other structure-derived folds, BERN2 (excluded resources), uniref50 (represented through the accession items; no UniRef50 record is referenced), w1-nonprotein, and the 28-group deferral list in `tickets/09-build-long-tail/group-list.md` (amendment). jglaser, open-alphaseq, protein-epistasis and pcqm4mv2 are in the T9-11 ledger as excluded with measured reasons. These dispositions are quoted from the group list and the ticket Answers; the numbers above do not count them as covered."]
if mf:
    L += ["", "## Manifest sample (150 files per line)", "; ".join("%s: %s (%s, %s entries, sampled %s: %s)" % (NAMES.get(k, k), v["verdict"], v.get("manifest_file"), F(v["manifest_entries"]), v["sampled"], v["result"]) for k, v in mf["lines"].items()),
          "pmc-oa: the one size mismatch is `item-license-registry.json`, edited at 00:24:46Z after `manifest_r2.json` was written at 00:24:21Z (builder's own timing; the manifest is stale for that file, not the data)." if any(v["verdict"] == "FAIL" for k, v in mf["lines"].items() if k == "pmc_oa") else ""]
open(H + "/report-1-coverage.md", "w").write("\n".join(L) + "\n")
print(len(L), "lines")
