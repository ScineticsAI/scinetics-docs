# T9-09 group list (before building)

Written 2026-11-11 before any build. Records = sum of `records` per group from [inventory.csv](../01-coverage-inventory/inventory.csv) (53 groups, total 75,613,866,371, same as T9-01). Bytes = stored L1 bytes: v3 catalog `bytes` where the group is converted to v3 (`_catalog-v3-draft/units.parquet`), else file sizes under the v2 output dirs that still exist (job `t909-bytes-0@node-16`, `t909-bytes-1@node-7`; counts of present/total dirs in the basis column; retired dirs are not counted, so those bytes are lower bounds). Uncovered = records of the group not referenced by any item built so far; for `fold_pending` it counts all the group's records although a few facets are realised (named in the reason). Machine-readable copy: [group-list.csv](group-list.csv).

Status: `built` = items exist (T9-03/04/05); `build` = this ticket builds it; `mixed` = split by part; `fold_pending` = destination is a facet of an existing pack but the facet is not rendered yet (no recipe line, no licence row or no bridge), so the records are not referenced; `excl` = excluded with the reason given.

## Order of work in this ticket

| # | group / part | records | stored bytes | type | anchor | bridge | decision |
|---|---|---:|---:|---|---|---|---|
| 1 | zinc20-2d | 3,860,620,052 (1,930,310,026 per copy: `.smi` and `.txt`) | 199.42 GB (both copies) | B-cpd | InChIKey (full) from the `.txt` copy; ZINC id kept | none (无; by file name); overlap with PubChem measured by full InChIKey | **build** (batches by tranche; timed sample first). Items only for InChIKeys not in the PubChem pack; others recorded as alias of the PubChem item |
| 2 | pmc-oa-xml-txt-partial (txt articles part) | 318,669 (about 51,800 whole-article txt records) | 2.96 GB | A | PMCID | incomplete | **decide after a measured pass**: build the txt records that are one whole article per record by the A-doc recipe; xml/json fragments stay `out_of_recipe` with reason |
| 3 | nas4-supplemental: UTR MPRA tables (3 csv.gz) | 532,581 | small | C | sequence id | none | **exclude**: UTR library measurement csv files (file names egfp_unmod / varying_length / designed_library; contents not read), no entity anchor, no bridge; reason written, not rendered |
| 4 | nas4-supplemental: frozen small-file batch | 637,187 (95 members) | small | X | - | - | **exclude per member group**: JASPAR2026 SQL dump 389,418 (TF motif DB, candidate gene-pack facet, not an item), DeepSTARR zenodo 9 members 163,748 (member names show Val and Test fasta/activity: protected eval data; other members not opened), azimuth repo and model pickles 78,636 (code/models), small Rfam/SILVA/RNAcentral files 5,352 (not opened), README 33 (documentation) |
| 5 | nas4-supplemental: 2 version/readme files | 2 | tiny | X | - | - | **exclude**: ENSEMBL_VERSION / README text |
| 6 | zinc20-3d | 1,108,458,842 (v3 catalog: 810,395,542 in 7,270 units, 298,063,298 flagged alias) | 370.4 GB (v3) | C | ZINC id | none | **exclude for tonight, reason `out_of_recipe`**: facet of zinc items, but no 3D line format exists and conformer SDF bodies would be about the size of the source; revisit with a 3D facet recipe |
| 7 | other fold_pending groups with no bridge (lbdd, jglaser, open-alphaseq, protein-epistasis, pcqm4mv2, MoleculeNet) | see table | see table | C | see table | none/hold | **not built here**: they are facets of packs that are built; a facet patch needs a line format and licence rows per source; reasons in the table. lbdd is the one worth a key overlap check after ZINC (InChIKey) |

Not mine (parallel tickets, listed so the 53-group list is complete): nas4 rnacentral/silva/ensembl/rfam/encode (T9-07 gene pack), wwpdb-mmcif and structure folds (T9-08).

## All 53 groups, ordered by uncovered records then bytes

| group | type | anchor | L1 records | stored bytes (GB) | basis | status | built by | uncovered records | decision | reason / note |
|---|---|---|---:|---:|---|---|---|---:|---|---|
| nas4-supplemental | B-gene/C/X | Ensembl gene id | 54,719,050,045 | 2,267.87 | v2 dirs present 16759/19413 | mixed | T9-07 (parallel) for rnacentral/silva/gtf/fasta/rfam/encode; T9-09 for the rest | 54,719,050,045 | split | see part rows below |
| stitch | C | STITCH CID + STRING protein | 7,737,384,724 | 93.23 | v2 dirs present 126/129 | fold_pending | - | 7,737,384,724 | excl-or-later | protein_link facets realised in T9-05 (892,266 of 5,612,460 candidates); the 7.02B link rows have no both-end bridge except the direct unique-endpoint paths |
| zinc20-2d | B-cpd | - | 3,860,620,052 | 199.42 | v2 dirs present 8550/8550 | build | T9-09 (this ticket) | 3,860,620,052 | build | own items; .txt copy carries InChIKey/MW/logP so it is the canonical copy; .smi is the subset copy (pair check to be measured) |
| pubchem-cid | C | - | 1,335,098,764 | 13.77 | v2 dirs present 6/12 | fold_pending | - | 1,335,098,764 | excl-or-later | fold into cpd-pack: CID literature realised in T9-05 (6,095,357 PMID facets); the other CID tables (Date/Title/…) duplicate 2D SDF fields or have no recipe line |
| source-545bc49813eb | C | GO id | 1,259,666,838 | 44.74 | v2 dirs present 402/402 | fold_pending | - | 1,259,666,838 | excl-or-later | GO/GOA: same; GPA copy (560,383,847) excluded to avoid double rendering, not byte-checked |
| source-3361f6950cf1 | C/X | PDB entry / system id | 1,238,576,187 | 24.76 | v2 dirs present 2891/2891 | fold_pending | - | 1,238,576,187 | excl-or-later | PLINDER: annotation indices fold into structure/protein/compound packs, not rendered; 1.2B rows of sampling splits/similarity graphs are evaluation machinery |
| zinc20-3d | C | ZINC id | 1,108,458,842 | 370.44 | v3 catalog bytes | fold_pending | - | 1,108,458,842 | excl-or-later | 3D facet of zinc items: no 3D line format; see decision below |
| source-1b5a15586ce7 | C | InterPro id | 904,963,773 | 20.80 | v2 dirs present 244/244 | fold_pending | - | 904,963,773 | excl-or-later | InterPro: same as Pfam |
| bern2 | X | - | 713,324,085 | 41.36 | v2 dirs present 680/905 | excl | - | 713,324,085 | excl | BERN2 normalisation dictionaries (SQLite, scoring text): bridge resources, not training text |
| crossdocked2020-v1-3 | C/X | receptor PDB + ligand | 426,049,339 | 31.43 | v3 catalog bytes | excl | - | 426,049,339 | excl | docking-pose files and gnina lines are generated geometry; ligand SDF rows (48.8M) fold into the compound pack by InChIKey in principle, not built |
| w1-nonprotein | B-cpd/C | ChEMBL id / InChIKey | 391,908,169 | 78.35 | v2 dirs present 7378/7379 | fold_pending | - | 391,908,169 | excl-or-later | ChEMBL/ChEBI/COCONUT/Rhea/BioAssay rows: only Rhea reaction (73,890 facets) and the ChEBI→CID bridge used in T9-05; the rest has no cpd-pack recipe line |
| pubchem-3d | C | - | 213,925,294 | 171.95 | v3 catalog bytes | fold_pending | - | 213,925,294 | excl-or-later | 3D facet: no 3D line format in cpd-pack; conformer coordinates are bulky; .gz and plain files do not pair (counts differ by 1,740,088) |
| source-0975d15c28a0 | C | UniProt accession + Pfam id | 129,443,437 | 7.53 | v2 dirs present 7/7 | fold_pending | - | 129,443,437 | excl-or-later | Pfam: domain facets not rendered in T9-04 (bridge-sourced facets had no licence row and no line format) |
| uniref50 | B-prot | - | 77,680,054 | 8.59 | v3 catalog bytes | excl | T9-04 (representative flag) | 77,680,054 | excl | no own items: UniRef50 representatives are a compression flag on prot-pack items (34,327,824 measured); no member list exists, so cluster items cannot be built |
| source-541cbb704438 | C | UniProt id | 76,409,032 | 17.83 | v2 dirs present 4470/4485 | excl | - | 76,409,032 | excl | ProteinGym: protected evaluation data, never rendered (Contract) |
| proteina-training-index | C | UniProt accession (AFDB) | 67,401,532 | 3.96 | v2 dirs present 5/5 | fold_pending | - | 67,401,532 | excl-or-later | AFDB cluster-rep sequences / membership tables: structure-source facet, not rendered |
| rna-ensembles | C | RNA name / GEO id | 37,888,389 | 1.01 | v2 dirs present 340/364 | excl | - | 37,888,389 | excl | DMS-MaP mutation-profile reads, bridge to PDB missing |
| source-2057c99a8d47 | X | - | 23,592,042 | 4.02 | v2 dirs present 47/47 | excl | - | 23,592,042 | excl | SFT-format tables derived from other sources (phase 2), out of T9 scope |
| source-d5915ab673d7 | C | Reactome stable id | 18,269,023 | 1.42 | v2 dirs present 66/66 | fold_pending | - | 18,269,023 | excl-or-later | Reactome: same |
| ppiref | C | PDB entry + chain pair | 4,543,865 | 26.88 | v3 catalog bytes | fold_pending | - | 4,543,865 | excl-or-later | interface structure files: fold into structure pack (T9-08 decides) |
| pubchemqc-jcim2017-b3lyp | C/X | - | 3,982,424 | 20.70 | v2 dirs present 49/49 | fold_pending | - | 3,982,424 | excl-or-later | crossref facets realised in T9-05 (PubChemQC/SPICE 1,898,004); property rows themselves not rendered |
| protein-epistasis | C | domain / UniProt accession + mutation | 3,971,087 | 2.13 | v2 dirs present 4477/4490 | fold_pending | - | 3,971,087 | excl-or-later | mutant stability rows; ProteinGym-like protection would apply; no bridge |
| jglaser-binding-affinity | C | sequence hash + canonical SMILES | 3,673,458 | 0.18 | v2 dirs present 2/2 | fold_pending | - | 3,673,458 | excl-or-later | affinity rows keyed by sequence hash + SMILES; no bridge |
| lbdd | C | InChIKey (after RDKit) | 3,522,714 | 2.54 | v2 dirs present 11/11 | fold_pending | - | 3,522,714 | excl-or-later | molecule sets (MOSES etc.), no InChIKey column read yet; mostly subsets of ZINC/PubChem |
| open-alphaseq | C | sequence hash | 3,411,816 | 0.17 | v2 dirs present 18/18 | fold_pending | - | 3,411,816 | excl-or-later | yeast-display affinity rows keyed by sequence hash; no bridge |
| pcqm4mv2 | C | PubChem CID (bridge missing: official XYZ index -> CID) | 3,378,606 | 1.03 | v3 catalog bytes | fold_pending | - | 3,378,606 | excl-or-later | HOLD_NO_EXPLICIT_XYZ_INDEX_TO_CID_MAPPING: no CID/InChIKey for the molecules |
| bindingdb | C | UniProt accession + InChIKey | 3,237,052 | 0.53 | v2 dirs present 1/1 | fold_pending | - | 3,237,052 | excl-or-later | activity facets realised in T9-05 (1,556,718 facets); about 1M rows with stereo-layer mismatch held out by desk decision |
| source-1fd0ec1af2eb | C | UniProt accession | 2,962,608 | 1.25 | v2 dirs present 4/4 | fold_pending | - | 2,962,608 | excl-or-later | IntAct: same |
| source-10e11a844d41 | C | UniProt / BioGRID gene id | 2,950,299 | 0.14 | v2 dirs present 1/1 | fold_pending | - | 2,950,299 | excl-or-later | BioGRID: interaction facets not rendered in T9-04 |
| biolip3 | B-prot/C | PDB entry + chain + ligand | 2,764,989 | 13.65 | v3 catalog bytes | fold_pending | - | 2,764,989 | excl-or-later | ligand-binding facets: not rendered in T9-04/05 (no line format) |
| source-42887feb0c12 | C | SMILES / InChIKey | 763,520 | 0.09 | v2 dirs present 15/15 | fold_pending | - | 763,520 | excl-or-later | MoleculeNet benchmark tables: protected status unchecked before rendering |
| pdbbind | C | PDB code | 595,652 | 5.20 | v3 catalog bytes | fold_pending | - | 595,652 | excl-or-later | affinity index rows: fold into protein/compound packs, not rendered; PDB-code bridge incomplete |
| crossdocked2020-v1-3--ppiref | X | - | 447,299 | 1.26 | v3 catalog bytes | excl | - | 447,299 | excl | gnina atom fragments of docked poses (generated geometry) |
| pubchem-description-text | C | PubChem CID | 430,202 | 0.08 | v2 dirs present 431/431 | fold_pending | - | 430,202 | excl-or-later | text facet of cpd-pack: annotation rows; no recipe line (literature facet lists PMID only) |
| pmc-oa-xml-txt-partial | A | PMCID | 318,669 | 2.96 | v2 dirs present 21/21 | build | T9-09 (this ticket) | 318,669 | decide | out_of_recipe in T9-03; about 51,800 txt records are whole articles (T9-03 sample n=300): candidate A items by the A-doc recipe |
| pubchem-monthly-sdf | C | - | 318,528 | 0.15 | v3 catalog bytes | fold_pending | - | 318,528 | excl-or-later | monthly update overlap with full 2D by CID not checked; 159,264 records |
| wwpdb-mmcif | B-struct | PDB entry | 268,332 | 44.35 | v3 catalog bytes | build | T9-08 (parallel) | 268,332 | other ticket | PDB-entry pack |
| source-88504af8f2ce | C/X | UniProt id | 261,412 | 0.03 | v2 dirs present 16/16 | fold_pending | - | 261,412 | excl-or-later | vocabulary files for annotation text; not rendered in T9-04 |
| source-995e05b92c35 | C | PubChem CID (partial: 29,463 candidate paths) | 113,986 | 34.13 | v2 dirs present 16/16 | fold_pending | - | 113,986 | excl-or-later | SPICE: crossref facets realised in T9-05 where a CID candidate exists |
| biorxiv-europepmc-benchmark-probe | X | - | 10,082 | 0.02 | v2 dirs present 23/23 | excl | - | 10,082 | excl | benchmark probe set, not training text |
| finefineweb | A | URL hash | 521,777,947 | 1,500.78 | v2 dirs present 5220/5220 | built | T9-03 a-20261111-r1 | 0 | done | text items by L1 reference; overall ledger 91.4998% referenced, exclusions listed in T9-03 |
| pes2o-v3 | A | corpus id / DOI / PMID | 45,200,821 | 234.03 | v2 dirs present 196/196 | built | T9-03 a-20261111-r1 | 0 | done | text items by L1 reference; overall ledger 91.4998% referenced, exclusions listed in T9-03 |
| uniprot-trembl | B-prot | - | 298,861,270 | 92.16 | v3 catalog bytes | built | T9-04 prot-pack-s20261111 | 0 | done | 149,430,635 entries have an item |
| pubmed | A | PMID | 90,762,832 | 89.43 | v2 dirs present 1637/2624 | built | T9-03 a-20261111-r1 | 0 | done | text items by L1 reference; overall ledger 91.4998% referenced, exclusions listed in T9-03 |
| pmc-common-pile | A | PMCID | 8,137,734 | 80.29 | v2 dirs present 17/34 | built | T9-03 a-20261111-r1 | 0 | done | text items by L1 reference; overall ledger 91.4998% referenced, exclusions listed in T9-03 |
| pubchem-2d-sdf | B-cpd/X | PubChem CID / InChIKey | 250,519,304 | 74.26 | v3 catalog bytes | built | T9-05 t9-05-cpd-20261111 | 0 | done | 124,637,872 items; 570,710 duplicate-CID rows, 3 without InChIKey, 26,331 held by protected-molecule patch without body |
| fineweb-edu-sample-10bt | A | URL hash | 9,672,101 | 16.63 | v2 dirs present 14/14 | built | T9-03 a-20261111-r1 | 0 | done | text items by L1 reference; overall ledger 91.4998% referenced, exclusions listed in T9-03 |
| moltextnet | A | text hash (compound anchor if a CID/SMILES is given) | 2,474,584 | 1.60 | v2 dirs present 1/1 | built | T9-03 a-20261111-r1 | 0 | done | text items by L1 reference; overall ledger 91.4998% referenced, exclusions listed in T9-03 |
| source-ccf889fe6089 | A | row hash | 1,253,230 | 1.08 | v2 dirs present 1/1 | built | T9-03 a-20261111-r1 | 0 | done | text items by L1 reference; overall ledger 91.4998% referenced, exclusions listed in T9-03 |
| biorxiv-abstracts-api-partial | A | DOI + version | 480,700 | 0.60 | v2 dirs present 17/17 | built | T9-03 a-20261111-r1 | 0 | done | text items by L1 reference; overall ledger 91.4998% referenced, exclusions listed in T9-03 |
| biorxiv-europe-pmc | A/X | - | 349,422 | 0.51 | v2 dirs present 700/700 | built | T9-03 a-20261111-r1 | 0 | done | text items by L1 reference; overall ledger 91.4998% referenced, exclusions listed in T9-03 |
| uniprot-swiss-prot | B-prot | - | 1,151,496 | 0.51 | v3 catalog bytes | built | T9-04 prot-pack-s20261111 | 0 | done | all 575,748 entries have an item |
| uspto-rxn-interleaved | A | row hash | 1,588,709 | 0.40 | v2 dirs present 4/4 | built | T9-03 a-20261111-r1 | 0 | done | text items by L1 reference; overall ledger 91.4998% referenced, exclusions listed in T9-03 |

Sum of L1 records over the 53 rows: 75,613,866,371 (T9-01 denominator 75,613,866,371, difference 0).

## Parts of the inventory that had no stated exclusion reason (now closed)

T9-01 gave a reason for every part except these; each now has one (member lists read from the frozen batch manifest, 95 members, all status PASS):

- nas4 `(default)` 532,582: `rnagenesis-utr-*` 3 csv.gz (326,033 + 106,530 + 100,017 rows) and `ENSEMBL_VERSION`, `ENSEMBL_FTP_README` (1 row each). UTR library measurement csv files (contents not read), no anchor: excluded.
- nas4 `nonxdc|冻结` 637,187: JASPAR2026 3 members 389,418; deepstarr-zenodo-5502060 9 members 163,748; azimuth 69 members 78,636; rfam-15.1 6 members 5,132; silva-138.1 4 members 164; rnacentral-27.0 3 members 56; HUMAN_DNA_RNA_README.md 33 (sum 637,187).
- `source-88504af8f2ce` `(default)` fold 0 records: empty rule, nothing to place.
- pmc-oa `todo` 318,669: see order item 2.
- `.gpa` copy of GOA (560,383,847; GAF 560,570,801): excluded as a likely duplicate rendering; not byte-checked, stays so labelled.

## Amendment 2026-11-11 (after the build; the page above is unchanged)
- zinc20-2d: built, 1,884,016,434 items; `.txt` is the canonical copy and `.smi` is proven equal (4275 of 4275 tranches), the reverse of the plan's note above. See the ticket Answer.
- pmc-oa-xml-txt-partial: built for the txt article records (159,195 items, 38,135 records referenced after the licence hold); xml and metadata fragments `out_of_recipe`.
- zinc20-3d: excluded `out_of_recipe`, as planned. Planned item 7 (fold_pending groups) was not built; the reasons stand as written.


## Amendment 2026-11-12: disposition of the 28 `fold_pending` groups (the pre-build page above is unchanged)
The planned label `excl-or-later` is replaced by one of: **ticket** (a follow-up ticket owns it; status as that ticket's file shows at the time of writing, nothing built yet), **partly folded + excluded rest** (some facets are in an existing pack, the rest excluded with the reason), or **excluded** (not in the first release; reason and what would unblock it). None of these 28 groups is referenced by an item except where a number says so.

| group | disposition | reason / what blocks it |
|---|---|---|
| source-0975d15c28a0 (Pfam), source-1b5a15586ce7 (InterPro), source-545bc49813eb (GO/GOA), source-d5915ab673d7 (Reactome), source-1fd0ec1af2eb (IntAct), source-10e11a844d41 (BioGRID), biolip3 | ticket [T9-10](../10-protein-bridge-facets/ticket.md) (claimed 2026-11-11T23:50Z, not built) | protein-pack bridge facets: row format and licence row per source are T9-10's question. GO `.gpa` copy (560,383,847) stays excluded as a likely duplicate of the GAF rows, not byte-checked |
| lbdd, jglaser-binding-affinity, open-alphaseq, protein-epistasis, pcqm4mv2, source-42887feb0c12 (MoleculeNet) | ticket [T9-11](../11-small-datasets/ticket.md) (open, not started) | each is to be built or excluded with a reason there; pcqm4mv2 is blocked by HOLD_NO_EXPLICIT_XYZ_INDEX_TO_CID_MAPPING, MoleculeNet and protein-epistasis by an unchecked protected status, lbdd by the unmeasured InChIKey overlap with ZINC/PubChem |
| bindingdb | partly folded + excluded rest | 1,556,718 activity facets in the compound pack (T9-05); about 1M rows with stereo-layer mismatch are held out by the desk decision, the other unmerged rows are ambiguous matches listed in T9-05 |
| stitch | partly folded + excluded rest | 892,266 protein_link facets (T9-05, evidence level 5); the 7.02B link rows without a both-end bridge are excluded: they cannot be tied to a CID and a UniProt accession by an explicit identifier |
| pubchemqc-jcim2017-b3lyp, source-995e05b92c35 (SPICE) | partly folded + excluded rest | 1,898,004 crossref facets (T9-05); the quantum-property rows are excluded: no property line format in the compound recipe, so rendering them would be a new recipe version |
| w1-nonprotein | partly folded + excluded rest | Rhea reactions (73,890 facets) and the ChEBI to CID bridge in T9-05; ChEMBL, ChEBI, COCONUT, spectra, BioAssay rows excluded from the first release: no line format and no licence row; a recipe version would unblock them |
| pubchem-cid | partly folded + excluded rest | 6,095,357 PMID literature facets (T9-05); the other CID tables repeat PubChem 2D SDF fields (not byte-checked) and are excluded as such |
| pubchem-3d, zinc20-3d | excluded | 3D conformer facet has no line format and the bodies would be as large as the source; unblock: a 3D recipe version. zinc20-3d additionally needs the ZINC-id to InChIKey link, which this pack's `crossref/` and tranche tables provide |
| pubchem-monthly-sdf | excluded | overlap with the full 2D set by CID is not checked; its 159,264 records are a monthly update of the same CIDs; unblock: a CID-level diff against the compound pack |
| pubchem-description-text | excluded | annotation rows; the compound recipe's literature facet lists PMIDs only and has no free-text facet; unblock: a text facet decision |
| pdbbind, ppiref, source-3361f6950cf1 (PLINDER) | excluded from this release | structure and affinity indices fold into the wwPDB pack ([T9-08](../08-build-wwpdb-structure-pack/ticket.md)) or protein pack as facets, but no ticket renders them; the PDB-code bridge is incomplete (T9-01). PLINDER's 1.2B sampling/similarity rows are evaluation machinery and stay excluded |
| proteina-training-index | excluded | AFDB cluster-rep sequences and membership tables are split and dedup resources, and the UniProt-keyed member list is absent; unblock: a cluster-member facet in T9-10 |
| source-88504af8f2ce | excluded | 257,046 vocabulary-file records; name/parent text is rendered only if T9-10 adopts the InterPro/GO name facets; the 0-record default rule is empty |

Records referenced by items are therefore unchanged by this amendment; what changed is that every group now has an owner or a stated reason.

## Amendment 2026-11-12 (b): BioLiP3 label correction (the page above is unchanged)
In the biolip3 row, the record count 2,764,989 is the v2 catalog / inventory count (989,058 table rows + 1,775,931 structure-unit rows), not a v3 figure. Only the bytes, 13,654,483,857 (13.65 GB), come from the v3 catalog (`_catalog-v3-draft/units.parquet`, 1,984 units). The v3 record count is 2,852,810 = 989,058 table rows + 1,863,752 structure-unit rows; the difference to v2 is 87,821 records, all in out_of_recipe units. The disposition of biolip3 (ticket T9-10) is unchanged. `group-list.csv` keeps the original values; read its biolip3 `l1_records` as the v2 count and `l1_bytes` as v3.

> Correction (T9-15, 2026-11-12): rows 28, 35, 107 and 108 call the other pubchem-cid tables (Date/Title) duplicates of 2D SDF fields; T9-15 measured otherwise: Title equals a base name in only 51.6% of CIDs and the 2D SDF record has no date. Only CID-SMILES (100.000% equal) and CID-IUPAC (99.35%) duplicate base fields. Title/Date/Synonym and the w1 families were built in `cpd-pack` 5; see tickets/15-pubchem-cid-w1-facets/group-list.md.
