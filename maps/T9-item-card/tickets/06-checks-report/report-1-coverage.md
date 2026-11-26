# T9-06 part 1: coverage (check 1), regenerated 2026-11-12T07:38:20Z

Ledger revision per line (written): A `coverage-final-r5` (11-12T03:21Z); protein `coverage-final` (11-11T18:04Z); compound `coverage-final.parquet` (11-11T19:49Z); gene_rna `coverage-final-r3` (11-12T03:21Z); struct `coverage-final-r2` (11-11T22:07Z); zinc `coverage` (11-11T22:24Z); pmc_oa `coverage` (11-11T21:28Z); small `coverage-v2.parquet` (11-12T01:36Z); protv3 `ledger-summary.json` (11-12T03:13Z); cellagg `coverage-v3.parquet` (11-12T06:27Z).

Source `coverage.json`, `l1bytes.json` in `/nas/nas3/users/wzc/datasets/training-items-v1/t9-06-checks-20261111`. Lines: 1 A text, 2 protein, 3 compound, 4 gene/RNA, 5 wwPDB, 6a ZINC20 2D, 6b pmc-oa, 7 small mol (incl. qm9 patch), 8 protein bridge facets (T9-10, prot-pack v3), 9 cell aggregates (T9-12).

## Per line: current ledger revision against the L1 catalog (PASS: difference 0, 0 gaps, 0 overlaps, every excluded run has a reason)
| line | ledger revision (written) | ledger records | catalog records | diff | referenced by an item | cited as aggregate input | excluded with reason | parts quoted |
|---|---|---:|---:|---:|---:|---:|---:|---|
| 1 A text | coverage-final-r5 (11-12T03:21) | 682,016,749 | 682,016,749 | 0 | 626,375,033 (91.84%) | - | 55,641,716 | none |
| 2 protein | coverage-final (11-11T18:04) | 150,006,383 | 150,006,383 | 0 | 150,006,383 (100.00%) | - | 0 | none |
| 3 compound | coverage-final.parquet (11-11T19:49) | 125,234,916 | 125,234,916 | 0 | 124,637,872 (99.52%) | - | 597,044 | none |
| 4 gene/RNA | coverage-final-r3 (11-12T03:21) | 86,571,640 | 86,571,640 | 0 | 57,071,356 (65.92%) | - | 29,500,284 | none |
| 5 wwPDB | coverage-final-r2 (11-11T22:07) | 268,332 | 268,332 | 0 | 266,662 (99.38%) | - | 1,670 | none |
| 6a ZINC20 2D | coverage (11-11T22:24) | 3,860,620,052 | 3,860,620,052 | 0 | 1,884,016,434 (48.80%) | - | 1,976,603,618 | alias_of_txt_copy(.smi copy; quoted from checks/ledger.json: positional pair check equal i |
| 6b pmc-oa | coverage (11-11T21:28) | 318,669 | 318,669 | 0 | 38,073 (11.95%) | - | 280,596 | final_reasons |
| 7 small mol (incl. qm9 patch) | coverage-v2.parquet (11-12T01:36) | 18,721,201 | 18,721,201 | 0 | 411,183 (2.20%) | - | 18,310,018 | none |
| 8 protein bridge facets (T9-10, prot-pack v3) | ledger-summary.json (11-12T03:13) | 2,321,108,788 | 2,321,108,788 | 0 | 1,127,054,814 (48.56%) | - | 1,194,053,974 | ledger |
| 9 cell aggregates (T9-12) | coverage-v3.parquet (11-12T06:27) | 54,557,461,977 | 54,557,461,977 | 0 | 0 (0.00%) | 54,258,467,364 | 298,994,613 | none |
All lines PASS
Row bounds: protein, gene/RNA, wwPDB, ZINC20 ledgers store `row_hi` inclusive; A, compound and pmc-oa are half-open. The ZINC20 `.smi` copy (1,930,310,026) and the pmc-oa final reasons (after its additive licence hold) are not in a ledger file: they are quoted from the builder's `checks/ledger.json` / `checks_r2.json` (column `parts quoted`). Gene/RNA scope: 54 unit keys of nas4-supplemental, matched to the inventory rules (rows sum 54,644,033,615).

## View 1: by records. Denominator 75,613,866,371 (T9-01 inventory sum, difference 0)
| category | records | share |
|---|---:|---:|
| referenced by an item (ledgers) | 3,969,877,810 | 5.250% |
| **cited as input of a T9-12 aggregate** (NOT referenced content; the bodies print an aggregate for about 3% of them): cited-unit-aggregated 16,132,434,865, cited-statistics-only 10,958,894,998, cited-dimension-only 27,167,137,501 | 54,258,467,364 | 71.757% |
| referenced as external facet source (distinct BindingDB records cited) | 1,553,846 | 0.002% |
| excluded with a reason in a ledger | 3,573,664,864 | 4.726% |
| in a built group, outside its ledger (same-content copies) | 275,290,771 | 0.364% |
| in no ledger: group-level T9-01 reason only (`excl` 2,502,564,021 + `dup` 1,173,303,290) | 3,675,867,311 | 4.861% |
| in no ledger: unbuilt `item` 38,840,027 + `fold` 9,821,946,047 (minus 1,553,846 facet-cited) | 9,859,232,228 | 13.039% |
| reconciliation: -2 for gene/RNA (ledger 2 records above the inventory rows of its scope) and -87,821 for BioLiP3 (2,852,810 records in the v3 catalog used by the T9-10 ledger against 2,764,989 in the inventory); sum | -87823 | |
Counting rules: protein base pack and prot-pack v3 are counted once: the base ledger (150,006,383 UniProt records) and the v3 ledger (2,321,108,788 records of the seven bridge-source groups, from the builder's `ledger-summary.json`, QUOTED) cover different inventory records; the 124,817,862 v3 items are the same proteins as the base items and are never added to them. Cell aggregates (T9-12) are shown in the 'cited' row and in the tier view below, never inside 'referenced'. pmc-oa (318,669 records, 2,936,328,976 L1 bytes) is in the A ledger (`out_of_recipe`) and in line 6b; it is counted ONCE, under 6b, in the categories, in view 2 and in the bytes view. Of the 3,573,664,864 records 'excluded with a reason in a ledger', 1,930,310,026 are the ZINC20 `.smi` copy, QUOTED from the builder's `checks/ledger.json` (not re-derived).
Ledgers cover 61,802,010,038 records (81.73%). **Verdict on 'every L1 record is referenced by an item or has an exclusion reason': FAIL at record level (pre-registered rule, not moved).** acceptance 'every L1 record is referenced by an item or has an exclusion reason' FAILS at record level (pre-registered rule, not moved): line ledgers cover 61,802,010,038 of the records (of which 54,258,467,364 are only CITED as input of T9-12 aggregates); 3,675,867,311 (4.8614%) have only a T9-01 group-level reason (excl+dup) and sit in no ledger; 9,859,232,228 (13.0389%) are unbuilt item/fold dispositions with neither a reference nor a reason

**Two views for T9-12.** Ledger view: the T9-12 ledger (`coverage-v3`, 54,557,461,977 records, difference 0) is a ledger like the others; its 'cited' records count as ledger-covered. Tier view: the same records split by tier (cited-unit-aggregated 16,132,434,865, cited-statistics-only 10,958,894,998, cited-dimension-only 27,167,137,501; not-cited 298,994,613); only the records in `cited-unit-aggregated` are inputs of a printed aggregate, the other tiers are cited for dimensions or whole-file statistics, `not-cited` records have a reason. The acceptance verdict does not use either view as 'referenced'.

## View 2: records excluding cell-level matrices. Denominator 21,056,404,394 = 75,613,866,371 - 54,557,461,977
Cell-level matrices = nas4-supplemental rules ['change-seq', 'expression-atlas-human'] (expression-atlas-human cell rows, change-seq reads); every other group stays in
| category | records | share of the smaller denominator |
|---|---:|---:|
| referenced by an item | 3,969,877,810 | 18.854% |
| in line ledgers (all dispositions) | 7,244,548,061 | 34.405% |
| group-level reason only (no ledger) | 3,675,867,311 | 17.457% |
| unbuilt item+fold (no reference, no reason) | 9,859,232,228 | 46.823% |
Same verdict: FAIL. same record-level acceptance, same verdict; this view only removes the cell-level matrices (and the T9-12 ledger that covers them) from numerators and denominator

## View 3: by L1 stored bytes. Denominator 6,788,718,261,689 bytes
The inventory has no byte column and the v3 unit catalog has bytes for 14 datasets only, so the denominator is a stat of this run: sum over all rows of the 53 inventory groups of `getsize(records/*.parquet)` in the v2 catalog output dirs (parquet-stored bytes, not text bytes; counted, not estimated). Where the v2 output dirs are gone (deleted after the v3 migration) the group falls back to the v3 unit catalog bytes; groups whose byte figure is only PARTIAL (dirs gone, no v3 bytes): bern2, nas4-supplemental, pmc-common-pile, protein-epistasis, pubchem-cid, pubmed, rna-ensembles, source-541cbb704438, stitch, w1-nonprotein.
| line | L1 stored bytes of its datasets/units | basis |
|---|---:|---|
| 1 A text | 2,271,352,908,968 | pubmed: PARTIAL: 987 of 3232 v2 dirs are gone and the dataset has no v3 bytes; only the v2 dirs found are counted; biorxiv-abstracts-api-partial: v2 dirs (all 17 present); biorxiv-europe-pmc: v2 dirs (all 700 present); pes2o-v3: v2 dirs (all 196 present); pmc-common-pile: PARTIAL: 17 of 34 v2 dirs are gone and the dataset has no v3 bytes; only the v2 dirs found are counted; finefineweb: v2 dirs (all 5220 present); fineweb-edu-sample-10bt: v2 dirs (all 14 present); moltextnet: v2 dirs (all 1 present); source-ccf889fe6089: v2 dirs (all 1 present); uspto-rxn-interleaved: v2 dirs (all 4 present); pmc-oa-xml-txt-partial: v2 dirs (all 21 present) |
| 2 protein | 92,666,594,368 | uniprot-swiss-prot: v3 unit catalog bytes (2 of 2 v2 dirs are gone; v2-dir bytes found: 0); uniprot-trembl: v3 unit catalog bytes (22 of 22 v2 dirs are gone; v2-dir bytes found: 0) |
| 3 compound | 74,255,258,589 | pubchem-2d-sdf: v3 unit catalog bytes (721 of 722 v2 dirs are gone; v2-dir bytes found: 116717) |
| 4 gene/RNA | 25,309,754,012 | v2 dirs of the unit keys named by the ledger |
| 5 wwPDB | 44,347,847,773 | wwpdb-mmcif: v3 unit catalog bytes (259351 of 259351 v2 dirs are gone; v2-dir bytes found: 0) |
| 6a ZINC20 2D | 177,198,682,799 | zinc20-2d: v2 dirs (all 8550 present) |
| 6b pmc-oa | 2,936,328,976 | pmc-oa-xml-txt-partial: v2 dirs (all 21 present) |
| 7 small mol (incl. qm9 patch) | 5,988,691,839 | lbdd: v2 dirs (all 11 present); jglaser-binding-affinity: v2 dirs (all 2 present); open-alphaseq: v2 dirs (all 18 present); protein-epistasis: PARTIAL: 13 of 4490 v2 dirs are gone and the dataset has no v3 bytes; only the v2 dirs found are counted; pcqm4mv2: v3 unit catalog bytes (1 of 1 v2 dirs are gone; v2-dir bytes found: 0); source-42887feb0c12: v2 dirs (all 15 present) |
| 8 protein bridge facets (T9-10, prot-pack v3) | 82,435,279,959 | source-545bc49813eb: v2 dirs (all 402 present); source-1b5a15586ce7: v2 dirs (all 244 present); source-0975d15c28a0: v2 dirs (all 7 present); source-1fd0ec1af2eb: v2 dirs (all 4 present); source-10e11a844d41: v2 dirs (all 1 present); source-d5915ab673d7: v2 dirs (all 66 present); biolip3: v3 unit catalog bytes (1976 of 1981 v2 dirs are gone; v2-dir bytes found: 204558327) |
| 9 cell aggregates (T9-12) | 1,983,449,205,496 | v2 dirs of the unit keys named by the ledger |
Bytes in the datasets/units of the 10 lines: 4,757,004,223,803 = 70.07% of the denominator (57.72% of 4,805,269,056,193 without the cell matrices, 1,983,449,205,496 bytes).
This is dataset/unit level, not record level: it counts whole datasets of built lines, including same-content copies and records the ledger excludes (so it over-states referenced bytes), and it cannot say how many bytes of a unit an item actually cites. Caveat on A text: items reference text, not bytes.

## Groups no line built (current ledgers), largest first
| group | records | inventory disposition |
|---|---:|---|
| stitch | 7,737,384,724 | fold 7,378,462,798, dup 358,921,926 |
| pubchem-cid | 1,335,098,764 | dup 667,549,382, fold 667,549,382 |
| source-3361f6950cf1 | 1,238,576,187 | fold 39,985,812, excl 1,198,590,375 |
| zinc20-3d | 1,108,458,842 | fold 1,108,458,842 |
| bern2 | 713,324,085 | excl 713,324,085 |
| crossdocked2020-v1-3 | 426,049,339 | fold 48,767,419, excl 377,281,920 |
| w1-nonprotein | 391,908,169 | fold 391,908,169 |
| pubchem-3d | 213,925,294 | dup 107,832,691, fold 106,092,603 |
| uniref50 | 77,680,054 | dup 38,840,027, item 38,840,027 |
| source-541cbb704438 | 76,409,032 | excl 76,409,032 |
| proteina-training-index | 67,401,532 | fold 67,401,532 |
| rna-ensembles | 37,888,389 | excl 37,888,389 |
| source-2057c99a8d47 | 23,592,042 | excl 23,592,042 |
| ppiref | 4,543,865 | fold 4,543,865 |
| pubchemqc-jcim2017-b3lyp | 3,982,424 | excl 1, fold 3,982,423 |
| bindingdb | 3,237,052 | fold 3,237,052 |
| pdbbind | 595,652 | fold 595,652 |
| crossdocked2020-v1-3--ppiref | 447,299 | excl 447,299 |
| pubchem-description-text | 430,202 | fold 430,202 |
| pubchem-monthly-sdf | 318,528 | dup 159,264, fold 159,264 |
| source-88504af8f2ce | 261,412 | excl 4,366, fold 257,046 |
| source-995e05b92c35 | 113,986 | fold 113,986 |
| biorxiv-europepmc-benchmark-probe | 10,082 | excl 10,082 |
Partly covered group nas4-supplemental: gene/RNA (line 4) and the cell aggregates (line 9) cover their rules; the remaining nas4 rows (DeepSTARR, UTR tables, small files) are listed in `coverage.json` (`groups`). What remains unbuilt (no line, no reference, no record-level reason): STITCH (T9-10 does not cover it; chem_stitch is a compound-pack facet source, 7.4B fold records), PubChem-CID/PubChem-3D folds, ZINC20-3D (`out_of_recipe`, T9-09), crossdocked/PLINDER/other structure-derived folds, BERN2 (excluded resources), uniref50 (represented through the accession items; no UniRef50 record is referenced), w1-nonprotein, and the 28-group deferral list in `tickets/09-build-long-tail/group-list.md` (amendment). jglaser, open-alphaseq, protein-epistasis and pcqm4mv2 are in the T9-11 ledger as excluded with measured reasons. These dispositions are quoted from the group list and the ticket Answers; the numbers above do not count them as covered.

## Manifest sample (150 files per line)
1 A text: PASS (manifest.json, 95,249 entries, sampled 150: {'ok': 150}); 2 protein: PASS (manifest.json, 27,526 entries, sampled 150: {'ok': 150}); 3 compound: PASS (manifest.json, 2,515 entries, sampled 150: {'ok': 150}); 4 gene/RNA: PASS (manifest.json, 1,860 entries, sampled 150: {'ok': 150}); 5 wwPDB: PASS (manifest.json, 2,105 entries, sampled 150: {'ok': 150}); 6a ZINC20 2D: PASS (manifest.json, 18,865 entries, sampled 150: {'ok': 150}); 6b pmc-oa: FAIL (manifest_r2.json, 111 entries, sampled 111: {'ok': 110, 'size': 1}); 7 small mol (incl. qm9 patch): PASS (manifest.json, 44 entries, sampled 44: {'ok': 44}); 8 protein bridge facets (T9-10, prot-pack v3): N/A (manifest.json, 0 entries, sampled 0: {'no_file_list': True}); 9 cell aggregates (T9-12): PASS (manifest.json, 26 entries, sampled 26: {'ok': 26})
pmc-oa: the one size mismatch is `item-license-registry.json`, edited at 00:24:46Z after `manifest_r2.json` was written at 00:24:21Z (builder's own timing; the manifest is stale for that file, not the data).
