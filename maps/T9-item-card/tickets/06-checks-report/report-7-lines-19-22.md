# Report 7 - final refresh, second part: T9-19, T9-20, T9-21 (exclusion), T9-22

Generated 2026-11-12T16:23:37Z by `code/make_report_new2.py` from `/nas/nas3/users/wzc/datasets/training-items-v1/t9-06-checks-20261111/refresh/l19,l20,l21,l22.json` (refresh/refresh_line.py, executor, explicit catalog on every reader process; the quiet-window rules were followed). Same method and caveats as report 5: counts, ledger states and tag classes are recounted from the pack tables and ledger parquet; 'Answer says' values are parsed from each ticket's Answer text; builder numbers come from the builders' result JSON. TYPED/QUOTED (not recomputed): the isolation checks of the builders (text13 and register screens, quoted from their `results/` files), token counts (builders' estimates), the L1 stored bytes (this ticket's `l1bytes.json`). **What the replays prove:** the builders' own replay scripts were run unchanged on the DRAFT catalog (set explicitly); they show that the read path and the renderer reproduce the stored bytes and that a same-seed rebuild equals the build (read path + same-code determinism). They do not show that a recipe is right; `c2_replay` and `replay20` share rendering code with the build, `replay22` is a second implementation of the page rules.

**Catalog used per line (T9-19..T9-22).** Builder replays run on the DRAFT catalog set explicitly (`_catalog-v3-draft`): `c2_replay` (T9-19) and `replay20` (T9-20) go through the reader (the four T9-19 groups and lbdd/SPICE are not in it, so the reader falls back to the v2 files; pcqm4mv2 is a v3 unit in it); `replay22` (T9-22) reads the raw L1 records directly, `check` scripts and all recounts read pack tables only; T9-21 reads no catalog. The builds read the v2 catalog files `_catalog/l1-20261101` directly (T9-19, T9-22) or the draft units plus v2 (T9-20). No default-link read.

## 1. T9-19 relation and measurement facets (pack `t9-19-relmeas-20261112`: sections `ligand_affinity`, `bdb_measure` on compound items; own entries `rel-pack` v1 `aseq`, `stab`)

**Cited vs represented.** Ledger (builder JSON `ledger/ledger.json`, difference 0 per group and in total): 14,293,413 L1 records in jglaser, open-alphaseq, protein-epistasis and BindingDB. Rendered into a section line or page line (item-referenced): **6,613,310 = 46.2682%**; second copies whose every row equals the first copy (`alias_of_canonical`, represented only through the first copy): 3,542,637 (24.7851%); the rest are excluded with a reason, nothing is cited without being rendered. The parquet ledger `ledger/final` has 14,293,400 rows: the 13 records of unreadable units of protein-epistasis (`source_unreadable_unit`) are in the builder JSON but have no row in the parquet.

| group | catalog records | ledger records | difference | rendered |
|---|---|---|---|---|
| jglaser-binding-affinity | 3,673,458 | 3,673,458 | 0 | 1,265,484 |
| open-alphaseq | 3,411,816 | 3,411,816 | 0 | 1,705,870 |
| protein-epistasis | 3,971,087 | 3,971,087 | 0 | 3,497,627 |
| bindingdb | 3,237,052 | 3,237,052 | 0 | 144,329 |

Ledger states recounted from `ledger/final` vs the builder JSON summed over the four groups: rendered 6,613,310; alias_of_canonical 3,542,637; already_in_t9_05_activity 1,553,846; stereo_layer_held 1,063,289; protected_sequence 918,481; duplicate_of_t9_05_facet 159,934; cid_key_conflict 132,831; protected_molecule 71,480 ...

**Counts (recounted).** Sections: ligand_affinity 738,348 rows, 937,191,964 bytes; bdb_measure 88,820 rows, 27,623,998 bytes. Own entries (`items/B/rel-pack-v1`): 498,764 items, 3,662,436,597 bytes, by template {'aseq': ['255,426', '598,454,105'], 'stab': ['243,338', '3,063,982,492']}. Facet rows (`facets/*`): {'aseq': 1705870, 'stab': 3497627, 'ligand_affinity': 1265484, 'bdb_measure': 144329}. License verdict of the entries: {'CLEAN_ALLOW': 243338, 'INTERNAL_RESEARCH_USER_APPROVED': 255426}. Same-seed rebuild (`t9-19-relmeas-20261112-rebuild`, join on item_id): items 498,764 joined / 0 differing; sections {'ligand_affinity': ('738,348', 0), 'bdb_measure': ('88,820', 0)}.

**Licence.** Retag by kind (`licence-retag.t919.json`): ligand_affinity (M03): 738,348 rows {'INTERNAL_RESEARCH_USER_APPROVED': 738348}; bdb_measure (C02): 88,820 rows {'INTERNAL_RESEARCH_USER_APPROVED': 88820}; aseq (M04): 255,426 rows {'INTERNAL_RESEARCH_USER_APPROVED': 255426}; stab (M05): 243,338 rows {'CLEAN_ALLOW': 243338}; manifest `licence_use` = "internal non-commercial research only".

**Isolation.** Ledger states recounted: {'isolation_hold_item': 11409, 'protected_molecule': 71480, 'protected_sequence': 918481, 'stereo_layer_held': 1063289}; `withheld_protected` sum on the entries: 0. builder isolation checks (text13, protected-sequence register, held CIDs) are QUOTED from results/checks_main_*.json, not re-run here; the ledger states above are recounted

**Replay / determinism (builder script, unchanged).**
| script | what it really read | rc | s | cores | result |
|---|---|---|---|---|---|
| c2_replay (n=400) | reader.read_record / reader.payload of the L1 record ids named in facets/ (draft catalog set; the four groups are served by the v2 fallback) | 0 | 656.8 | 1 | ligand_affinity n=400 mismatches=0; bdb_measure n=400 mismatches=0; aseq n=400 mismatches=0; stab n=400 mismatches=0 |

Rerun vs stored `results/replay_main_n400.json`: equal (n and mismatches per kind)

**Compression / expansion as the ticket Answer gives it.** Expansion, not compression: 4,627,252,559 bytes of new text against 2,876,072,043 stored (compressed parquet) L1 bytes = 1.61x (the Answer says 1.61x, not like for like); tokens (ESTIMATE of the builder, samples of n=300 per kind, `results/tokens_main_n300.json`) about 2.97 B, quoted.

| what | Answer says | JSON / recount | source | verdict |
|---|---|---|---|---|
| L1 records of the four groups | 14293413 | 14293413 | ledger/ledger.json total | same |
| records rendered | 6613310 | 6613310 | recount ledger/final state rendered | same |
| second copies (alias_of_canonical) | 3542637 | 3542637 | recount ledger/final | same |
| section bytes | 964815962 | 964815962 | recount seg n_bytes | same |
| AlphaSeq page bytes | 598454105 | 598454105 | recount items template aseq | same |
| AlphaSeq pages | 255426 | 255426 | recount items template aseq | same |
| stability page bytes | 3063982492 | 3063982492 | recount items template stab | same |
| stability pages | 243338 | 243338 | recount items template stab | same |
| total new text bytes | 4627252559 | 4627252559 | recount | same |
| L1 stored bytes of the four groups | 2876072043 | 2876072043 | l1bytes.json by_group (sum of 4) | same |
| ligand_affinity sections | 738348 | 738348 | recount seg rows | same |

## 2. T9-20 QM conformer facets (pack `t9-20-qm-facets-20261112`: sections `conformer3d-pcqm4mv2`, `-lbdd`, `-spice`)

**Cited vs represented.** 5,078,343 L1 records in three groups, one ledger state each (difference 0 against the builder file). Represented as one conformer section on an item that had no conformer or QC geometry before (state 1): **1,211,861 = 23.8633%** (pcqm4mv2 797,260 of 3,378,606; lbdd 412,789 of 1,585,751; spice 1,812 of 113,986). The rest is cited by the ledger with a reason only (has_geometry, conn_only, no_item_full_key, duplicate_anchor, protected_key, bad/multi_component). Band bodies and these sections are generated 3D coordinate text (heavy-atom lines only), not source text.

| source | ledger records | states (raw; 1 = rendered) |
|---|---|---|
| pcqm4mv2 | 3,378,606 | 1: 797,260; 11: 33; 2: 209,517; 3: 471,878; 5: 1,886,663; 6: 8,453; 9: 4,802 |
| lbdd | 1,585,751 | 1: 412,789; 2: 90,388; 3: 42,448; 5: 1,039,585; 6: 276; 9: 265 |
| spice | 113,986 | 1: 1,812; 11: 2; 12: 84,908; 2: 837; 3: 508; 5: 25,574; 6: 48; 9: 297 |

**Counts (recounted).** Segment rows / bytes / lines kept: conformer3d-pcqm4mv2: 797,260 rows, 367,697,405 bytes, 11,751,847 lines, truncated rows 0; conformer3d-lbdd: 412,789 rows, 250,974,113 bytes, 8,865,063 lines, truncated rows 0; conformer3d-spice: 1,812 rows, 1,202,744 bytes, 38,898 lines, truncated rows 0. Same-seed rebuild (join on item_id, `append_sha256`): conformer3d-pcqm4mv2 797,260 joined / 0 differing; conformer3d-lbdd 412,789 joined / 0 differing; conformer3d-spice 1,812 joined / 0 differing.

**Licence.** Retag rows (kind, license id, tag, rows): [['conformer3d-pcqm4mv2', 'pcqm4mv2', 'CLEAN_ALLOW', 797260], ['conformer3d-lbdd', 'lbdd', 'INTERNAL_RESEARCH_USER_APPROVED', 412789], ['conformer3d-spice', 'spice', 'CLEAN_ALLOW', 1812]]; manifest `licence_use` = "internal non-commercial research only".

**Isolation.** QUOTED from results/checks20.json; the ledger states (4 held-item, 9 protected_key) are recounted above. Recounted: ledger states 9 (protected_key) = 5,364 and 4 (held item) = 0.

**Replay / determinism (builder script, unchanged).**
| script | what it really read | rc | s | cores | result |
|---|---|---|---|---|---|
| replay20 pcqm4mv2 | pcqm4mv2: v3 child tables + reader.raw; lbdd: payload atoms; spice: the original hdf5 (h5py); L1_V3_CATALOG set, partly used | 0 | 17.9 | 1 | sampled 500, text equal 500, mismatch 0, item_key_mismatch 0 |
| replay20 lbdd | pcqm4mv2: v3 child tables + reader.raw; lbdd: payload atoms; spice: the original hdf5 (h5py); L1_V3_CATALOG set, partly used | 0 | 45.7 | 1 | sampled 500, text equal 500, mismatch 0, item_key_mismatch 0 |
| replay20 spice | pcqm4mv2: v3 child tables + reader.raw; lbdd: payload atoms; spice: the original hdf5 (h5py); L1_V3_CATALOG set, partly used | 0 | 168.6 | 1 | sampled 1,812, text equal 1,812, mismatch 0, item_key_mismatch 0 |

**Compression / expansion as the ticket Answer gives it.** Expansion: 619,874,262 bytes of new text; tokens about 474.7 M (builder ESTIMATE, quoted).

| what | Answer says | JSON / recount | source | verdict |
|---|---|---|---|---|
| L1 records of the three groups | 5078343 | 5078343 | recount ledger | same |
| records represented | 1211861 | 1211861 | recount ledger state 1 | same |
| pcqm4mv2 rendered | 797260 | 797260 | recount | same |
| lbdd rendered | 412789 | 412789 | recount | same |
| SPICE rendered | 1812 | 1812 | recount | same |
| coordinate lines | 20655808 | 20655808 | recount seg n_kept | same |
| appended bytes | 619874262 | 619874262 | recount seg n_bytes | same |
| pcqm4mv2 L1 stored bytes | 1033774001 | 1033774001 | l1bytes.json by_group | same |

## 3. T9-21 Reactome BioPAX complex facets - EXCLUSION line (nothing built)

Decision (ticket Answer): excluded, not built; records cited 0 of 18,245,419, represented 0; no facet, no output directory, no body changed. Evidence file `results/ledger_units.csv` (66 lines, 52 distinct; 18,248,370 records over the distinct lines, 18,269,023 over all lines): E1_excluded_low_yield_biopax_traversal_tested: 3,751,401; E2_excluded_low_yield_graphdb_same_content_sampled: 14,494,018; T9-10_scope_sbml(23323_cited_281_ledger_reason_per_T9-18;_sp: 2,951. Cited vs represented: 0 / 0 for this line; no replay, no isolation screen, no licence tag (no items). Catalog: none (no reader process).

| what | Answer says | JSON / recount | source | verdict |
|---|---|---|---|---|
| records of the group (Answer: 18,245,419) | 18245419 | 18245419 | ledger_units.csv: E1 + E2 states (the 2,951 records of the T9-10-scope sbml line are left out) | same |

## 4. T9-22 definition and annotation text (pack `t9-22-defn-text-20261112`: `main` = defn-pack v1 items for InterPro, Pfam, GO + source notes; `pc` = PubChem annotation sections on compound items)

**Cited vs represented.** 867,991 L1 records of the four groups (ledger difference 0 against the catalog and the L1 parquet rows). Item-referenced (state `referenced`): **588,490 = 67.7991%**. `alias_of_canonical` (go.owl and Pfam clan rows that agree on the compared fields with content already represented, not rendered again): 199,896. Held by the protected-record screens: 9,988; out of recipe: 30,283; `no_anchor` + ambiguous accession candidates + `facet_truncated` + `empty_text`: 39,334. Cited is not represented at character level: the natural-language fields of the cited records hold 192.0 M chars, 149.2 M reach a body (builder numbers, quoted).

| source | ledger states (recounted) |
|---|---|
| interpro | referenced: 54,540; isolation_hold: 382; out_of_recipe: 2 |
| pfam | referenced: 104,216; out_of_recipe: 30,138; alias_of_canonical: 16,187; isolation_hold: 132 |
| go | alias_of_canonical: 183,709; referenced: 48,281; out_of_recipe: 143; isolation_hold: 59 |
| pcdesc | referenced: 381,453; no_anchor: 33,173; isolation_hold: 9,415; ambiguous_secondary_accession_candidate: 6,068; facet_truncated: 91; empty_text: 2 |

**Counts (recounted).** main items: 132,942 (104,200,442 bytes, 30,379,551 tokens by `n_tokens_text`), `withheld_protected` sum 0, `withheld_license` sum 0; pc annotation sections: 322,308 rows, 123,784,543 bytes, lines kept 0. Same-seed rebuild (join on item_id; section `append_sha256`): items 132,942 joined / 0 differing; pc segment 322,308 joined / 0 differing.

**Licence.** Sources -> tag class (`main/licence-sources.json`): {'go': 'CLEAN_ALLOW', 'interpro': 'CLEAN_ALLOW', 'pfam': 'CLEAN_ALLOW', 'pubchem': 'INTERNAL_RESEARCH_USER_APPROVED', 'chebi': 'CLEAN_ALLOW'}; items by license_id: {'INTERNAL_RESEARCH_USER_APPROVED': 20, 'CLEAN_ALLOW': 132922}; manifest `licence_use` = "internal non-commercial research only".

**Isolation.** `withheld_protected` sum on items 0; ledger `isolation_hold` per source {'interpro': 382, 'pfam': 132, 'go': 59, 'pcdesc': 9415}; results/screens_check.json (text13 over all splits, 455,250 texts); QUOTED, not re-run.

**Replay / determinism (builder script, unchanged).**
| script | what it really read | rc | s | cores | result |
|---|---|---|---|---|---|
| replay22 (n=400/source, seed 20261112) | raw L1 records read directly (obo, XML, Stockholm, hmm.dat, PubChem JSON); env set, not used | 0 | 39.5 | 1 | go 400/400; interpro 400/400; interpro_all_abstracts 54540/54540; pfam 400/400; pc_annotation 400/400 |

**Compression / expansion as the ticket Answer gives it.** Slight expansion in characters (228.0 M body chars over 192.0 M cited chars, 1.19x) and 71.4 M tokens (exact per-body counts by the builder, quoted); the compression is only against the bulky source files. Answer vs recount:

| what | Answer says | JSON / recount | source | verdict |
|---|---|---|---|---|
| L1 records of the four groups | 867991 | 867991 | recount ledger main + pc | same |
| cited by an item or section (referenced) | 588490 | 588490 | recount ledger state referenced | same |
| agree with content already represented (alias_of_canonical) | 199896 | 199896 | recount | same |
| held by the protected-record screens | 9988 | 9988 | recount | same |
| out of recipe | 30283 | 30283 | recount | same |
| PubChem records without CID | 33173 | 33173 | recount | same |
| standalone items | 132942 | 132942 | recount main items | same |
| PubChem sections | 322308 | 322308 | recount pc seg rows (number parsed from the Answer text '322,308 sections') | same |
| item body bytes (104.2 MB) | 104200000 | 104200442 | recount main items n_bytes (MB rounded to 0.1) | same |

## 5. Builder result files vs this script's recount

| line | what | recount | builder file | source | verdict |
|---|---|---|---|---|---|
| l19 | ledger state alias_of_canonical | 3,542,637 | 3,542,637 | ledger/ledger.json states summed over the 4 groups | equal |
| l19 | ledger state already_in_t9_05_activity | 1,553,846 | 1,553,846 | ledger/ledger.json states summed over the 4 groups | equal |
| l19 | ledger state cid_absent_in_pack | 54,613 | 54,613 | ledger/ledger.json states summed over the 4 groups | equal |
| l19 | ledger state cid_key_conflict | 132,831 | 132,831 | ledger/ledger.json states summed over the 4 groups | equal |
| l19 | ledger state duplicate_of_t9_05_facet | 159,934 | 159,934 | ledger/ledger.json states summed over the 4 groups | equal |
| l19 | ledger state duplicate_row | 10,232 | 10,232 | ledger/ledger.json states summed over the 4 groups | equal |
| l19 | ledger state inchikey_absent_in_pack | 16,258 | 16,258 | ledger/ledger.json states summed over the 4 groups | equal |
| l19 | ledger state inchikey_multi_cid | 13,143 | 13,143 | ledger/ledger.json states summed over the 4 groups | equal |
| l19 | ledger state isolation_hold_item | 11,409 | 11,409 | ledger/ledger.json states summed over the 4 groups | equal |
| l19 | ledger state no_domain_key | 6,111 | 6,111 | ledger/ledger.json states summed over the 4 groups | equal |
| l19 | ledger state no_id | 3 | 3 | ledger/ledger.json states summed over the 4 groups | equal |
| l19 | ledger state no_ligand_key | 13 | 13 | ledger/ledger.json states summed over the 4 groups | equal |
| l19 | ledger state no_measurement | 1,510 | 1,510 | ledger/ledger.json states summed over the 4 groups | equal |
| l19 | ledger state no_pack_item | 35,702 | 35,702 | ledger/ledger.json states summed over the 4 groups | equal |
| l19 | ledger state not_a_table_row | 4 | 4 | ledger/ledger.json states summed over the 4 groups | equal |
| l19 | ledger state protected_molecule | 71,480 | 71,480 | ledger/ledger.json states summed over the 4 groups | equal |
| l19 | ledger state protected_sequence | 918,481 | 918,481 | ledger/ledger.json states summed over the 4 groups | equal |
| l19 | ledger state rendered | 6,613,310 | 6,613,310 | ledger/ledger.json states summed over the 4 groups | equal |
| l19 | ledger state source_unreadable_unit | 0 | 13 | ledger/ledger.json states summed over the 4 groups | DIFFERENT - source_unreadable_unit (13) is only in the builder JSON (records of unreadable units have no row in ledger/final) |
| l19 | ledger state stereo_layer_held | 1,063,289 | 1,063,289 | ledger/ledger.json states summed over the 4 groups | equal |
| l19 | ledger state truncated_budget | 13,054 | 13,054 | ledger/ledger.json states summed over the 4 groups | equal |
| l19 | ledger state truncated_cap | 46,866 | 46,866 | ledger/ledger.json states summed over the 4 groups | equal |
| l19 | ledger state zinc_only_no_section | 28,674 | 28,674 | ledger/ledger.json states summed over the 4 groups | equal |
| l19 | ledger rows (parquet vs builder JSON total) | 14,293,400 | 14,293,413 | ledger/ledger.json total | DIFFERENT - difference 13 = source_unreadable_unit records |
| l20 | ledger rows pcqm4mv2 | 3,378,606 | 3,378,606 | manifest.json ledgers | equal |
| l20 | ledger pcqm4mv2 state 1 | 797,260 | 797,260 | results/checks20.json A_ledger_states | equal |
| l20 | ledger pcqm4mv2 state 2 | 209,517 | 209,517 | results/checks20.json A_ledger_states | equal |
| l20 | ledger pcqm4mv2 state 3 | 471,878 | 471,878 | results/checks20.json A_ledger_states | equal |
| l20 | ledger pcqm4mv2 state 5 | 1,886,663 | 1,886,663 | results/checks20.json A_ledger_states | equal |
| l20 | ledger pcqm4mv2 state 6 | 8,453 | 8,453 | results/checks20.json A_ledger_states | equal |
| l20 | ledger pcqm4mv2 state 9 | 4,802 | 4,802 | results/checks20.json A_ledger_states | equal |
| l20 | ledger pcqm4mv2 state 11 | 33 | 33 | results/checks20.json A_ledger_states | equal |
| l20 | ledger rows lbdd | 1,585,751 | 1,585,751 | manifest.json ledgers | equal |
| l20 | ledger lbdd state 1 | 412,789 | 412,789 | results/checks20.json A_ledger_states | equal |
| l20 | ledger lbdd state 2 | 90,388 | 90,388 | results/checks20.json A_ledger_states | equal |
| l20 | ledger lbdd state 3 | 42,448 | 42,448 | results/checks20.json A_ledger_states | equal |
| l20 | ledger lbdd state 5 | 1,039,585 | 1,039,585 | results/checks20.json A_ledger_states | equal |
| l20 | ledger lbdd state 6 | 276 | 276 | results/checks20.json A_ledger_states | equal |
| l20 | ledger lbdd state 9 | 265 | 265 | results/checks20.json A_ledger_states | equal |
| l20 | ledger rows spice | 113,986 | 113,986 | manifest.json ledgers | equal |
| l20 | ledger spice state 1 | 1,812 | 1,812 | results/checks20.json A_ledger_states | equal |
| l20 | ledger spice state 2 | 837 | 837 | results/checks20.json A_ledger_states | equal |
| l20 | ledger spice state 3 | 508 | 508 | results/checks20.json A_ledger_states | equal |
| l20 | ledger spice state 5 | 25,574 | 25,574 | results/checks20.json A_ledger_states | equal |
| l20 | ledger spice state 6 | 48 | 48 | results/checks20.json A_ledger_states | equal |
| l20 | ledger spice state 9 | 297 | 297 | results/checks20.json A_ledger_states | equal |
| l20 | ledger spice state 11 | 2 | 2 | results/checks20.json A_ledger_states | equal |
| l20 | ledger spice state 12 | 84,908 | 84,908 | results/checks20.json A_ledger_states | equal |
| l20 | segment rows conformer3d-pcqm4mv2 | 797,260 | 797,260 | manifest.json segments | equal |
| l20 | segment bytes conformer3d-pcqm4mv2 | 367,697,405 | 367,697,405 | manifest.json segments | equal |
| l20 | segment rows == ledger state 1 pcqm4mv2 | 797,260 | 797,260 | ledger recount | equal |
| l20 | segment rows conformer3d-lbdd | 412,789 | 412,789 | manifest.json segments | equal |
| l20 | segment bytes conformer3d-lbdd | 250,974,113 | 250,974,113 | manifest.json segments | equal |
| l20 | segment rows == ledger state 1 lbdd | 412,789 | 412,789 | ledger recount | equal |
| l20 | segment rows conformer3d-spice | 1,812 | 1,812 | manifest.json segments | equal |
| l20 | segment bytes conformer3d-spice | 1,202,744 | 1,202,744 | manifest.json segments | equal |
| l20 | segment rows == ledger state 1 spice | 1,812 | 1,812 | ledger recount | equal |
| l22 | ledger state alias_of_canonical | 199,896 | 199,896 | results/ledger_check.json by_unit states summed | equal |
| l22 | ledger state ambiguous_secondary_accession_candidate | 6,068 | 6,068 | results/ledger_check.json by_unit states summed | equal |
| l22 | ledger state empty_text | 2 | 2 | results/ledger_check.json by_unit states summed | equal |
| l22 | ledger state facet_truncated | 91 | 91 | results/ledger_check.json by_unit states summed | equal |
| l22 | ledger state isolation_hold | 9,988 | 9,988 | results/ledger_check.json by_unit states summed | equal |
| l22 | ledger state no_anchor | 33,173 | 33,173 | results/ledger_check.json by_unit states summed | equal |
| l22 | ledger state out_of_recipe | 30,283 | 30,283 | results/ledger_check.json by_unit states summed | equal |
| l22 | ledger state referenced | 588,490 | 588,490 | results/ledger_check.json by_unit states summed | equal |
| l22 | ledger rows | 867,991 | 867,991 | results/ledger_check.json by_unit | equal |

## 6. Coverage headline in both definitions (T9-14..T9-22 included)

Denominator 75,613,866,371 records (`coverage.json`). **Item-referenced (T9-06 definition)** = a record named by a rendered line of an item body (merged members and lookups not counted, BioAssay per-CID count rows counted as in report 5). **Represented (T9-18 definition)** = read from `tickets/18-post-line-coverage/results/summary.json` and `reconcile_t906.csv` as they are NOW (generated 2026-11-12T15:40:58Z UTC); that table CONTAINS the T9-19..22 additions (column `added_by_T9_19_to_22` sums to 8,371,002).

| component | records | share of total | note |
|---|---|---|---|
| Earlier ten lines (coverage.json) | 3,969,877,810 | 5.2502% |  |
| T9-17 replaces T9-07 on scope S | -8,054,597 | -0.0107% | item records only |
| T9-14 stitch pair rows | 2,233,935 | 0.0030% |  |
| T9-15 pubchem-cid rendered rows | 358,517,102 | 0.4741% |  |
| T9-15 w1-nonprotein rendered or counted rows | 276,644,843 | 0.3659% | includes 269,391,438 per-CID BioAssay count rows |
| T9-16 qc_b3lyp (state 1) | 3,507,725 | 0.0046% |  |
| T9-16 ppi_interface (state 1) | 1,820,637 | 0.0024% |  |
| T9-16 plinder_system (state 1) | 1,125,734 | 0.0015% |  |
| T9-16 afdb_train (state 1) | 11,262,673 | 0.0149% |  |
| T9-16 conformer3d-pubchem-3d (state 1) | 25,456,217 | 0.0337% |  |
| T9-16 conformer3d-zinc20-3d (state 1) | 27,565,223 | 0.0365% |  |
| T9-19, T9-20, T9-22 (per group, overlap-corrected, table below) | 8,371,002 | 0.0111% | T9-21: 0; T9-19 alias_of_canonical copies and T9-22 alias_of_canonical not counted |
| **Item-referenced without bands** | 4,678,328,304 | 6.1871% | sum |
| T9-16 bands (attached): rev2 state 1 minus main | 103,939,389 | 0.1375% | generated 3D coordinates |
| **Item-referenced including bands** | 4,782,267,693 | 6.3246% |  |
| **Represented (T9-18) now, from summary.json** | 4,453,021,203 | 5.8892% | status_records.built, generated 2026-11-12T15:40:58Z |
| represented (T9-18) including its 'built_not_attached' bands | 4,556,960,592 | 6.0266% |  |

**New lines per group: this report vs T9-18's `added_by_T9_19_to_22`.**

| group | this report (ledger recount) | T9-18 added | used in the headline | verdict |
|---|---|---|---|---|
| bindingdb | 144,329 | 144,329 | 144,329 | same |
| jglaser-binding-affinity | 1,265,484 | 1,265,484 | 1,265,484 | same |
| lbdd | 412,789 | 412,789 | 412,789 | same |
| open-alphaseq | 1,705,870 | 1,705,870 | 1,705,870 | same |
| pcqm4mv2 | 797,260 | 797,260 | 797,260 | same |
| protein-epistasis | 3,497,627 | 3,497,627 | 3,497,627 | same |
| pubchem-description-text | 381,453 | 381,453 | 381,453 | same |
| source-0975d15c28a0 | 90,303 | 90,303 | 90,303 | same |
| source-1b5a15586ce7 | 54,540 | 54,540 | 54,540 | same |
| source-545bc49813eb | 48,281 | 19,535 | 19,535 | T9-18 counts 28,746 fewer (a COUNT-level overlap with T9-10: T9-10's ledger has no per-record lookup_referenced, T9-18 calls it one assumption; T9-18's figure taken over here, not verified) |
| source-995e05b92c35 | 1,812 | 1,812 | 1,812 | same |

**Reconciliation to T9-18's definition (read now).** The gap between the two definitions on the T9-06 scope is -225,307,101 records, explained by 5 groups (T9-18 `reconcile_t906.csv`):

| group | represented (T9-18) | item-referenced (T9-06) | difference | cause |
|---|---|---|---|---|
| bindingdb | 1,553,846 | 0 | +1553846 | I count the 1,553,846 distinct BindingDB records behind the activity facets (T9-05); T9-06 lists them as an external facet source outside it |
| nas4-supplemental | 57,075,583 | 49,016,759 | +8058824 | I count 8,058,824 merged-into-other-row / lookup / merged-member records as represented (content reconstructible from a rendered row); T9-06 |
| source-0975d15c28a0 | 109,469,219 | 109,437,805 | +31414 | I count 31,414 merged-into-other-row / lookup / merged-member records as represented (content reconstructible from a rendered row); T9-06 do |
| source-545bc49813eb | 183,519,640 | 149,079,387 | +34440253 | I count 34,440,253 merged-into-other-row / lookup / merged-member records as represented (content reconstructible from a rendered row); T9-0 |
| w1-nonprotein | 7,253,405 | 276,644,843 | -269391438 | T9-06 counts 269,391,438 BioAssay result rows that appear only as per-CID counts; I file them as cited-only |

**Note on the closure.** The item-referenced row subtracts 42,659 lookup records (Pfam-A.clans 13,913 + GO 28,746) that its own definition would not subtract (0.00006% of the total): both are count-level overlap corrections taken from the T9-10 / T9-18 counts, not per-record facts. The closure to the represented figure below therefore holds by construction, and the five-group gap is the only independent part.

Check: item-referenced 4,678,328,304 -225307101 (five groups of the T9-06 scope) = 4,453,021,203; T9-18 represented now = 4,453,021,203: equal. Also: the T9-18 table's own T9-06 column plus its added column = 4,678,328,304.

## 7. Differences between ticket Answers and the regenerated numbers (T9-19..T9-22)

41 Answer-text comparisons, 1 not the same. Full list: `refresh/answer_vs_json_t19-22.csv`.

| line | what | Answer says | JSON / recount | source | verdict |
|---|---|---|---|---|---|
| T9-18 | added by the new lines, group source-545bc49813eb | 19535 | 48281 | reconcile_t906.csv added_by_T9_19_to_22 vs ledger recount | DIFFERENT (overlap with an earlier line, see section 6) |

