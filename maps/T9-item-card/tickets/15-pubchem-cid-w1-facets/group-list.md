# T9-15 group list: pubchem-cid and w1-nonprotein

Denominators: catalog records of the v2 catalog `/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/` (pubchem-cid 1,335,098,764; w1-nonprotein 391,908,169); bytes from the T9-09 byte scan (13.77 GB and 78.35 GB) and a stat of the unit directories for the non-BioAssay families. The 125,234,916 PubChem 2D-SDF records of the compound pack (T9-05) are the anchor set; 124,637,872 of them have an item. L1 read as released: pubchem-cid v2 slim (`/nas/nas5/.../pubchem-cid/l1/20261102-schema-v2-scale-slim-v1`), w1 from `/nas/nas2/.../w1-nonprotein/l1/2026110x-*`; no L1 v3 catalog or reader was used. Written after the profiling jobs (a1, a3, a4, a5, a8: decisions below rest on their numbers) and during the build; the build was started per table once its decision was made, as the desk asked. Ledger: `results/ledger.json` (difference 0 for both groups); full numbers per table are in the ticket Answer.

Types: C = relation or measurement aggregate merged into the compound pack as a facet of recipe `cpd-pack` 5 (patch segment); X = excluded with the evidence in the last column. Bridge status: "explicit CID" = CID column of the source row; "full InChIKey" = 27-character key equal to the key of exactly one item CID; ambiguous keys stay in `cand/`.

Correction for the T9-09 group list (rows 28, 35, 107, 108): the pubchem-cid tables Title and Date are not duplicates of 2D-SDF fields. Measured on the sample below, the title equals one of the five 2D-SDF names in only 51.6% of CIDs and the 2D-SDF record has no date; only CID-SMILES (100.000% equal) and CID-IUPAC (99.35% equal) duplicate base fields. Title, Synonym and Date are built here as facets.

## pubchem-cid (12 catalog entries, 6 canonical tables + 6 retired duplicates)

| table | records | anchor | type | decision and evidence |
|---|---:|---|---|---|
| CID-Title | 124,664,206 | explicit CID | C `pc_title` | built; 124,620,292 rendered. Title equals one of the five 2D-SDF names in only 51.6% of CIDs (sample n=12,001,461 CIDs, every 10th 2D-SDF unit): new text for the rest |
| CID-Synonym-filtered | 117,915,648 | explicit CID | C `pc_synonym` | built; 103,238,095 rendered; 9,828,153 rows repeat the title; 3,065,430 repeat a base name |
| CID-Date | 124,664,206 | explicit CID | C `pc_date` | built; 124,625,675 rendered (one short line per item) |
| CID-PMID | 51,878,601 | explicit CID | already C `literature` (T9-05) | not rebuilt; 6,033,040 of the 51,878,601 rows are in bodies (cap 20 per CID); the table has 2,590,686 CIDs, 4,359,604 distinct pairs belong to protected-molecule items |
| CID-SMILES | 124,664,206 | explicit CID | X | equal to the 2D-SDF `PUBCHEM_SMILES` string in 12,001,461 of 12,001,461 sampled CIDs (`profile/a2b_compare.json`): duplicate of a base facet |
| CID-IUPAC | 123,762,515 | explicit CID | X | equal to the 2D-SDF `PUBCHEM_IUPAC_NAME` in 11,838,478 of 11,916,422 sampled CIDs (99.35%); the other 0.65% (about 0.8M rows if the sample holds) are not in bodies |
| 6 retired copies (CID-PMID.gz, SMILES, Date, IUPAC, Synonym-filtered, Title) | 667,549,382 | - | X | `dedup_class a` in the catalog: duplicates of the canonical tables above (record counts equal table by table); the content is represented only through the canonical table |

## w1-nonprotein (88 families = 72 ChEMBL tables + 16 other families, as keyed in ledger.json; 29,782 BioAssay catalog entries are one family)

| family | records | anchor | type | decision and evidence |
|---|---:|---|---|---|
| PubChem BioAssay (S29, 2,015 zips) | 279,936,978 | explicit CID | C `bioassay` aggregate | built; per CID: tested/active/inactive/inconclusive/unspecified counts plus up to 24 active AIDs. 269,391,438 result rows are counted in rendered text (97.6% of 275,974,976 data rows); only the active AIDs named (5,917,238 of 7,127,973 active CID-AID pairs) are visible one by one. 3,938,371 rows have no CID; 3,962,002 are column-description rows |
| ChEMBL activities | 24,527,044 | full InChIKey | C `chembl_activity` | built; 2,748,959 rendered (11.2%). Filters (rows): not merged 1,624,356; no value 3,172,186; units not nM 7,910,415; flagged 540,130; assay not direct or confidence < 8 7,698,497 |
| ChEMBL molecule_dictionary + mechanism, indication, ATC, synonyms | 2,921,148 (+ small tables) | full InChIKey | C `chembl_drug` | built; 2,771,634 rendered (94.9%); 25,364 keys shared by several CIDs, 94,454 keys without item, 23,329 without key |
| ChEMBL compound_structures | 2,897,819 | - | key input | InChIKey used for matching, structure not rendered |
| ChEMBL assays, target_*, component_sequences, docs | join inputs | - | key input | used to build the activity lines; row-level share not measured |
| other 53 ChEMBL tables (activity_properties 12.2M, chembl_id_lookup 5.5M, structural alerts 5.0M, compound_records 3.8M, molecule_hierarchy 2.8M, compound_properties 2.9M, ligand_eff 2.2M, ...) | see ledger | - | X | no line format in recipe 5 (derived values, id registries, alerts, parent-salt links, duplicates of PubChem computed properties); not merged |
| ChEBI pgsql dump (L2 `chem_chebi_pg`) | 16,707,722 | full InChIKey via the T9-05 bridge | C `chebi` | built; 175,578 CIDs rendered of 242,811 ChEBI compounds (72.3%); 12.0M `uniprot` xref rows are protein-side links and are not merged here |
| ChEBI SDF/OWL files | 505,514 | - | X | assumed to be the same entries as the dump in other formats; not verified (505,514 records vs 16,707,722 in the dump) |
| COCONUT csv | 738,794 | full InChIKey | C `np` | built; 625,094 rendered (84.6%); 6,586 keys shared by several CIDs, 95,922 without item |
| COCONUT 2D/3D SDF, SQL dump | 1,476,100 + 10,224,266 | none | X | SDF records carry coordinates only (empty name, no key); SQL rows are database tables joined by internal ids |
| GNPS ALL (2,090,500), GNPS library (16,100), MassBank RIKEN (139,006) | 2,245,606 | full InChIKey | C `spectra` | built as per-source summaries; 997,939 GNPS and 109,779 MassBank spectra counted (47.7% and 79.0%); library file: 15,874 of 16,100 rows match an ALL_GNPS row by InChIKey, precursor m/z and type; the other 226 rows are not used |
| MassBank NIST msp, JSON-LD | 139,006 + 278,012 | - | X | assumed copies of the RIKEN spectra (NIST has the same count; JSON-LD has 2 elements per spectrum = 2 x 139,006); not verified |
| AqSolDB | 9,982 | InChIKey in file | X | solubility label table; overlap with the protected benchmark register not evaluated here |
| MoleculeNet (15 tables) | 1,335,666 | SMILES | X | built by T9-11 as own items; benchmark labels are not copied onto compound items |
| ORD | 2,428,940 | none | X | reactions as serialized protobuf with names, SMILES, InChI; no explicit CID or InChIKey (one record read) |
| Rhea (4 files) | 772,461 | - | X | assumed to hold the reactions already used by T9-05 (73,890 reaction facets from the rhea-r2 bridge); not verified, the record counts differ (772,461 vs 73,890) |
| SPICE hdf5 | 113,986 | - | X | conformations and energies, no line format (T9-05 holds the cross-reference only) |
