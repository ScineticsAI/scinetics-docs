# T9-06 part 3: isolation and licence (check 4)

Floor weakened by the user: protected content must not be in a train item; indirect homology is only reported. PARTLY_QUOTED = hold counts recomputed from the patch tables, screen results quoted from the builder's Answer.

| line | verdict | what was recomputed (counted) | what is quoted | file state |
|---|---|---|---|---|
| 1 A text | PASS | fresh 1% sample: 6,545,116 chunks, 890 exact hits, 890 held by the isolation patch, 0 not held; isolation_hold items 85,163 | - | regenerated 11-12T06:39Z |
| 2 protein | PASS | 8,591,248 records in 400 parts: 2086 exact registry matches, all in the seq_withheld patch (0 unpatched) | - | regenerated 11-12T07:59Z |
| 3 compound | PASS | 38,511 full-InChIKey matches over the whole anchor index, status {'no_body_core_withheld': 26331, 'rebuilt_v3_without_base_facets': 12180, 'unpatched_matched_items_with_body': 0} | - | regenerated 11-12T08:03Z |
| 4 gene/RNA | PASS | hold counts equal the T9-07 Answer; fresh 15% RNA sample: 302 exact hits, 0 not held | - | regenerated 11-12T08:02Z |
| 5 wwPDB | PASS | hold counts equal the T9-08 Answer; 2011 final bodies screened: 0 exact hits; protected ids in final bodies 0 | - | regenerated 11-12T07:45Z |
| 6a ZINC20 | PARTLY_QUOTED | hold rows recomputed: 4,718 {'train': 4675, 'test': 19, 'dev': 24} | QUOTED: {"hold_items": 4718, "protected_first_rows": 20234, "also_pubchem_items": 15516, "sample_bodies_screened": 1615099, "sample_exact": 0, "sample_neighbour": "63 + 522", "full_population_molecule_screen": "not run (T9-09 Answer)", "label": "QUOTED: not re-run by  | regenerated 11-12T07:47Z |
| 6b pmc-oa | PARTLY_QUOTED | hold rows recomputed: 56 {} | QUOTED: {"hold_items": 56, "neighbours": 131, "screen": "full text13 + sequence-hash screen of all 159,195 chunks (T9-09 Answer)", "label": "QUOTED: not re-run by T9-06"} | regenerated 11-12T08:04Z |
| 7 small mol | PARTLY_QUOTED | hold rows recomputed: 294 {'train': 292, 'dev': 1, 'test': 1} | QUOTED: {"hold_items": null, "registered_protected_rows_held": 314, "full_inchikey_hits_in_final_bodies": "0 and 0 (main, patch)", "text13": "not run by the builder", "note": "T9-11 Answer; qm9 patch items (94,257) are flagged in patch/qm9_reference_candidates, hold/r | regenerated 11-12T07:52Z |
| 8 protein bridge v3 | PARTLY_QUOTED | hold rows recomputed: 0 {} | QUOTED: {"hold_items": null, "biolip3_protected_pdb_rows_held": 3521, "note": "T9-10 Answer", "label": "QUOTED: not re-run by T9-06"} | regenerated 11-12T07:54Z |
| 9 cell aggregates | PARTLY_QUOTED | hold rows recomputed: 0 {} | QUOTED: {"hold_items": null, "note": "T9-12 Answer: no protected record content in aggregate bodies is argued there; not re-screened by T9-06", "label": "QUOTED: not re-run by T9-06"} | regenerated 11-12T07:56Z |

## Secrets screen (counts only; the matching text is never read out or stored)
Patterns: private-key headers (`BEGIN ... PRIVATE KEY`), `password`/`passwd`/`secret`/`api_key`/`token` assignments, AKIA-style key ids, Bearer tokens, long base64 runs after such words. Applied to the rendered bodies of the replay samples (each body is re-rendered from L1, so this covers the rule-rendered facets and the A-text spans); ids only, no text. Triggered by the `.env` record in the L1 pubchemqc source (a security item queued to the user; not read, not copied, not touched here).

| line | bodies screened (n) | seed | hits by pattern | verdict | state |
|---|---:|---:|---|---|---|
| 1 A text | 12,000 | 908101 | {} | PASS | 11-12T07:54Z |
| 2 protein | 1,450 | 908202 | {} | PASS | 11-12T07:57Z |
| 3 compound | 1,848 | 908303 | {} | PASS | 11-12T07:58Z |
| 4 gene/RNA | - | - | not screened: the replay of this line is the builder's own script or quoted, T9-06 does not hold the rendered bodies | n/a | |
| 5 wwPDB | 2,011 | 908508 | {} | PASS | 11-12T07:45Z |
| 6a ZINC20 | - | - | not screened: the replay of this line is the builder's own script or quoted, T9-06 does not hold the rendered bodies | n/a | |
| 6b pmc-oa | 1,500 | 908155 | {} | PASS | 11-12T07:51Z |
| 7 small mol | - | - | not screened: the replay of this line is the builder's own script or quoted, T9-06 does not hold the rendered bodies | n/a | |
| 8 protein bridge v3 | - | - | not screened: the replay of this line is the builder's own script or quoted, T9-06 does not hold the rendered bodies | n/a | |
| 9 cell aggregates | - | - | not screened: the replay of this line is the builder's own script or quoted, T9-06 does not hold the rendered bodies | n/a | |

Gaps: no near-duplicate/homology screen; A molecule/nucleotide channels cover marker spans only; the ZINC20 molecule screen is a 0.086% sample; the T9-12 and T9-10 bodies were not re-screened by T9-06 (quoted).

## Licence classes (T9-13, user decision 2026-11-12: nothing is held for licence reasons)
Classes: CLEAN_ALLOW (permissive terms found) / INTERNAL_RESEARCH_USER_APPROVED (recorded NC/SA/ND, mixed per record, or no terms found = 'unverified'); licence use internal non-commercial research only; the retag tables are authoritative. Items recounted in this run from the retag tables (`licence-final.json`, regenerated 11-12T08:47Z) with the T9-13 Answer counts beside them:

| line | CLEAN_ALLOW (recounted) | INTERNAL_RESEARCH_USER_APPROVED (recounted) | basis | T9-13 Answer (QUOTED) |
|---|---:|---:|---|---|
| 1 A text | 587,587,054 | 85,957,547 | recomputed: tag_class counts over 230 by_item files plus the dataset-default rows of by_dataset for datasets without by_item rows (biorxiv-europe-pmc, | CLEAN 587,587,054 / RESEARCH 85,957,547 |
| 2 protein | 150,006,383 | 0 | no per-item table: pack-level class from pack_retag.json sources x item count recomputed in this run | CLEAN 150,006,383 / RESEARCH 0 |
| 3 compound | 0 | 124,664,203 | every item has the PubChem base tag (C01 INTERNAL_RESEARCH_USER_APPROVED): items = build3 items from counts.json; the retag table lists 840152 items w | CLEAN 0 / RESEARCH 124,664,203 |
| 4 gene/RNA | 46,900,290 | 0 | no per-item table: pack-level class from pack_retag.json sources x item count recomputed in this run | CLEAN 46,900,290 / RESEARCH 0 |
| 5 wwPDB | 257,681 | 0 | no per-item table: pack-level class from pack_retag.json sources x item count recomputed in this run | CLEAN 257,681 / RESEARCH 0 |
| 6a ZINC20 | 0 | 1,884,016,434 | no per-item table: pack-level class from pack_retag.json sources x item count recomputed in this run | CLEAN 0 / RESEARCH 1,884,016,434 |
| 6b pmc-oa | 114,576 | 44,619 | recomputed from the retag table rows | CLEAN 114,576 / RESEARCH 44,619 |
| 7 small mol | 0 | 398,296 | recomputed from the retag table rows | CLEAN 0 / RESEARCH 398,296 |
| 8 protein bridge v3 | 63,742,794 | 61,075,068 | research-tagged items counted from the retag tables b*.parquet (rows listing items with GOA/IntAct/BioLiP3 facets); CLEAN = v3 items (item tables, cou | CLEAN 63,742,794 / RESEARCH 61,075,068 |
| 9 cell aggregates | 71,468 | 506 | recomputed from the retag table rows | CLEAN 71,468 / RESEARCH 506 |

A text: two bases. The retag rows (673,544,601 items-table rows, 587,587,054 CLEAN / 85,957,547 RESEARCH, by dataset in `licence-final.json`) versus the r5 ledger's `item_count` sum (628,357,032: the ledger counts items of the records it references on its own run basis); they are not the same quantity and are not compared.
MegaScience (`source-ccf889fe6089`, 1,253,229 items): INTERNAL_RESEARCH_USER_APPROVED by the retag (cc-by-nc-sa-4.0 on the evidence of the dataset card of another copy); it is NOT held (ledger r5 restored the 3,584,175 records formerly `license_hold`).
Old rule in code: some builders still carry the old HOLD-on-NC rule (e.g. `licreg.py` in the compound and gene/RNA builders, the pmc-oa and A `license_hold` patch builders); the decision is applied through the retag tables and ledgers (A r5, gene/RNA r3), nothing was rebuilt. The superseded A patch `patch/license_hold` is not applied (directory `SUPERSEDED_NOT_APPLIED_coverage-final-r5-hold` and the `patch/license_hold` files remain on disk).
Open human decisions about licence classes: PubChem, ZINC, BindingDB, STITCH, BioLiP3 research-only items; MegaScience; the run-qc items; see `report.md`.
