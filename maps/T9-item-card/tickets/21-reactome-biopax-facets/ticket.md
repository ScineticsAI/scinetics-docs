---
id: T9-21
title: Reactome 的 BioPAX 与图数据库片段（18,245,419 条）能否经 rdf-id 遍历做成蛋白条目的复合物/通路成员刻面，被表示的蛋白和行有多少？
type: task
status: resolved (driver, 2026-11-12; evidence-backed exclusion, nothing built; review Fair/Spec wording fixed and checked by the driver against results/, Code PASS)
blocked_by: []
updated: 2026-11-12T11:54:25Z
---


## Question
T9-10 只用了 Reactome 的 SBML（23,323 条被引用），其余 18,245,419 条 BioPAX（16 个物种的 .owl）和 neo4j 图片段记为 `out_of_recipe`；T9-16 记明阻塞项是 BioPAX `Complex` → `ProteinReference` → UniProt 的遍历未写。写出该遍历后，复合物组成、反应和通路层级能给多少个蛋白条目增加刻面，渲染后多少字节？

## Expected yield (T9-18 probe `results/probes/reactome_kinds.json`; guess where stated)
- 抽样 8 个单元、n=49,396 条：BioPAX 片段均 552 B，图片段均 451 B（总计约 10 GB 原始字节）；组内 BioPAX 在 Homo_sapiens.owl 为 546,715 条，另有 15 个物种文件和 graphdb 片段。
- 被表示的内容是已有 Reactome 蛋白（T9-10：89,616 个蛋白有合并行）的复合物/通路成员关系：**猜测** ≤ 89,616 × 32 行 × 120 B ≈ 340 MB；本票第一步是一次带 n 的计时抽样来替换这个猜测。

## Acceptance
- 先做遍历的小样本（n 与耗时写明）并给出可挂接到 UniProt 的 Complex 数、反应数；再决定建或排除（排除要附样本证据）。
- 账本：18,245,419 条每条一个状态，差额 0；被引用 vs 被表示分列。
- 隔离与许可：Reactome 许可字串从 T9-13 登记读取，不手输；受保护蛋白序列检查沿用 T9-10 的方法。
- 重放、同种子真重建。

## Assets
| name | what it is | where | result |
|---|---|---|---|

## Assets
| name | what it is | where | result |
|---|---|---|---|
| traversal code | BioPAX rdf-id traversal: Complex -> component (recursive) -> Protein -> entityReference -> ProteinReference -> xref -> UniProt id | code/trav.py, code/est.py, code/runall.py | below |
| graph-part probe | label and relationship type count over the first row group of each of the 34 graph parts | code/neo2.py | below |
| ledger | unit-level exclusion ledger (66 units, 18,245,419 + 23,604 SBML = 18,269,023) | code/ledger.py, results/ledger_units.csv | difference 0 |
| per-species traversal | one JSON line per .owl file | results/trav_per_species.jsonl | below |
No executor jobs: the whole sample ran on node-3 in about 25 s of single-threaded reading (light inspection). Catalog: v2 `/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/source-d5915ab673d7.parquet` (the group is not in the T2 v3 conversion path used here; the unit outputs are the same L1 files T9-18 probed).

## Answer
**Decision: excluded, not built. Records cited 0 of 18,245,419; records represented 0 (no facet, no output directory, no body changed).** The traversal works; the draft output is 22.9 MB, and about 46-115 MB if member names are added (my guess of 2 to 5 times, unmeasured), against the 340 MB guess. It adds a facet for 49,844 distinct accessions = 0.033% of the 150,006,383 pack items (distinct accessions divided by items).

Timed sample (all 15 BioPAX `.owl` files, n = 3,751,386 elements that carry an rdf:ID; the 15 `owl:Ontology` headers have none and are not counted, so the ledger E1 total is 3,751,401; one process; 21.8 s in my run of `code/est.py`, 24.2 s in the reviewer's, 28.0 s as the sum of read_s+trav_s in the per-file lines, so 22-28 s (26.0 s in the saved rerun), about 130,000-170,000 records/s; output saved in results/est_output.txt). Traversal: Complex components resolved recursively through nested Complexes, Protein -> ProteinReference -> UnificationXref with db starting "UniProt".
- Complexes 112,226 in total (Homo_sapiens 17,565); with at least one UniProt member 95,648 (human 15,013); sums of the per-species lines in results/trav_per_species.jsonl.
- Distinct UniProt accessions in any complex across the 15 species: 49,844 (human 6,523); (accession, complex) pairs 391,724; reactions with a UniProt participant (human) 11,019, human accessions in reactions 5,409; human pathways 2,883.
- Draft rendered size: one line per (protein, complex), at most 16 per protein like the existing Reactome pathway section, text "- <complex displayName> [<species>]: complex of N components": 275,772 lines, 22.9 MB. Versus the guess of 89,616 proteins x 32 rows x 120 B = 340 MB, which is on a different basis (32 lines per protein, 120 B per line): 49,844 proteins is 0.56x of 89,616; my draft is at most 16 lines per protein and no member names, 275,772 lines of 83 B on average. On the guess's own basis (32 lines cap, 120 B) the pair count 391,724 allows at most 391,724 x 120 B = 47 MB, since pairs not lines are the limit; with the 2-5x member-name guess the draft is 46-115 MB. So 'far below 340 MB' holds at roughly 3-7x, not 15x. This is a draft format of mine, not a recipe; listing member names would add perhaps a factor of 2 to 5 (a guess, unmeasured), still well below the guess.
- Overlap with the 89,616 proteins that already have the SBML pathway section (T9-10 cand/pw) was not measured (akey is an index, no accession map read). The complex facet would be new information for those proteins (BioPAX complexes, not pathway lists), but Reactome complexes are projections of the same curated human set, so the 8 non-human mammals repeat human complexes (e.g. 4,000-5,500 accessions each).

Graph database fragments (14,494,017 records in 34 parts): the content is the same Reactome data in a different shape (sample n = 139,264 records, the first row group of each part, 0.96%: Complex nodes 3,351 = 2.4% of the sample, hasComponent 1,893, referenceEntity 1,534 relationships; most records are provenance such as created, author, release, referenceDatabase, DatabaseIdentifier). A traversal there would need a global node id join over all parts; it was not written or run (counts: results/graph_sample_counts.txt), so "same 49.8 k proteins" is an expectation from the shared source, not a measurement.

Why stopped (post-hoc rule: the ticket's Acceptance has no threshold; the coordinator's instruction was to stop early if the yield is far below the guess; the number driving it is 49,844 accessions / about 23-115 MB versus 89,616 / 340 MB): yield below what a pack-level patch segment justifies (22.9 MB for 0.03% of 150,006,383 items against the cost of a full build with screens, replay and rebuild). It is a reasoned exclusion on size, not a failure of the traversal. Reopen if the desk wants complexes for the 49,844 proteins; the code for the traversal is in code/ and reads all 15 files in 22 s, so a build would be small.

Ledger (`results/ledger_units.csv`): unit level, not per record: 66 units; 15 .owl units and 34 graph parts + schema = 18,245,419 records in state E1 (BioPAX, traversal tested) or E2 (graph, same content, sampled); 16 SBML rows (one URI, `all_species.3.1.sbml.tgz`) = 23,604 records are T9-10's scope: T9-18 gives 23,323 of them cited and 281 with a ledger reason; the CSV does not split them per unit. Sum 18,269,023, difference 0 against the group total of T9-18. A per-record ledger was not written because nothing is built.

Licence: the T9-13 registry (`13-licence-verification/licence-retag-sources.json`, row F07 Reactome) records CC0 from reactome.org/license (retrieved 2026-11-12T02:51:31Z), tag CLEAN_ALLOW; its source label covers the SBML file, and the W1 manifest label (CC BY 4.0) differs. Nothing was tagged by this ticket since no item was written.

Not done because excluded: protected-record screens, replay, same-seed rebuild, spec-page diff (no spec change, no diff file). Labelled expectations: graph yield equals BioPAX yield; rendered size with member names.

## Log
- 2026-11-12T11:54:25Z claimed and resolved by T9-21 implementer; no jobs outlive the session. Where I stopped: nothing running.
