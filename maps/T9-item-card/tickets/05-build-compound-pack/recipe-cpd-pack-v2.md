# Recipe `cpd-pack` version 2 (section line formats)

Defined by T9-05; recipe 1 (`render_items.py`, the spec page) is untouched. Reference implementation: `code/cpdlib.py`
(`render_v2`, `frag`, `select`). Samples: `samples/in` (item + facets with payload) and `samples/out` (rendered text).
Rule: for an item whose facets are all version-1 kinds and that has at most one name, version 2 output equals version 1
byte for byte (checked on the spec sample `B_compound_49000587`).

## Template

```text
Compound: <first name; else "PubChem CID <cid>">
PubChem CID: <cid>
InChIKey: <key>
Molecular formula: <formula> (molecular weight <mw>)
SMILES:
<|mol_smi_start|><smiles><|mol_smi_end|>
Computed properties (PubChem): XLogP3 …; TPSA …; heavy atoms …; H-bond donors …; H-bond acceptors …; rotatable bonds …; net charge ….     (as version 1)
Other names: <name>; <name>.                                   (names facets 2..n, render_key order a_iupac, b_systematic, c_openeye, d_cas, e_traditional; identical texts folded)
Bioactivity (BindingDB, measured):                             (activity)
- UniProt <acc> <target name, ≤80 chars> (<organism, ≤60 chars>): <Ki|IC50|Kd|EC50> <value as in source, may carry > or <> nM[; PMID <n>]
Associated proteins (STITCH database-integrated candidates, not experiments):   (protein_link)
- UniProt <acc> (<Reviewed|Unreviewed>); STITCH combined score <0-1000>/1000
Reactions (Rhea, matched through ChEBI):                       (reaction)
- Rhea:<id> (<substrate side|product side|substrate or product side|side, role not stated>)
Literature (PubChem CID-PMID):                                 (literature)
- PMID <n>[: <title>]                                          (title only when a facet carries one; version 2 builds carry none)
Cross-references: <db> <id>; <db> <id>.                        (crossref: PubChemQC "CID <cid>"; SPICE "<release>/<record hash12>")
```

Sections without facets are omitted. Within a section lines sort by `render_key` then `facet_idx`.
`render_key`: activity `<pmid>|<type>` (the PMID string, empty when the row has none; UniProt does not enter the key, so several activities of one PMID sort by type then `facet_idx`), reaction `<rhea id>|<side>`, protein_link `<uniprot>`, literature `<pmid>`
(byte order; PMID is not zero padded, so "10" sorts before "9"), crossref `<db>`.

## Facet rules (what merges)

| kind | source | merge rule | evidence |
|---|---|---|---|
| activity | BindingDB L1 | source-declared PubChem CID in the 2D set and the source InChIKey equals the 2D record's key (or is absent); or no CID and the full InChIKey maps to exactly one CID. One chain targets only (`Number of Protein Chains` = 1) with a UniProt id. | 1 |
| protein_link | STITCH two-end unique paths (bridge `stitch-unique-endpoint-direct-paths`) | explicit source CID, both ends unique | 5 |
| reaction | Rhea participants (bridge `rhea-participant-chebi-paths`) through the new bridge `chebi-pubchem-cid-full-inchikey` | ChEBI full InChIKey equals exactly one CID, and the key belongs to one ChEBI entity | 3 |
| literature | PubChem CID-PMID L1 | CID in the 2D set; distinct pairs | 2 |
| crossref | PubChemQC bridge `CID_AND_FULL_STATED_KEY_AGREE`; SPICE bridge `full_key_structure_candidate` with equal formula and one anchor | as stated | 2 |

Not merged, kept in the candidate side tables (`cand/`, never rendered, never counted as item facets): BindingDB rows whose
key differs from the PubChem key only in the stereo/isotope layers, whose key conflicts in the connectivity block, whose
key matches several CIDs, or whose CID is absent from the 2D set; STITCH source chemicals with more than one candidate CID;
PubChemQC rows that are not a full-key agreement; SPICE rows without a unique full-key match; Rhea participants whose ChEBI
entity has no unique CID. This is a deviation from the spec text ("kept as evidence-5 candidate facets"): candidates are stored
beside the pack, not inside any item.

## Caps and budget (unchanged numbers)

Caps per kind as in the spec table. The 24,576-character budget applies to every kind except `structure` and the required
core `identifiers` (a build with the budget applying to `identifiers` raised `KeyError` on an item whose names alone exceeded
the budget; fixed before the final build, see ticket Log).

## Facet table convention in this build

Base facets (structure, names, identifiers, properties) come from the item's own L1 unit row (`l1_unit_id`, `l1_unit_row`) and
are not written as facet rows (storage: 5 rows per item came to ~1.5 KB per item in a smoke build). They are counted in
`facets_kept_by_kind`. Rows exist for the externally sourced kinds only.

## Version 3 (isolation hold)

Version 3 renders exactly as version 2 except for one case: an item whose molecule is a protected record (full InChIKey equal to a
key of the T1-18 protected-molecule register), in any split, does not render its own representation (structure, names,
identifiers, properties; facet rows with state `withheld_protected`). The remaining facets render under

```text
Compound: PubChem CID <cid>
PubChem CID: <cid>
<activity / associated proteins / reactions / literature / cross-references sections as in version 2>
```

and an item with no remaining facet has no body (coverage `core_withheld`, detail `isolation_hold`). Reference: `code/cpdlib_v3.py`.
Dev and test matches are held the same way (patch tag `holddt`); counts are in `patch/isolation_hold/match_stats.json`.
