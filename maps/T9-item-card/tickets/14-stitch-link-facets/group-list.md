# T9-14 STITCH group list

Written 2026-11-12T07:2xZ before any build. Denominator: 7,737,384,724 L1 records of dataset `stitch` (T9-01 `inventory.csv`; the v2 catalog `/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/stitch.parquet` gives the same total by file: 129 units, counts below are its `records` sums). The "bridge state" column is what the released bridges `_l2_bridges/20261108-expansion/chemical/{stitch,stitch-paths-factorized,string}` say; the "build / exclude" column is the plan, to be replaced by measured numbers in dated revisions at the bottom.

| # | group (source file) | L1 records | type | anchor | bridge state (released) | plan |
|---|---|---:|---|---|---|---|
| 1 | `protein_chemical.links.v5.0.tsv`, combined_score >= 700 | 185,180,346 (L2 `ixn-stitch-links-hc700-v1` outcomes.extracted) | C relation | STITCH chemical -> PubChem CID; STRING protein -> UniProt | both ends admitted 28,294,942 rows (5,612,461 unique-unique, 22,682,481 ambiguous sets); protein end missing 61,468,984; chemical end missing 30,452,403; neither 64,964,017 | build: compound-side facet `protein_link` v4 for rows whose chemical end is a unique CID and whose STRING id has a unique UniProt; the rest per class, see revisions |
| 2 | same file, combined_score < 700 | 6,834,360,526 (L2 outcomes.skipped) | C relation | same | never parsed to L2 | exclude below threshold 700 (pre-registered); exact score histogram from a full L1 scan |
| 3 | `chemicals.v5.0.tsv` | 116,224,359 | chemical table (id, name, MW, SMILES) | STITCH chemical | typed-id convention ledger only (reference-only) | bridge input; content judged in revision |
| 4 | `chemicals.v5.0.tsv.gz` | 116,224,359 | gz copy of 3 | - | - | duplicate of 3, evidence: record-level comparison to be measured |
| 5 | `chemicals.inchikeys.v5.0.tsv` | 68,373,241 | chemical -> InChIKey, source_cid | STITCH chemical | explicit ledger: 55,221,890 CID and full key agree, 13,143,391 CID not in installed PubChem 2D, 219 same connectivity other layer, 7,741 different stated structure | bridge input (it is the explicit chemical bridge) |
| 6 | `chemicals.inchikeys.v5.0.tsv.gz` | 68,373,241 | gz copy of 5 | - | - | duplicate of 5, evidence to be measured |
| 7 | `chemical.aliases.v5.0.tsv` | 174,324,326 | alias text and source | STITCH chemical | L2 `ixn_stitch_aliases` exists | judged in revision (crossref facet only if non-duplicative) |
| 8 | `chemical.aliases.v5.0.tsv.gz` | 174,324,326 | gz copy of 7 | - | - | duplicate of 7, evidence to be measured |

Check of the sum: 185,180,346 + 6,834,360,526 + 2 x (116,224,359 + 68,373,241 + 174,324,326) = 7,737,384,724.

## Revision 2026-11-12 (T9-14 worker, after the build; the table above is the pre-build plan and is kept as written)
Denominator 7,737,384,724 checked: the catalog's 129 units sum to it; the link scan (123 units, 7,019,540,872 rows) matches the catalog with difference 0. "Represented" means a rendered (compound, UniProt) line in a body; "counted" means only in a section header.
| # | group | records | final disposition | evidence |
|---|---|---:|---|---|
| 1 | links, score >= 700 | 185,180,346 | represented 2,233,935 (2,233,623 shown + 312 collapsed); counted only 5,628,901 (cap 32); excluded 177,317,510: chem_ambiguous 72,798,434, chem_unmapped 91,539,210, prot_unmapped 12,813,217, prot_ambiguous 166,649 | `ledger/hc700-state.parquet`, `ledger-summary.json`; protein-first view in the Answer |
| 2 | links, score < 700 | 6,834,360,526 | excluded below the threshold | `results/score_hist.json` (exact, all rows) |
| 3 | `chemicals.v5.0.tsv` | 116,224,359 | excluded: no new content (STITCH SMILES = pack structure, connectivity level, 98.3% of n = 49,994) | `results/sample_tables.json` |
| 4 | `chemicals.v5.0.tsv.gz` | 116,224,359 | canonical copy of 3 (catalog dedup class `a` on the plain file) | catalog + receipt `/nas/nas8/users/wzc/audits/l1-v3-20261104/dedup/stitch/receipts/54028a889517a73e.json` |
| 5 | `chemicals.inchikeys.v5.0.tsv` | 68,373,241 | duplicate copy of 6 | receipt `e1abbb2f44523f48.json` (same directory) |
| 6 | `chemicals.inchikeys.v5.0.tsv.gz` | 68,373,241 | bridge input, read in full (E1 55,221,890 ids, E2 35,646,115 ids); not text | `{chemical-map manifest}` in `results/bridge_chem_manifest.json` |
| 7 | `chemical.aliases.v5.0.tsv` | 174,324,326 | duplicate copy of 8 | receipt `034ee48df4c7276b.json` |
| 8 | `chemical.aliases.v5.0.tsv.gz` | 174,324,326 | excluded: PubChem depositor synonyms with unlabelled numeric source codes (39.5% of n = 31,584,256) | `results/sample_tables.json` |
| 9 | reverse protein-side facet (not a source group; derived from group 1) | 6,328,128 pairs, 882,464 proteins | excluded: condition (b) not shown (needs 882,464 protein bodies re-rendered through the T9-04/T9-10 renderers; cost not measured); (a) measured 9.3% overlap; ranked table kept at `protein_side/top32_by_uniprot.parquet` | `results/ledger_check.json` (`reverse`) |
Check: 177,317,510 + 2,233,935 + 5,628,901 + 6,834,360,526 + 717,843,852 = 7,737,384,724 (rows 1-2 sum to the 7,019,540,872 link rows).
