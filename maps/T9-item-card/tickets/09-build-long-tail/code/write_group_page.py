import json, csv
D = "/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/09-build-long-tail/"
rows = json.load(open(D + "out/group_rows.json"))
rows.sort(key=lambda r: (-r[8], -r[4]))
def f(n): return f"{n:,}"
def gb(b): return f"{b/1e9:,.2f}"
with open(D + "group-list.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["group", "type", "anchor", "l1_records", "l1_bytes", "bytes_basis", "status", "built_by", "uncovered_records", "decision", "reason"])
    for r in rows: w.writerow(r)
L = []
L.append("# T9-09 group list (before building)\n")
L.append("Written 2026-11-11 before any build. Records = sum of `records` per group from [inventory.csv](../01-coverage-inventory/inventory.csv) (53 groups, total 75,613,866,371, same as T9-01). Bytes = stored L1 bytes: v3 catalog `bytes` where the group is converted to v3 (`_catalog-v3-draft/units.parquet`), else file sizes under the v2 output dirs that still exist (job `t909-bytes-0@node-16`, `t909-bytes-1@node-7`; counts of present/total dirs in the basis column; retired dirs are not counted, so those bytes are lower bounds). Uncovered = records of the group not referenced by any item built so far; for `fold_pending` it counts all the group's records although a few facets are realised (named in the reason). Machine-readable copy: [group-list.csv](group-list.csv).\n")
L.append("Status: `built` = items exist (T9-03/04/05); `build` = this ticket builds it; `mixed` = split by part; `fold_pending` = destination is a facet of an existing pack but the facet is not rendered yet (no recipe line, no licence row or no bridge), so the records are not referenced; `excl` = excluded with the reason given.\n")
L.append("## Order of work in this ticket\n")
L.append("| # | group / part | records | stored bytes | type | anchor | bridge | decision |\n|---|---|---:|---:|---|---|---|---|")
z = {r[0]: r for r in rows}
L.append(f"| 1 | zinc20-2d | {f(z['zinc20-2d'][3])} (1,930,310,026 per copy: `.smi` and `.txt`) | {gb(z['zinc20-2d'][4])} GB (both copies) | B-cpd | InChIKey (full) from the `.txt` copy; ZINC id kept | none (无; by file name); overlap with PubChem measured by full InChIKey | **build** (batches by tranche; timed sample first). Items only for InChIKeys not in the PubChem pack; others recorded as alias of the PubChem item |")
L.append(f"| 2 | pmc-oa-xml-txt-partial (txt articles part) | 318,669 (about 51,800 whole-article txt records) | {gb(z['pmc-oa-xml-txt-partial'][4])} GB | A | PMCID | incomplete | **decide after a measured pass**: build the txt records that are one whole article per record by the A-doc recipe; xml/json fragments stay `out_of_recipe` with reason |")
L.append("| 3 | nas4-supplemental: UTR MPRA tables (3 csv.gz) | 532,581 | small | C | sequence id | none | **exclude**: UTR library measurement csv files (file names egfp_unmod / varying_length / designed_library; contents not read), no entity anchor, no bridge; reason written, not rendered |")
L.append("| 4 | nas4-supplemental: frozen small-file batch | 637,187 (95 members) | small | X | - | - | **exclude per member group**: JASPAR2026 SQL dump 389,418 (TF motif DB, candidate gene-pack facet, not an item), DeepSTARR zenodo 9 members 163,748 (member names show Val and Test fasta/activity: protected eval data; other members not opened), azimuth repo and model pickles 78,636 (code/models), small Rfam/SILVA/RNAcentral files 5,352 (not opened), README 33 (documentation) |")
L.append("| 5 | nas4-supplemental: 2 version/readme files | 2 | tiny | X | - | - | **exclude**: ENSEMBL_VERSION / README text |")
L.append("| 6 | zinc20-3d | 1,108,458,842 (v3 catalog: 810,395,542 in 7,270 units, 298,063,298 flagged alias) | 370.4 GB (v3) | C | ZINC id | none | **exclude for tonight, reason `out_of_recipe`**: facet of zinc items, but no 3D line format exists and conformer SDF bodies would be about the size of the source; revisit with a 3D facet recipe |")
L.append("| 7 | other fold_pending groups with no bridge (lbdd, jglaser, open-alphaseq, protein-epistasis, pcqm4mv2, MoleculeNet) | see table | see table | C | see table | none/hold | **not built here**: they are facets of packs that are built; a facet patch needs a line format and licence rows per source; reasons in the table. lbdd is the one worth a key overlap check after ZINC (InChIKey) |")
L.append("\nNot mine (parallel tickets, listed so the 53-group list is complete): nas4 rnacentral/silva/ensembl/rfam/encode (T9-07 gene pack), wwpdb-mmcif and structure folds (T9-08).\n")
L.append("## All 53 groups, ordered by uncovered records then bytes\n")
L.append("| group | type | anchor | L1 records | stored bytes (GB) | basis | status | built by | uncovered records | decision | reason / note |\n|---|---|---|---:|---:|---|---|---|---:|---|---|")
for r in rows:
    L.append(f"| {r[0]} | {r[1]} | {r[2][:60]} | {f(r[3])} | {gb(r[4])} | {r[5]} | {r[6]} | {r[7]} | {f(r[8])} | {r[9]} | {r[10]} |")
tot = sum(r[3] for r in rows)
L.append(f"\nSum of L1 records over the 53 rows: {f(tot)} (T9-01 denominator 75,613,866,371, difference {75613866371-tot}).\n")
L.append("## Parts of the inventory that had no stated exclusion reason (now closed)\n")
L.append("T9-01 gave a reason for every part except these; each now has one (member lists read from the frozen batch manifest, 95 members, all status PASS):\n")
L.append("- nas4 `(default)` 532,582: `rnagenesis-utr-*` 3 csv.gz (326,033 + 106,530 + 100,017 rows) and `ENSEMBL_VERSION`, `ENSEMBL_FTP_README` (1 row each). UTR library measurement csv files (contents not read), no anchor: excluded.")
L.append("- nas4 `nonxdc|冻结` 637,187: JASPAR2026 3 members 389,418; deepstarr-zenodo-5502060 9 members 163,748; azimuth 69 members 78,636; rfam-15.1 6 members 5,132; silva-138.1 4 members 164; rnacentral-27.0 3 members 56; HUMAN_DNA_RNA_README.md 33 (sum 637,187).")
L.append("- `source-88504af8f2ce` `(default)` fold 0 records: empty rule, nothing to place.")
L.append("- pmc-oa `todo` 318,669: see order item 2.")
L.append("- `.gpa` copy of GOA (560,383,847; GAF 560,570,801): excluded as a likely duplicate rendering; not byte-checked, stays so labelled.")
open(D + "group-list.md", "w").write("\n".join(L) + "\n")
