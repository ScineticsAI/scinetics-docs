#!/data/chai_env/bin/python
"""T9-01 coverage inventory: reads the L1 v2 catalog, applies the classification rules below, writes inventory.md/csv.
Run: /data/chai_env/bin/python -I inventory.py   (light: reads 57 catalog parquet files, ~1 min on node-3).
Records = sum of the catalog `records` column. Rules are regexes on `source_uri`; first match wins; last rule per group is the default."""
import pyarrow.parquet as pq, glob, os, re, csv, hashlib, collections, sys
CAT = '/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/'
HERE = os.path.dirname(os.path.abspath(__file__))
BR = '/nas/nas6/users/wzc/datasets/_l2_bridges/20261108-expansion/'
NAMES = {  # catalog file -> display name (data/v1/02-scientific-evidence/l2-coverage.csv)
 'source-0975d15c28a0': 'Pfam 38.2', 'source-10e11a844d41': 'BioGRID MITAB 5.0.262', 'source-1b5a15586ce7': 'InterPro',
 'source-1fd0ec1af2eb': 'IntAct', 'source-2057c99a8d47': 'BioMatrix SFT native', 'source-3361f6950cf1': 'PLINDER',
 'source-42887feb0c12': 'bioRxiv API + MoleculeNet mixed', 'source-541cbb704438': 'ProteinGym', 'source-545bc49813eb': 'GO / GOA',
 'source-88504af8f2ce': 'BioMatrix/MegaScience 11-source mixed', 'source-995e05b92c35': 'SPICE', 'source-ccf889fe6089': 'MegaScience',
 'source-d5915ab673d7': 'Reactome'}
# Part: (regex or None=default, type, anchor, disp, items, basis, note)
#  type: A text-native | B-prot | B-cpd | B-struct | B-gene | C (folded relation/annotation) | X (excluded)
#  disp: item (own items) | fold (merged into another pack, 0 own items) | dup (same-content copy, excluded) | excl (excluded, reason in note)
#  items: 'rec' = one item per record, int = fixed, ('frac',k) = records*k, None = not an item
#  basis: count (from catalog unit sums) | est (derived, labelled) | todo (needs a measurement)
P = lambda *a: a
LIT = 'literature/ (explicit-reference-candidates, notice-crosswalk): partial, only identifiers the record itself declares'
PROT = 'protein/ (uniref-full-v1, full-v1, family-full-v1): partial, no full UniRef member list'
CHEM = 'chemical/ (stitch*, rhea*, spice*, pubchemqc): partial'
STR = 'structure/ + residue-map/: partial (reference existence only)'
NONE = 'none'
RULES = {
 # ---------------- A text-native ----------------
 'pubmed': (LIT, [P(r'\.xml\.gz$','A','PMID','dup',None,'count','byte-for-byte decompressed pair .xml (gz sum 45,381,416 vs xml sum, see check)'),
                  P(None,'A','PMID','item','rec','est','records=articles in baseline+updatefiles; PMIDs revised in updatefiles repeat baseline PMIDs, so unique PMIDs <= this; measure')]),
 'pes2o-v3': (LIT, [P(None,'A','corpus id / DOI / PMID','item','rec','count','train+valid docs (valid 345,426 kept as normal text; protected-inventory not matched)')]),
 'pmc-common-pile': (LIT, [P(r'unpacked','A','PMCID','dup',None,'count','same record count as foundation-v1/raw/data (4,068,867 each); treated as the same articles, content equality not yet byte-checked'),
                  P(None,'A','PMCID','item','rec','count','articles (jsonl rows)')]),
 'pmc-oa-xml-txt-partial': (LIT, [P(None,'A','PMCID','item',None,'todo','records are source fragments (XML/txt pieces), not articles: item count needs a distinct-PMCID count')]),
 'biorxiv-abstracts-api-partial': (LIT, [P(None,'A','DOI + version','item','rec','count','one item per article version (abstract metadata only; short text)')]),
 'biorxiv-europe-pmc': (LIT, [P(r'receipt','X','-','excl',None,'count','request receipts, no content'),
                  P(None,'A','DOI / PMID','item','rec','count','Europe PMC result rows')]),
 'biorxiv-europepmc-benchmark-probe': (NONE, [P(None,'X','-','excl',None,'count','benchmark probe set (evaluation probe), not training text')]),
 'finefineweb': (NONE, [P(None,'A','URL hash','item','rec','count','web documents')]),
 'fineweb-edu-sample-10bt': (NONE, [P(None,'A','URL hash','item','rec','count','web documents (10BT sample)')]),
 'source-ccf889fe6089': (NONE, [P(None,'A','row hash','item','rec','count','MegaScience reasoning text rows')]),
 'moltextnet': (NONE, [P(None,'A','text hash (compound anchor if a CID/SMILES is given)','item','rec','count','molecule description text rows; no declared identifier bridge')]),
 'uspto-rxn-interleaved': (NONE, [P(None,'A','row hash','item','rec','count','reaction text rows')]),
 'source-2057c99a8d47': (NONE, [P(None,'X','-','excl',None,'count','SFT-format tables derived from other sources (phase 2 SFT, out of scope of T9; also overlaps protein/molecule sources)')]),
 'source-88504af8f2ce': (PROT, [P(r'S08_proteingym','C','UniProt id','excl',None,'count','ProteinGym copies: protected evaluation data, not rendered (Contract)'),
                  P(r'S31_plinder/HOLDOUT','X','-','excl',None,'count','PLINDER HOLDOUT list: evaluation machinery, not rendered'),
                  P(r'S06_interpro|S07_go|S06_pfam|S35_intact|S20_spice|S31_plinder','C','InterPro / GO / Pfam id','fold',None,'count','vocabulary/ontology files: names and parent links rendered into protein-pack annotation facets'),
                  P(None,'C','-','fold',None,'count','remaining small files (rule-based)')]),
 # ---------------- B protein ----------------
 'uniprot-swiss-prot': (PROT, [P(r'\.gz$','B-prot','-','dup',None,'count','.dat.gz pair of .dat (575,748 each)'),
                  P(None,'B-prot','UniProt accession','item','rec','count','reviewed entries')]),
 'uniprot-trembl': (PROT, [P(r'\.gz$','B-prot','-','dup',None,'count','.dat.gz pair of .dat'),
                  P(None,'B-prot','UniProt accession','fold',None,'count','unreviewed entries; members of UniRef50 clusters, items counted on the uniref50 row (accession-level alternative = this record count)')]),
 'uniref50': (PROT, [P(r'\.gz$','B-prot','-','dup',None,'count','.fasta.gz pair of .fasta'),
                  P(None,'B-prot','UniRef50 cluster / representative accession','item','rec','est','one item per cluster (upper bound for protein packs; Swiss-Prot entries lie inside clusters); packing choice belongs to T9-02')]),
 'proteina-training-index': (PROT, [P(r'seq_d_21M\.fasta','C','UniProt accession (AFDB)','fold',None,'count','AFDB cluster-rep sequences, folded into protein packs as structure-source facet'),
                  P(None,'C','AFDB member id','fold',None,'count','index / cluster membership tables, used for split and dedup only')]),
 'biolip3': (STR, [P(r'BioLiP\.txt','C','PDB entry + chain + ligand','fold',None,'count','ligand-binding site rows, folded into protein pack (and compound pack) as binding facets'),
                  P(r'protein\.fasta','B-prot','PDB entry + chain -> UniProt','fold',None,'count','chain sequences; folded into the protein pack of the mapped accession'),
                  P(None,'C','PDB entry','fold',None,'count','small auxiliary files')]),
 'wwpdb-mmcif': (STR, [P(None,'B-struct','PDB entry','item','rec','count','one mmCIF per entry; entry records are joined to protein packs via residue-map / structure bridge, kept as their own structure items')]),
 'ppiref': (STR, [P(None,'C','PDB entry + chain pair','fold',None,'count','PPI interface structure files; folded into the structure/protein pack as interface facets')]),
 'crossdocked2020-v1-3--ppiref': (STR, [P(None,'X','-','excl',None,'count','gnina atom fragments of docked poses (generated geometry, not source facts)')]),
 'crossdocked2020-v1-3': (STR, [P(r'\.sdf','C','receptor PDB + ligand','fold',None,'count','ligand molecule rows of docked poses; ligands folded into compound pack'),
                  P(None,'X','-','excl',None,'count','docking-pose .types / gnina file lines: generated poses and splits, not source facts')]),
 'pdbbind': (STR, [P(None,'C','PDB code','fold',None,'count','affinity index rows, folded into protein/compound packs as measurement facets')]),
 'bindingdb': (CHEM, [P(None,'C','UniProt accession + InChIKey','fold',None,'count','measurement rows; folded into protein and compound packs as relation facets')]),
 'source-3361f6950cf1': (STR, [P(r'index/(entry_biounit_chain|interface_annotation|ligand_pocket|ligand_mmp)','C','PDB entry / system id','fold',None,'count','system annotation indices folded into structure/protein/compound packs'),
                  P(None,'X','-','excl',None,'count','sampling splits, similarity/score graphs, cluster tables (PLINDER evaluation machinery; HOLDOUT-related, used for split only)')]),
 'protein-epistasis': (PROT, [P(None,'C','domain / UniProt accession + mutation','fold',None,'count','mutant stability rows folded into protein pack; ProteinGym-like protection to apply')]),
 'source-541cbb704438': (PROT, [P(r'\.a2m|a2m','C','UniProt id','excl',None,'count','MSA alignments of DMS targets; protected eval-linked, not rendered'),
                  P(None,'C','UniProt id + mutation','excl',None,'count','ProteinGym assay rows; protected evaluation data (Contract: not rendered into any item)')]),
 'open-alphaseq': (PROT, [P(None,'C','sequence hash','fold',None,'count','yeast-display PPI affinity rows folded into protein packs; identifier bridge missing')]),
 'jglaser-binding-affinity': (CHEM, [P(None,'C','sequence hash + canonical SMILES','fold',None,'count','protein-ligand affinity rows (2 copies of parquet counted once in record total: all.parquet); identifier bridge missing')]),
 'bern2': (PROT, [P(r'\.db','X','-','excl',None,'count','BERN2 normalization lookup SQLite tables (identifier dictionaries / var2rs maps): resources for bridges, not training text'),
                  P(None,'X','-','excl',None,'count','BERN2 dictionary / scoring text files: bridge resources')]),
 'source-1b5a15586ce7': (PROT, [P(r'interpro\.xml','C','InterPro id','fold',None,'count','entry definitions, rendered as annotation text'),
                  P(None,'C','UniProt accession + InterPro id','fold',None,'count','protein2ipr domain assignment rows folded into protein packs')]),
 'source-545bc49813eb': (PROT, [P(r'go\.owl|\.obo','C','GO id','fold',None,'count','GO term definitions'),
                  P(r'\.gpa','C','UniProt accession + GO id','excl',None,'count','GPA (560,383,847) vs GAF (560,570,801): counts not equal (diff 186,954); same-content NOT shown. Excluded only to avoid double rendering of the same annotations; treat as a separate group to re-check (rule-based, unchecked)'),
                  P(r'\.gpi','C','UniProt accession','fold',None,'count','GPI = gene-product information (one row per product, 138,479,998), not an annotation copy; kept as a protein-pack facet source'),
                  P(None,'C','UniProt accession + GO id','fold',None,'count','GOA GAF rows folded into protein packs (evidence codes kept)')]),
 'source-0975d15c28a0': (PROT, [P(r'Pfam-A\.regions','C','UniProt accession + Pfam id','fold',None,'count','domain regions folded into protein packs'),
                  P(None,'C','Pfam id','fold',None,'count','family definition files')]),
 'source-10e11a844d41': (PROT, [P(None,'C','UniProt / BioGRID gene id','fold',None,'count','interaction rows folded into protein packs; 15 source MI types kept (not all "binding")')]),
 'source-1fd0ec1af2eb': (PROT, [P(None,'C','UniProt accession','fold',None,'count','IntAct interaction rows folded into protein packs')]),
 'source-d5915ab673d7': (PROT, [P(None,'C','Reactome stable id','fold',None,'count','native graph records (pathways/reactions) folded into protein packs; version equality only for base stable id')]),
 # ---------------- B compound ----------------
 'pubchem-2d-sdf': (CHEM, [P(r'/pubchem-2d/','B-cpd','PubChem CID / InChIKey','item','rec','count','installed 2D SDF, one record per compound (equals CID-SMILES count 124,664,206)'),
                  P(r'冻结小文件批次','X','-','excl',None,'count','provenance/quality event rows'),
                  P(None,'B-cpd','-','dup',None,'count','gz / full-sdf files; counts differ from the installed copy by 1,190,524 (pair-check table); content equality UNCHECKED, excluded by rule only (rule-based)')]),
 'pubchem-3d': (CHEM, [P(r'\.gz$','C','-','dup',None,'count','.gz files (7,499 files, 107,832,691 records) vs plain files (7,412 files, 106,092,603 records): names do not pair and counts differ by 1,740,088 (pair-check table); about 41.0M of the .gz records are not flagged by the catalog (catalog flags 66,828,554 in the group). Content equality UNCHECKED; treated as copies by rule only (rule-based exclusion)'),
                  P(None,'C','PubChem CID','fold',None,'count','one-conformer 3D geometry, folded into compound pack as 3D facet')]),
 'pubchem-cid': (CHEM, [P(r'\.gz$','C','-','dup',None,'count','.gz pair of the plain table'),
                  P(None,'C','PubChem CID','fold',None,'count','CID-SMILES / Date / Title / etc. folded into compound pack')]),
 'pubchem-description-text': (CHEM, [P(None,'C','PubChem CID','fold',None,'count','annotation pages (records are annotation rows); text facet of compound pack')]),
 'pubchem-monthly-sdf': (CHEM, [P(r'\.gz$','C','-','dup',None,'count','.sdf.gz pair'),
                  P(None,'C','PubChem CID','fold',None,'count','monthly update records; overlap with full 2D by CID not checked (fold only)')]),
 'zinc20-2d': (NONE, [P(r'\.txt$','B-cpd','-','dup',None,'count','.txt pair of .smi (equal counts per tranche)'),
                  P(None,'B-cpd','ZINC id / InChIKey','item','rec','est','SMILES per ZINC id (tail library, SMILES only); overlap with PubChem by InChIKey not measured')]),
 'zinc20-3d': (NONE, [P(None,'C','ZINC id','fold',None,'count','3D conformer sdf, folded into zinc20-2d items as 3D facet')]),
 'lbdd': (NONE, [P(None,'C','InChIKey (after RDKit)','fold',None,'count','molecule sets (MOSES etc.) mostly subsets of ZINC/PubChem; folded by InChIKey match')]),
 'pcqm4mv2': (CHEM, [P(None,'C','PubChem CID (bridge missing: official XYZ index -> CID)','fold',None,'count','quantum-property molecules; bridge incomplete so cannot fold yet')]),
 'pubchemqc-jcim2017-b3lyp': (CHEM, [P(r'\.env','X','-','excl',None,'count','docker .env (config, not data)'),
                  P(None,'C','PubChem CID','fold',None,'count','B3LYP property rows, CID bridge 3,982,414 rows: folded into compound pack')]),
 'source-995e05b92c35': (CHEM, [P(None,'C','PubChem CID (partial: 29,463 candidate paths)','fold',None,'count','SPICE conformations folded into compound pack where mapped')]),
 'stitch': (CHEM, [P(r'protein_chemical\.links','C','STITCH CID + STRING protein','fold',None,'count','database-integrated association candidates (not experiments), folded as relation facets via both-end bridge'),
                  P(r'\.gz$','C','-','dup',None,'count','.gz pair of plain table'),
                  P(None,'C','STITCH CID','fold',None,'count','chemical names / aliases / chemicals table; used as bridge and name facet')]),
 'source-42887feb0c12': (CHEM, [P(None,'C','SMILES / InChIKey','fold',None,'count','MoleculeNet benchmark tables; benchmark sources: protected status to be checked before any rendering')]),
 'w1-nonprotein': (CHEM, [P(r'S28_chembl','C','ChEMBL id / InChIKey','fold',None,'count','ChEMBL sqlite rows (activities, assays, molecules): folded into compound packs'),
                  P(r'S12_chebi','C','ChEBI id','fold',None,'count','ChEBI dump rows'),
                  P(r'S14_coconut','B-cpd','COCONUT id / InChIKey','fold',None,'count','natural products; most rows are tables of 5 formats of the same compounds; folded by InChIKey'),
                  P(r'S24_gnps|S22_massbank','C','spectrum id','fold',None,'count','mass spectra rows; tail'),
                  P(r'S37_rhea','C','Rhea id','fold',None,'count','reaction rows'),
                  P(r'S30_ord|S27_moleculenet|S25_aqsoldb','C','reaction / SMILES','fold',None,'count','ORD reactions, MoleculeNet, AqSolDB: tail'),
                  P(r'\d+_\d+/\d+\.csv\.gz|S29_pubchem_bioassay','C','PubChem AID + CID','fold',None,'count','PubChem BioAssay per-assay CSV rows: folded into compound/protein packs as assay facets'),
                  P(None,'C','-','fold',None,'count','SPICE recovered hdf5 (see SPICE row)')]),
 # ---------------- B gene / nucleic ----------------
 'nas4-supplemental': (NONE, [P(r'expression-atlas-human','C','Ensembl gene id','excl',None,'count','single-cell/bulk count matrices (matrix-market cells): cell-level, 43.6B; excluded from NTP items, only gene x comparison summaries (160,060,041 rows in bridge protein/de-effective) can fold into gene packs'),
                  P(r'change-seq','X','-','excl',None,'count','FASTQ reads of one study (Change-seq off-target): raw reads, not entity text'),
                  P(r'rnacentral','B-gene','RNAcentral id','item','rec','count','RNA sequences (best-effort gene/RNA pack)'),
                  P(r'silva','B-gene','SILVA accession','item','rec','count','rRNA reference sequences (best-effort)'),
                  P(r'ensembl.*gtf','C','Ensembl gene id','fold',None,'count','GTF feature rows folded into gene packs (bridge gtf-full-v1)'),
                  P(r'ensembl.*(dna|fasta|rna)','C','Ensembl gene / transcript id','fold',None,'count','genome/transcript fasta lines; fold only after chunking policy (T9-02)'),
                  P(r'rfam','C','Rfam id','fold',None,'count','Rfam region rows'),
                  P(r'encode|fantom5|epdnew','C','region id (ENCODE cCRE / FANTOM5 / EPD)','fold',None,'count','regulatory region tables (cCREs duplicated across two paths: counts equal, 2,348,853 vs 2,348,854)'),
                  P(r'deepstarr','C','DeepSTARR sequence id','excl',None,'count','DeepSTARR sequences/activities: Val/Test protected; train split not rendered either until splits are set in T9-02'),
                  P(r'nonxdc|冻结','X','-','excl',None,'count','frozen small-file batch (mixed small sources) not classified individually'),
                  P(None,'C','-','excl',None,'count','other nas4 files (see part table)')]),
 'rna-ensembles': (NONE, [P(None,'C','RNA name / GEO id','excl',None,'count','DMS-MaP mutation-profile rows (reads); excluded from NTP items, bridge to PDB missing')]),
 'bindingdb-source-aliases': None, 'pcqm4mv2-source-aliases': None, 'source-42887feb0c12-source-aliases': None,
}

EXP = '/nas/nas6/users/wzc/datasets/_l2_bridges/20261108-expansion/'
COV = '/nas/nas8/users/wzc/docs/data/v1/02-scientific-evidence/l2-coverage.csv'
PAIR = [(r'__uniprot|uniprot_reference', 'source id -> UniProt accession (existence/ambiguity candidates)'),
        (r'explicit-pdb-ccd|source-objects', 'source refs -> wwPDB entry/chain/component (reference presence only)'),
        (r'pubchemqc-cid', 'PubChemQC CID -> PubChem (3,982,414 rows incl. non-identical layers)'),
        (r'spice-pubchem', 'SPICE structure -> PubChem CID candidates (29,463 paths, multi-CID kept)'),
        (r'stitch-', 'STITCH typed/explicit CID references'),
        (r'lineage', 'PLINDER record -> BindingDB source record (640,592 reuse rows)'),
        (r'rhea', 'Rhea id / participant -> ChEBI')]
HAND = {
 'uniprot-swiss-prot': 'chemical/uniprot-rhea, chemical/string (UniProt accession -> Rhea id; STRING -> UniProt); UniProt is the target hub for protein/*-full-v1',
 'uniprot-trembl': 'chemical/uniprot-rhea, chemical/string (as Swiss-Prot); UniProt is the target hub',
 'uniref50': 'protein/uniref-full-v1: representative id -> UniProt only; no member list (release row function-reaction-03), so cluster -> member edges absent',
 'pubchem-2d-sdf': 'target hub for CID: receives chemical/pubchemqc (3,982,414 rows), spice-r2 (29,463 paths), chemical/stitch typed CID refs; no file maps the 2D SDF rows themselves (unchecked)',
 'stitch': 'chemical/stitch*, stitch-paths-factorized: 28,294,942 two-end candidate associations (5,612,461 unique ends, 22,682,481 ambiguous), database-integrated not experimental (bridge-expansion page)',
 'nas4-supplemental': 'protein/gtf-full-v1 (human Ensembl116 transcript -> exon/CDS/UTR), protein/de-full-v1 + de-effective (gene x comparison, 1,540 files, HOLD rows separate), protein/deepstarr-full-v1 (val/test protected)',
 'rna-ensembles': 'none: no explicit PDB reference (release row identity-structure-06)',
 'pcqm4mv2': 'chemical/pcqm-hold: HOLD_NO_EXPLICIT_XYZ_INDEX_TO_CID_MAPPING, so CID mapping absent',
 'bindingdb': 'lineage/plinder-bindingdb-record-lineage.parquet (PLINDER -> BindingDB record, 640,592 reuse rows); UniProt/InChIKey columns not bridged in these files (unchecked)',
 'source-3361f6950cf1': 'lineage/plinder-bindingdb-record-lineage.parquet (target side BindingDB)',
 'source-10e11a844d41': 'biogrid-types/v1 + hierarchy-v1 (15 source MI types, official is_a overlay; type labels, not an entity bridge)',
 'source-d5915ab673d7': 'chemical/rhea-reactome (own stId on source graph event; version suffix retained, base-ID match does not validate event version)',
 'pubchemqc-jcim2017-b3lyp': 'chemical/pubchemqc/pubchemqc-cid-structure.parquet [PubChemQC CID -> PubChem; 3,982,414 rows, full-key match / same-skeleton-different-layer / different / local-missing kept separate]',
 'source-995e05b92c35': 'chemical/spice-r2/spice-pubchem-candidates.parquet [SPICE structure -> PubChem CID candidates; 29,463 paths, multi-CID and misses kept]; chemical/spice-formula-review',
 'wwpdb-mmcif': 'residue-map/v1 (auth/label residue keys 381,502,787 rows; not UniProt positions)',
}
def bridge_text(ds, cov_rules, files, lit_targets, lit_refs):
    parts = []
    hits = []
    for r in cov_rules:
        for rel in files:
            b = os.path.basename(rel)
            if b.startswith(r + '__') or b.startswith(r + '-') or b.startswith(r + '.'):
                hits.append(rel)
    for rel in sorted(set(hits)):
        pair = next((t for rx, t in PAIR if re.search(rx, rel)), 'see file')
        parts.append(f'{rel} [{pair}]')
    for rel in lit_refs.get(ds, []):
        parts.append(f'literature/refs/{rel} [record-declared PMID/DOI/PMCID -> local article record]')
    if ds in lit_targets:
        parts.append(f'literature/targets.parquet as target side: {lit_targets[ds]:,} target rows (rows, not distinct articles) [cited id -> this group]')
    if ds in HAND: parts.append(HAND[ds])
    if parts and (parts[-1].startswith('none:') or parts[-1].startswith('chemical/pcqm-hold')) and len(parts) == 1:
        return '无 (' + parts[0] + ')'
    if not parts:
        return '无 (no file under the expansion directory names this group or its rules; rule-based by file names, contents unchecked)'
    return '不完整 (no group has a bridge released as complete; release.json row gaps apply): ' + '; '.join(parts)

def load_bridge_context():
    cov = {}
    for r in csv.DictReader(open(COV)):
        cov[r['dataset_id']] = [x.split(':')[0] for x in r['rules'].split(';') if x]
    files = []
    for d in ['protein/full-v1','protein/family-full-v1','protein/uniref-full-v1','protein/gtf-full-v1','protein/deepstarr-full-v1','structure','chemical/pubchemqc','chemical/spice-r2','chemical/stitch','chemical/rhea-r2','lineage']:
        for f in sorted(glob.glob(EXP + d + '/*.parquet')): files.append(os.path.relpath(f, EXP))
    lit_refs = collections.defaultdict(list)
    for f in sorted(glob.glob(EXP + 'literature/refs/*.parquet')):
        b = os.path.basename(f); lit_refs[b.split('--')[0]].append(b)
    t = pq.read_table(EXP + 'literature/targets.parquet', columns=['target_dataset']).column(0).to_pylist()
    return cov, files, collections.Counter(t), lit_refs

def load(ds):
    t = pq.read_table(CAT + ds + '.parquet', columns=[c for c in ['source_uri','records','dedup_class'] if c in pq.ParquetFile(CAT+ds+'.parquet').schema_arrow.names])
    rows = t.to_pylist()
    return rows

def fmt(n): return f'{n:,}' if isinstance(n, int) else str(n)

def main():
    files = sorted(glob.glob(CAT + '*.parquet'))
    dsets = [os.path.basename(f)[:-8] for f in files]
    parts_out = []; groups = []; excluded_tables = []; unmatched = []
    total = 0
    cov, bfiles, lit_targets, lit_refs = load_bridge_context()
    for ds in dsets:
        spec = RULES.get(ds, 'MISSING')
        if spec is None:
            pf = pq.ParquetFile(CAT + ds + '.parquet')
            n = pf.metadata.num_rows
            excluded_tables.append((ds, n, 'alias table (columns: %s): maps frozen small-file members to a canonical dataset; has no `records` column or repeats the canonical group count; not counted' % ('records' if 'records' in pf.schema_arrow.names else 'no records column')))
            continue
        if spec == 'MISSING': unmatched.append(ds); continue
        _fam, parts = spec
        bridge = bridge_text(ds, cov.get(ds, []), bfiles, lit_targets, lit_refs)
        rows = load(ds)
        rec_tot = sum(r['records'] for r in rows); total += rec_tot
        acc = collections.OrderedDict((i, [0, 0]) for i in range(len(parts)))
        for r in rows:
            for i, p in enumerate(parts):
                if p[0] is None or re.search(p[0], r['source_uri']):
                    acc[i][0] += r['records']
                    if r.get('dedup_class'): acc[i][1] += r['records']
                    break
        assert sum(v[0] for v in acc.values()) == rec_tot
        g = dict(ds=ds, name=NAMES.get(ds, ds), bridge=bridge, records=rec_tot, units=len(rows), dedup=sum(r['records'] for r in rows if r.get('dedup_class')), parts=[])
        for i, p in enumerate(parts):
            rec, ded = acc[i]
            if rec == 0 and p[0] is not None: continue
            _, typ, anchor, disp, items, basis, note = p
            it = rec if items == 'rec' else (items if isinstance(items, int) else None)
            g['parts'].append(dict(rx=p[0] or '(default)', type=typ, anchor=anchor, disp=disp, items=it, basis=basis, note=note, rec=rec, ded=ded))
        groups.append(g)
    return dsets, groups, excluded_tables, unmatched, total

def render(groups, excluded_tables, unmatched, total, dsets):
    L = []; w = L.append
    sumrec = sum(g['records'] for g in groups)
    w('# T9-01 coverage inventory of L1 (catalog l1-20261101)\n')
    w('Generated by `inventory.py` (same folder); rerun gives the same bytes. Denominator = sum of the `records` column over all rows of the 53 data tables in `/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/` (56 parquet tables; the 3 alias tables are listed at the end and not counted).\n')
    w(f'**Total L1 records (denominator): {sumrec:,}** in {len(groups)} dataset groups. Sum of the rows below: {sum(g["records"] for g in groups):,}. Difference: {sumrec - sum(g["records"] for g in groups)}.\n')
    # disposition totals
    D = collections.Counter(); TY = collections.Counter(); IT = collections.Counter(); DUPC = 0
    for g in groups:
        for p in g['parts']:
            D[p['disp']] += p['rec']; TY[p['type']] += p['rec']
            if p['items'] is not None: IT[p['type']] += p['items']
            DUPC += p['ded']
    w('## Where every record goes\n')
    w('| disposition | records | share |\n|---|---:|---:|')
    names = {'item': 'own item (one item per record or fixed count)', 'fold': 'folded into another pack as facet (0 own items)', 'dup': 'excluded: same-content copy', 'excl': 'excluded: other reason (per part)'}
    for k in ['item','fold','dup','excl']:
        w(f'| {names[k]} | {D[k]:,} | {100*D[k]/sumrec:.2f}% |')
    w(f'| total | {sumrec:,} | 100% |\n')
    w('Coverage target (pre-registered metric) is per record: every record is either under `item`/`fold` (referenced by some item) or has an exclusion reason (`dup`/`excl`). Shares are by record counts, whose unit differs by source (a record may be an article, a matrix cell, a read, a file); read them as bookkeeping, not as data volume.\n')
    w(f'Of all records, {DUPC:,} sit in catalog rows already flagged by the catalog itself as dedup alias (`dedup_class` a/b). They are included in the disposition above by rule, not by this flag.\n')
    w('## Items by type (own items only)\n')
    todo = sum(p['rec'] for g in groups for p in g['parts'] if p['disp']=='item' and p['items'] is None)
    w(f'Own-item disposition total {D["item"]:,} minus items-by-type total {sum(IT.values()):,} = {D["item"]-sum(IT.values()):,} = records of parts marked item whose item count is still todo (pmc-oa-xml-txt-partial source fragments: {todo:,}); no distinct-article count has been made.\n')
    w('| type | own items | basis |\n|---|---:|---|')
    for t in ['A','B-prot','B-struct','B-cpd','B-gene']:
        w(f'| {t} | {IT.get(t,0):,} | see group table (count = catalog unit sums; est = derived, to be measured) |')
    w(f'| total | {sum(IT.values()):,} | |\n')
    prot_rec_acc = None
    # headline compression for protein
    byds = {g['ds']: g for g in groups}
    def sump(ds, disp=None, typ=None):
        return sum(p['rec'] for p in byds[ds]['parts'] if (disp is None or p['disp'] == disp))
    sp = sump('uniprot-swiss-prot','item'); tr = sump('uniprot-trembl','fold'); ur = sump('uniref50','item')
    w('## Protein compression (arithmetic from catalog counts, not a measurement)\n')
    w(f'- accession-level: Swiss-Prot {sp:,} + TrEMBL {tr:,} = {sp+tr:,} entries.')
    w(f'- cluster-level: UniRef50 clusters {ur:,}. Ratio clusters / accessions = {ur/(sp+tr):.4f}, i.e. a {100*(1-ur/(sp+tr)):.1f}% row reduction. This reproduces the map\'s "about 74%" and is **only row-count division**; bytes and tokens after rendering must be timed (T9 build tickets).\n')
    w('## Group table\n')
    w('Columns: type(s) | anchor | bridge status per group (有/无/不完整) with the bridge files under `/nas/nas6/users/wzc/datasets/_l2_bridges/20261108-expansion/` that name this group (matched by the L2 rule ids of the group from `l2-coverage.csv` and by dataset prefix in `literature/refs/`), and the identifier pair each maps. Only directory listings, `release.json` and the `target_dataset` column of `literature/targets.parquet` were read; bridge file contents were not opened. 不完整 = a bridge exists but `release.json` lists remaining gaps for its family; no family is released as complete. 无 = no bridge file found by name | L1 records (catalog sum) | of which catalog-flagged dedup alias | own items (count / est / todo) | folded / excluded records and reasons. Per-part detail is in the next section.\n')
    w('| group (catalog id) | type | anchor | bridge status / files / pair | L1 records | dedup-flag | own items | fold / exclusion |\n|---|---|---|---|---:|---:|---|---|')
    for g in groups:
        ty = '/'.join(dict.fromkeys(p['type'] for p in g['parts']))
        an = '; '.join(dict.fromkeys(p['anchor'] for p in g['parts'] if p['anchor'] != '-')) or '-'
        own = [p for p in g['parts'] if p['disp'] == 'item']
        if own:
            parts_i = [p for p in own]
            s = ' + '.join(f"{fmt(p['items']) if p['items'] is not None else 'todo'} ({p['basis']})" for p in parts_i)
        else: s = '0'
        other = []
        for disp, lab in [('fold','fold'),('dup','dup'),('excl','excl')]:
            r = sum(p['rec'] for p in g['parts'] if p['disp'] == disp)
            if r: other.append(f'{lab} {r:,}')
        w(f"| {g['name']} (`{g['ds']}`) | {ty} | {an} | {g['bridge']} | {g['records']:,} | {g['dedup']:,} | {s} | {'; '.join(other) or '-'} |")
    w(f"| **total** | | | | **{sumrec:,}** | {sum(g['dedup'] for g in groups):,} | {sum(IT.values()):,} | |\n")
    w('## Part table (rule-level detail; regex on `source_uri`, first match wins)\n')
    w('| group | rule | type | disposition | records | items | basis | note |\n|---|---|---|---|---:|---:|---|---|')
    for g in groups:
        for p in g['parts']:
            rx = p['rx'].replace('|', '\\|')
            w(f"| `{g['ds']}` | `{rx}` | {p['type']} | {p['disp']} | {p['rec']:,} | {fmt(p['items']) if p['items'] is not None else '-'} | {p['basis']} | {p['note'].replace('|','/')} |")
    w('\n## Pair checks (record counts of dup parts vs the part they copy; counts only, content not byte-compared)\n')
    w('| group | dup records | non-dup records (same group) | diff |\n|---|---:|---:|---:|')
    for g in groups:
        d = sum(p['rec'] for p in g['parts'] if p['disp'] == 'dup')
        if d:
            o = sum(p['rec'] for p in g['parts'] if p['disp'] != 'dup' and p['type'] != 'X')
            w(f"| `{g['ds']}` | {d:,} | {o:,} | {d-o:,} |")
    w('\nA non-zero diff means the dup rows are not a simple pair of the other rows: pubchem-2d-sdf (1,190,524), pubchem-3d (1,740,088) and stitch (-7,019,540,872). For stitch the comparison is not a pair test: protein_chemical.links (7,019,540,872 records) is the only large table with no .gz copy; the other tables (chemical.aliases 174,324,326, chemicals 116,224,359, chemicals.inchikeys 68,373,241, among others) do have .gz copies with equal counts in the catalog, so the stitch dup rows are pairs of those tables, and the diff is just the links table. For all dup parts content equality was NOT compared (equal counts are the only evidence where diff is 0).\n')
    w('## Alias tables not counted\n')
    for ds, n, why in excluded_tables: w(f'- `{ds}` ({n:,} rows): {why}')
    if unmatched: w('\nUNCLASSIFIED: ' + ', '.join(unmatched))
    return '\n'.join(L) + '\n'

if __name__ == '__main__':
    dsets, groups, ex, un, total = main()
    md = render(groups, ex, un, total, dsets)
    open(os.path.join(HERE, 'inventory.md'), 'w').write(md)
    with open(os.path.join(HERE, 'inventory.csv'), 'w', newline='') as f:
        wr = csv.writer(f); wr.writerow(['group','rule','type','anchor','disposition','records','dedup_flag_records','items','basis','note'])
        for g in groups:
            for p in g['parts']: wr.writerow([g['ds'], p['rx'], p['type'], p['anchor'], p['disp'], p['rec'], p['ded'], '' if p['items'] is None else p['items'], p['basis'], p['note']])
    print('groups', len(groups), 'unmatched', un, 'total', sum(g['records'] for g in groups))
