# T9-20 group list (written before any build or executor job)

Written 2026-11-12 (stamp corrected to `date -u` at 2026-11-12T12:06Z; written before any extract or join job). Later changes are dated amendments at the end; this table is not edited.

Denominators and where they come from (all read before the build, light inspection on node-3):
- pcqm4mv2: v3 catalog `_catalog-v3-draft/units.parquet`, 1 unit, 3,378,606 records, 1,033,774,001 stored bytes (T9-11 group list says the same). Identity: RDKit full InChIKey of the record's mol block (no CID in the record; the title line is a `.xyz` path of the PubChemQC tree).
- lbdd 3D: v2 catalog `_catalog/l1-20261101/lbdd.parquet`, 7 of its 11 rows are 3D molblock+charges files: `molblock_charges_0..4.h5` (321,882 + 321,884 + 313,629 + 313,628 + 313,628 = 1,584,651 records) and two small pickles (1,000 + 100), together 1,585,751 records, 2,485,407,545 bytes on disk (file sizes of the 7 unit dirs, counted today). The other 3,522,714 - 1,585,751 = 1,936,963 lbdd records are MOSES SMILES rows (T9-11 built their items) and are not part of this ticket. Record = `payload` (atoms with x,y,z, bonds, per-atom `charges` float32) + `raw_record` (mol block bytes, "RDKit 3D"). Identity: RDKit full InChIKey of `raw_record`.
- SPICE: `source-995e05b92c35` 16 units, 113,986 records (one record per hdf5 group, i.e. per molecule/complex entry), 2,008,126 conformations (sum of `conformations_count`, counted today), 34,134,531,811 bytes. The `w1-nonprotein` catalog rows that name `SPICE-2.0.1.hdf5` are the SAME 16 L1 units (equal `key` set and equal `output` dirs, checked today): the second "ingest" is a second catalog entry, not a second set of records, so the ledger counts 113,986 records once and records the alias. Identity: RDKit full InChIKey of the group's `smiles` field (atom-mapped, explicit H); multi-component SMILES ('.') cannot be a single-compound item.
- Packs: compound pack `cpd-pack` (T9-05, anchor PubChem CID, 124,637,872 items) and `zinc-pack` (T9-09, anchor full InChIKey). Existing conformer sections (T9-16 output `t9-16-facets-20261112/seg`, now including the four former extra bands): `conformer3d-pubchem-3d` (+band1..3), `conformer3d-zinc20-3d` (+band1), `qc_b3lyp`.

| # | group | records | stored bytes | type | anchor | bridge | decision | basis |
|---|---|---:|---:|---|---|---|---|---|
| 1 | pcqm4mv2 | 3,378,606 | 1.03 GB | C (conformer section) | InChIKey (RDKit from mol block) -> cpd-pack item (min CID of the key) else zinc-pack item | full-key only; hit rate measured on ALL records in the first executor job (T9-11 estimate: 55.0 % in PubChem pack, n = 30,000; not reused) | build | T9-16 row format; only items with no conformer section yet get the row |
| 2 | lbdd 3D molblock + charges | 1,585,751 | 2.49 GB | C (conformer section) | same | same; most molecules expected to be aliases of PubChem/ZINC items (T9-11: of the SMILES rows 1,356,937 PubChem, 283,610 ZINC) | build | same; per-atom charges NOT rendered (method not stated in the record) |
| 3 | SPICE | 113,986 | 34.13 GB | C (conformer section) | same | via the `smiles` field | build | first conformation per entry, bohr -> Angstrom, energy line from the record |

Row format (reused from T9-16 `conf_render.py` and its Answer, one section appended after the base body, kind `conformer3d`): header line naming the source, `Atoms: <n> (<h> heavy)[; bonds: <b>]`, `Heavy-atom coordinates (Angstrom; hydrogens omitted; element x y z):`, one line per heavy atom in record order, at most 64 heavy atoms, 3 decimals half away from zero, `(<k> more heavy atoms omitted)` when truncated. SPICE adds `DFT total energy: <e> hartree` (value and unit from the record).

Rules fixed before the build (not changed after results):
1. One section per item. Priority when several records of the three sources hit the same item: pcqm4mv2, then SPICE, then lbdd; inside a source the lowest `record_id`.
2. An item that already carries a conformer or QC geometry section (any of the T9-16 conformer segments incl. bands, or `qc_b3lyp`), or whose InChIKey has one through another CID or the zinc pack, gets NO row (ledger state "has_geometry"); the count of these is reported as the overlap the ticket asks for. Reason: a second geometry of the same molecule would repeat the section, not add a molecule.
3. Only full-InChIKey equality attaches a row (a 3D structure of another stereoisomer must not sit on an item). Connectivity-level (first 14 characters) hits that fail the full-key test are counted (state "conn_only") but not attached.
4. Protected molecules: records whose RDKit key is in the T1-18 register (68,639 keys) or whose item is held get no row; text13, secret-pattern screens run on every rendered text; positive controls as in T9-16.
5. Licence: tags per the map decision (CLEAN_ALLOW / INTERNAL_RESEARCH_USER_APPROVED), found string or "unverified" with evidence pointer, in a retag table next to the segment; R6 and the T1-19 registry untouched.

Yield expectation (T9-18 draft, to be replaced by the measurements): pcqm4mv2 ~1.69 GB if every record were rendered; the PubChemQC B3LYP section already covers 3,507,725 items, and the PCQM4Mv2 molecules are drawn from the PubChemQC set (to be measured, not assumed), so the real increment can be much smaller.

Output: `/nas/nas6/users/wzc/datasets/training-items-v1/t9-20-qm-facets-20261112`; work files `/nas/nas5/users/wzc/datasets/_t9-20-work`. Never nas3.
