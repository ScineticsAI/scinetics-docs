---
id: T9-01
title: L1 每个数据集组应归入哪种条目类型、锚点是什么、记录数与预计条目数各是多少，没有去向的为何排除？
type: task
status: resolved
blocked_by: []
updated: 2026-11-11T18:05Z
---

## Question
L1 的每个数据集组（读 `_catalog/l1-20261101/`）归 A 文本原生 / B 实体包 / C 并入实体包的关系聚合 中的哪一类，锚点是什么，是否有跨源桥，记录数与预计条目数多少？没有去向的写排除原因。它决定后面三条建造线的范围与顺序。

## Acceptance
- 一张表，每行一个数据集组：类型、锚点、桥（有/无/不完整，指向 `20261108-bridge-expansion/` 的目录）、L1 记录数（来自目录计数，写明分母）、预计条目数（标明是计数还是推算）、排除原因。
- 表的记录数总和 = L1 目录总记录数；差额为 0，否则逐项说明。
- 写入 `maps/T9-item-card/tickets/01-coverage-inventory/inventory.md`，脚本同目录，可重跑。
- 验证：脚本重跑得到同一张表（哈希一致）。

## Assets
| name | what it is | where | result |
|---|---|---|---|
| inventory.py | rule table + generator (light, reads 56 catalog parquet files; run with /data/chai_env/bin/python -I) | maps/T9-item-card/tickets/01-coverage-inventory/inventory.py | run twice, inventory.md sha256 prefix 92ed870ce7973a05 both times |
| inventory.md / .csv | the table (group table, part table, pair checks) | same folder | total 75,613,866,371, difference 0 |

## Answer

Table: [inventory.md](inventory.md) (53 L1 groups, per-rule parts in the second table, csv alongside). Denominator: sum of the catalog `records` column over the 53 data tables of `_catalog/l1-20261101/` = **75,613,866,371**; table sum minus denominator = **0**. Three alias tables (bindingdb, pcqm4mv2, source-42887feb0c12) are not counted (the last repeats biorxiv-abstracts' 480,700).
Rerun reproduces the same md bytes (sha256 prefix 92ed870ce7973a05, two runs).

Where records go (record counts; units differ per source, so these are bookkeeping shares): own item 2.77B (3.7%), folded into a pack as facet 11.65B (15.4%), same-content copy 3.43B (4.5%), excluded for another reason 57.76B (76.4%). The excluded mass is dominated by nas4-supplemental (54.6B: single-cell expression matrix cells 43.6B, Change-seq reads 11.0B), CrossDocked pose lines 377M, BERN2 dictionaries 713M, PLINDER graph/sampling tables, ProteinGym (protected).
Own items by type: A 632.2M (finefineweb 521.8M, pubmed 45.4M est, pes2o 45.2M, pmc 4.1M, rest small); B-prot 39.42M (Swiss-Prot 575,748 count; UniRef50 clusters 38,840,027 est); B-struct 268,332 (wwPDB); B-cpd 2.05B (PubChem 2D 124,664,206 count; ZINC20 2D 1,930,310,026 est = records/2 because .smi/.txt pair counts are equal); B-gene 46.8M (RNAcentral 46.2M, SILVA 0.6M). pmc-oa fragments: item count todo.
Protein check: 575,748 + 149,430,635 accessions = 150,006,383 vs 38,840,027 clusters: ratio 0.2589 (74.1% fewer rows). This is row-count division only, not the measurement the map asks for.

Caveats (what this does not establish):
- Type, anchor and exclusion reasons are assigned by rule from source file names and the data/v1 docs, not by reading record contents. Same-content copies (.gz pairs etc.) are judged by equal record counts (pair-check table: diff 0 for pubmed, uniprot-*, uniref50, pubchem-cid, pmc, zinc; non-zero for pubchem-2d/3d, so there content equality is unverified). The catalog's own dedup flag covers 1.87B records and is reported separately, not used as the rule.
- ZINC20 2D (1.93B est items, SMILES-only tail) dominates the B-cpd count; its overlap with PubChem by InChIKey is not measured, so the compound item total may shrink a lot. Decision for T9-02/build.
- Bridges: no group has a complete bridge. Protein: partial (no full UniRef member list); structure: references only; chemical: STITCH/PubChemQC/SPICE partial, PCQM CID map missing; literature: only self-declared identifiers; PMC/pes2o/pubmed to each other not bridged. Gene/nas4 groups have none beyond gtf/DeepSTARR/DE.
- Isolation: ProteinGym and DeepSTARR groups are set to excluded; MoleculeNet (source-42887feb0c12) and protein-epistasis are folded but flagged "protected status to check" for the spec ticket. No pdbbind/PLINDER holdout handling done here.
- Not run through the executor: only catalog metadata was read (light, node-3). No reviewer run yet.


- 2026-11-11 revision after review (Fair/Spec FAIL): (1) pubchem-3d dup notes now match the pair table (diff 1,740,088; names do not pair; ~41.0M dup rows not catalog-flagged; content equality unchecked, rule-based). (2) GOA: GPA marked excl as unequal-to-GAF (diff 186,954, same-content not shown, to re-check); GPI folded as gene-product info, not a copy. (3) Pair-check text now lists pubchem-2d, pubchem-3d and stitch as non-zero; stitch is not a copy pair (links table has no gz twin). (4) S08_proteingym in source-88504af8f2ce set to excl (protected, 4,365 records); PLINDER HOLDOUT.txt excl. (5) inventory.md states the 318,669 gap = pmc-oa fragments with item count todo. (6) bridge column relabelled "family pointer, not a per-group judgement; bridge files not opened". Denominator 75,613,866,371, difference 0; two reruns identical (md 3a904f48894af191, csv 6acdbc754ef0f6e0). Status resolved; review re-check of the changed items still to run.


- 2026-11-11 revision 2 (re-check fail): (1) stitch pair-check sentence corrected from the catalog: only protein_chemical.links (7,019,540,872) has no .gz copy; chemical.aliases, chemicals, chemicals.inchikeys etc. have equal-count .gz copies. (2) Bridge column is now per group (有/无/不完整) built from the bridge directory: files matched by each group's L2 rule ids (l2-coverage.csv) and literature/refs dataset prefix, the identifier pair per file, literature/targets.parquet target rows per group, plus release.json/bridge-expansion gaps. 15 groups are 无 by file name (finefineweb, fineweb-edu, megascience, moltextnet, SFT native, jglaser, open-alphaseq, protein-epistasis, lbdd, zinc20-2d/3d, pubchem-3d, pubchem-monthly, rna-ensembles, pcqm4mv2 HOLD); the rest 不完整, none complete. Only listings, release.json and one column of targets.parquet were read; bridge file contents were not opened (unchecked). Denominator 75,613,866,371, difference 0; two reruns identical (md dfd11a0252aa348b, csv 6acdbc754ef0f6e0). Status resolved.

## Review
- Fair: FAIL — rule justifications read as facts but are unchecked or contradict the table. (1) inventory.py pubchem-3d dup note says "gz/non-gz counts differ by 406"; the table's own pair check gives 1,740,088 (gz 7,499 files 107,832,691 vs plain 7,412 files 106,092,603, file names do not pair), and 41M of that dup is not catalog-flagged (catalog dedup 66,828,554). (2) source-545bc49813eb: GPA/GPI marked excl as "the same annotation set as GAF"; GAF is 560,570,801, GPA 560,383,847 (not equal), GPI 138,479,998 is a gene-product table, not an annotation set. (3) stitch pair-check diff of -7.0B is not a pair; the answer's "non-zero for pubchem-2d/3d" omits it. Denominator, rerun and est/count labels otherwise hold (see Code).
- Spec: FAIL — (1) Contract says protected ProteinGym is not rendered, but source-88504af8f2ce S08_proteingym copies (4,365 records, incl HOLDOUT.txt) are disposition `fold`, while the dedicated ProteinGym group (source-541cbb704438) is `excl`. (2) Disposition table "own item" 2,774,040,573 vs "Items by type" total 2,773,721,904: the 318,669 gap is pmc-oa-xml-txt-partial (item, count todo), unexplained in inventory.md. (3) Bridge column is one family-level string per rule (e.g. the "chemical/ ... partial" text on pubchem-cid/2d/3d), not a per-group 有/无/不完整 judged against the bridge directory.
- Code: PASS — denominator recomputed independently: sum of `records` over the 53 data tables of _catalog/l1-20261101 = 75,613,866,371 (54 tables with a records column give 75,614,347,071; the extra 480,700 is source-42887feb0c12-source-aliases); table difference 0, no unmatched dataset, per-group assert on part sums. Rerun in a scratch copy (/data/chai_env/bin/python -I): md sha256 92ed870c...c7c25f and csv sha256 0c592886...4c9d2 identical to the files in the folder. nas4 spot values (expression-atlas 43,597,476,496; change-seq 10,959,985,481), zinc .smi = .txt = 1,930,310,026, and pmc-oa (21 fragment rows, 318,669) match the catalog.

### Re-check 2026-11-11 (changed items only)
- Fair: FAIL (wording only) — verified fixed: pubchem-3d note now states 7,499/107,832,691 vs 7,412/106,092,603, diff 1,740,088, ~41.0M not catalog-flagged, content unchecked (matches catalog); GPA 560,383,847 vs GAF 560,570,801 (diff 186,954, stated unchecked) and GPI 138,479,998 now `fold` as gene-product info (matches catalog); stitch pair-check now said not to be a pair test. Still wrong: the stitch note says "only the aliases table has a .gz counterpart"; the catalog shows .gz counterparts with equal counts for chemical.aliases (174,324,326), chemicals (116,224,359), chemicals.inchikeys (68,373,241) and others, and only protein_chemical.links (7,019,540,872) has none. Fix the sentence in inventory.py and rerun.
- Spec: FAIL — ProteinGym S08 copies (4,365) now `excl` (Contract met); the 318,669 gap is stated (= pmc-oa-xml-txt-partial fragments, item count `todo`), acceptable as labelled because it is flagged todo and not counted in the item totals. The bridge column is honestly relabelled "family-level pointer, bridge files not opened", but the Acceptance asks for a bridge status per group (有/无/不完整); a pointer does not meet it. Either fill the status per group from `20261108-bridge-expansion.md` and the bridge directories, or the desk amends the Acceptance with a dated note.
- Code: PASS — rerun in a scratch copy gives md sha256 prefix 3a904f48894af191 and csv 6acdbc754ef0f6e0, byte-identical to the folder and to the worker's values; denominator 75,613,866,371, difference 0, 53 groups, none unmatched.

### Re-check 2 2026-11-11 (changed parts only)
- Fair: PASS — stitch note corrected: protein_chemical.links (7,019,540,872) is the only large table without a .gz copy; chemical.aliases/chemicals/inchikeys have equal-count .gz copies (matches catalog). Bridge statuses are labelled as inferred from names/listings with contents unchecked.
- Spec: PASS — the per-group 有/无/不完整 column now exists and its basis is stated. Spot checks against `_l2_bridges/20261108-expansion/`: zinc20-2d, pubchem-3d, moltextnet = 无 (no file by those names in the tree); pcqm4mv2 = 无-on-hold (only chemical/pcqm-hold/manifest.json); pdbbind 不完整 (structure/prot_pdbbind-{explicit-pdb-ccd,source-objects}.parquet exist); pes2o-v3 不完整 (literature/refs/pes2o-v3--lit_pes2o.parquet exists; targets.parquet target_dataset count 29,416,580 re-derived); pmc-common-pile 不完整 (targets.parquet count 325,799 re-derived); wwpdb-mmcif and stitch 不完整 (refs files exist). release.json status REVIEWED_SCOPED_DELIVERY_WITH_EXPLICIT_GAPS, family counts 32 SCOPED_BUILT_WITH_GAPS + 6 EXISTING_ONLY_WITH_GAPS, so "no group complete" holds and 不完整 is safe. Accepted as meeting the Acceptance because it is a status per group with its basis (name match, contents unchecked) written in the table; the weak side is 无 (name-only, a group bridged under another name would be missed: open-alphaseq, jglaser, lbdd, protein-epistasis, rna-ensembles are 无 on that basis). The pmc-oa item count stays `todo`, as labelled.
- Code: PASS — rerun in a scratch copy: md sha256 prefix dfd11a0252aa348b, csv 6acdbc754ef0f6e0, byte-identical to the folder; denominator 75,613,866,371, difference 0, 53 groups, none unmatched.
