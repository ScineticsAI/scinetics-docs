# Recipe `struct-pack` (B class, anchor `pdb`)

This file defines the recipe for T9-08. The design page `data/v1/03-tasks-samples/training-item.md` is not edited by this ticket; the driver decides whether to adopt it. Code: `code/structlib.py` (its sha256 is `recipe_code_sha256` of every item).

Anchor: `item_id = logical_id = B:pdb:<PDB id, upper case>`; one item per L1 `wwpdb-mmcif` entry record (fragment 0 for entries stored in several fragments; continuation fragments belong to their entry, see the ledger). `exposure_group = ent:pdb:<ID>`, `parent_ids = ["pdb:<ID>"]`, split by the spec bucket rule on `pdb:<ID>`.

## Versions

| version | meaning |
|---|---|
| 1 | all facets rendered |
| 2 | protected entry (any exact hit, see below): no `seq` facets, no coordinate facets, and the single text lines (header or facet line) whose removal clears a text13 exact hit (their sha256 in `drop_line_sha256_json`). Everything else as version 1. Built only as an additive patch segment. |

## Facets, order, caps

Render order, cap per entry (selection by the spec rule: `(evidence_level, sha256(seed|item_id|kind|facet_key))` first `cap`, then rendered by `render_key`, `facet_key` unique within a kind so no ties):

| kind | source in the entry mmCIF / L1 main row | cap | evidence |
|---|---|---:|---:|
| core (header, not a row) | `struct.title`, `struct_keywords`, method, resolution, dates | 1 | 2 |
| `entity` | polymer entities (`src_entities`, `entity.pdbx_ec`, source organism) | 128 | 2 |
| `seq` | the entity's canonical sequence, full length, never cut; follows its entity | = entities | 1 |
| `ligand` | `pdbx_entity_nonpoly` + `chem_comp` (water excluded) | 32 | 1 |
| `uniprot` | `struct_ref` rows with `db_name = UNP` and an accession (explicit identifier) | 64 | 2 |
| `literature` | `citation` (PMID or DOI, title, journal, year; no abstract) | 20 | 2 |
| `coord_polymer` | model 1 (lowest model number), alt_id blank or A: CA of protein residues, C4' of nucleotides | 24,576 chars | 1 |
| `coord_ligand` | model 1, non-water HETATM atoms that are not hydrogen | 8,192 chars | 1 |

Scale control: the text kinds (entity, ligand, uniprot, literature lines) together may not exceed 24,576 characters (spec rule 3; `seq` and coordinates excluded). Coordinates are the structure core and are cut by this recipe-specific rule: lines are kept in order (chain order of the L1 `chains` list, atom order of the L1 atoms table) while the running sum of `len(line)+1` stays within the cap; the first line that does not fit and all after it are dropped, and the body says `(N more lines omitted)`. `facets_truncated` is true if any cap, the text budget or a coordinate cut applied; the table has `coord_lines_total/kept`. The caps are setup values chosen before the build from a one-unit smoke build (n = 1,747 entries), not tuned afterwards.

Coordinates are written as `<chain> <residue> <label_seq_id|atom> x y z` with `coord_decimals` decimals from the L1 integer (if the integer is NULL, the L1 `fmt_*_text` token). No special boundary tokens are invented for them (the design page says 3D representations are not rule-rendered text).

Sequence lines use the content-store boundaries (`<|prot_aa_*|>`, `<|dna_seq_*|>`, `<|rna_seq_*|>`; other polymer types plain). The protein line is byte-identical to the T9-04 registry B line format.

## Licence

`PERMITTED_INTERNAL_NONCOMMERCIAL:wwpdb`, class ALLOW, tag "desk-approved, licence text not verified"; recorded terms unknown. Registry: `item-license-registry.json` in the ticket folder.
