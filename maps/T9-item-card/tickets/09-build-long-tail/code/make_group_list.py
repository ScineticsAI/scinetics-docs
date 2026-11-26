"""Generate group-list.md/.csv: every L1 group (53), uncovered records/bytes, decision. Inputs: inventory.csv (T9-01), out/bytes_*.json (stat job t909-bytes), v3 catalog bytes."""
import csv, json, collections, sys
sys.path.insert(0, "/nas/nas8/users/wzc/envs/scinetics-data/lib/python3.11/site-packages")
import pyarrow.parquet as pq
H = "/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/"
inv = list(csv.DictReader(open(H + "01-coverage-inventory/inventory.csv")))
byt = {}
for i in (0, 1): byt.update(json.load(open(H + f"09-build-long-tail/out/bytes_{i}.json")))
t = pq.read_table("/nas/nas3/users/wzc/datasets/_catalog-v3-draft/units.parquet", columns=["dataset", "bytes"])
v3 = collections.Counter()
for d, b in zip(t["dataset"].to_pylist(), t["bytes"].to_pylist()): v3[d] += b or 0
recs = collections.Counter(); anchor = {}; typ = {}
for r in inv:
    recs[r["group"]] += int(r["records"]); anchor.setdefault(r["group"], r["anchor"]); typ.setdefault(r["group"], set()).add(r["type"])
# group -> (status, covered_by, covered_records, decision, reason)  status: built | fold_real | fold_pending | build | excl
# covered_records: records referenced by an existing item (None = not counted at group level)
G = {}
def g(name, status, by, cov, dec, reason): G[name] = (status, by, cov, dec, reason)
for n in ["pubmed", "pes2o-v3", "finefineweb", "fineweb-edu-sample-10bt", "pmc-common-pile", "moltextnet", "source-ccf889fe6089", "uspto-rxn-interleaved", "biorxiv-abstracts-api-partial", "biorxiv-europe-pmc"]:
    g(n, "built", "T9-03 a-20261111-r1", None, "done", "text items by L1 reference; overall ledger 91.4998% referenced, exclusions listed in T9-03")
g("uniprot-swiss-prot", "built", "T9-04 prot-pack-s20261111", None, "done", "all 575,748 entries have an item")
g("uniprot-trembl", "built", "T9-04 prot-pack-s20261111", None, "done", "149,430,635 entries have an item")
g("uniref50", "excl", "T9-04 (representative flag)", None, "excl", "no own items: UniRef50 representatives are a compression flag on prot-pack items (34,327,824 measured); no member list exists, so cluster items cannot be built")
g("pubchem-2d-sdf", "built", "T9-05 t9-05-cpd-20261111", None, "done", "124,637,872 items; 570,710 duplicate-CID rows, 3 without InChIKey, 26,331 held by protected-molecule patch without body")
g("zinc20-2d", "build", "T9-09 (this ticket)", 0, "build", "own items; .txt copy carries InChIKey/MW/logP so it is the canonical copy; .smi is the subset copy (pair check to be measured)")
g("pmc-oa-xml-txt-partial", "build", "T9-09 (this ticket)", 0, "decide", "out_of_recipe in T9-03; about 51,800 txt records are whole articles (T9-03 sample n=300): candidate A items by the A-doc recipe")
g("wwpdb-mmcif", "build", "T9-08 (parallel)", 0, "other ticket", "PDB-entry pack")
g("nas4-supplemental", "mixed", "T9-07 (parallel) for rnacentral/silva/gtf/fasta/rfam/encode; T9-09 for the rest", 0, "split", "see part rows below")
for n, why in [
 ("pubchem-cid", "fold into cpd-pack: CID literature realised in T9-05 (6,095,357 PMID facets); the other CID tables (Date/Title/…) duplicate 2D SDF fields or have no recipe line"),
 ("pubchem-3d", "3D facet: no 3D line format in cpd-pack; conformer coordinates are bulky; .gz and plain files do not pair (counts differ by 1,740,088)"),
 ("pubchem-monthly-sdf", "monthly update overlap with full 2D by CID not checked; 159,264 records"),
 ("pubchem-description-text", "text facet of cpd-pack: annotation rows; no recipe line (literature facet lists PMID only)"),
 ("pubchemqc-jcim2017-b3lyp", "crossref facets realised in T9-05 (PubChemQC/SPICE 1,898,004); property rows themselves not rendered"),
 ("source-995e05b92c35", "SPICE: crossref facets realised in T9-05 where a CID candidate exists"),
 ("bindingdb", "activity facets realised in T9-05 (1,556,718 facets); about 1M rows with stereo-layer mismatch held out by desk decision"),
 ("stitch", "protein_link facets realised in T9-05 (892,266 of 5,612,460 candidates); the 7.02B link rows have no both-end bridge except the direct unique-endpoint paths"),
 ("w1-nonprotein", "ChEMBL/ChEBI/COCONUT/Rhea/BioAssay rows: only Rhea reaction (73,890 facets) and the ChEBI→CID bridge used in T9-05; the rest has no cpd-pack recipe line"),
 ("source-42887feb0c12", "MoleculeNet benchmark tables: protected status unchecked before rendering"),
 ("pcqm4mv2", "HOLD_NO_EXPLICIT_XYZ_INDEX_TO_CID_MAPPING: no CID/InChIKey for the molecules"),
 ("lbdd", "molecule sets (MOSES etc.), no InChIKey column read yet; mostly subsets of ZINC/PubChem"),
 ("jglaser-binding-affinity", "affinity rows keyed by sequence hash + SMILES; no bridge"),
 ("open-alphaseq", "yeast-display affinity rows keyed by sequence hash; no bridge"),
 ("protein-epistasis", "mutant stability rows; ProteinGym-like protection would apply; no bridge"),
 ("source-0975d15c28a0", "Pfam: domain facets not rendered in T9-04 (bridge-sourced facets had no licence row and no line format)"),
 ("source-1b5a15586ce7", "InterPro: same as Pfam"),
 ("source-545bc49813eb", "GO/GOA: same; GPA copy (560,383,847) excluded to avoid double rendering, not byte-checked"),
 ("source-10e11a844d41", "BioGRID: interaction facets not rendered in T9-04"),
 ("source-1fd0ec1af2eb", "IntAct: same"),
 ("source-d5915ab673d7", "Reactome: same"),
 ("source-88504af8f2ce", "vocabulary files for annotation text; not rendered in T9-04"),
 ("proteina-training-index", "AFDB cluster-rep sequences / membership tables: structure-source facet, not rendered"),
 ("biolip3", "ligand-binding facets: not rendered in T9-04/05 (no line format)"),
 ("pdbbind", "affinity index rows: fold into protein/compound packs, not rendered; PDB-code bridge incomplete"),
 ("ppiref", "interface structure files: fold into structure pack (T9-08 decides)"),
 ("source-3361f6950cf1", "PLINDER: annotation indices fold into structure/protein/compound packs, not rendered; 1.2B rows of sampling splits/similarity graphs are evaluation machinery"),
 ("zinc20-3d", "3D facet of zinc items: no 3D line format; see decision below")]:
    g(n, "fold_pending", "-", 0, "excl-or-later", why)
for n, why in [
 ("bern2", "BERN2 normalisation dictionaries (SQLite, scoring text): bridge resources, not training text"),
 ("crossdocked2020-v1-3", "docking-pose files and gnina lines are generated geometry; ligand SDF rows (48.8M) fold into the compound pack by InChIKey in principle, not built"),
 ("crossdocked2020-v1-3--ppiref", "gnina atom fragments of docked poses (generated geometry)"),
 ("source-541cbb704438", "ProteinGym: protected evaluation data, never rendered (Contract)"),
 ("rna-ensembles", "DMS-MaP mutation-profile reads, bridge to PDB missing"),
 ("source-2057c99a8d47", "SFT-format tables derived from other sources (phase 2), out of T9 scope"),
 ("biorxiv-europepmc-benchmark-probe", "benchmark probe set, not training text")]:
    g(n, "excl", "-", 0, "excl", why)
rows = []
tot_unc = 0
for grp, n in recs.items():
    st, by, cov, dec, why = G[grp]
    b = v3[grp] if v3.get(grp) else byt[grp]["bytes"]
    note = "v3 catalog bytes" if v3.get(grp) else f"v2 dirs present {byt[grp]['exist']}/{byt[grp]['outputs']}"
    if st == "built": unc = 0
    elif st in ("build", "mixed"): unc = n
    else: unc = n
    rows.append((grp, "/".join(sorted(typ[grp])), anchor[grp], n, b, note, st, by, unc, dec, why))
open("/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/09-build-long-tail/out/group_rows.json", "w").write(json.dumps(rows))
print(len(rows), sum(r[3] for r in rows))
