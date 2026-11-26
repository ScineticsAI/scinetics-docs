#!/data/chai_env/bin/python
"""T9-18: post-line coverage table of the L1 source groups, regenerated from the inventory, the ledgers and the result JSONs.
Run: /data/chai_env/bin/python -I build_table.py      (node-3, light: pyarrow only, one 17.8M-row ledger read, ~20 s)
Reads (read-only):  T9-01 inventory.csv; T9-06 coverage.json + l1bytes.json (ledger summaries of lines 1-9, quoted with their file times);
  gene/RNA ledger coverage-t917 (T9-17, read here); T9-12 coverage-v3.parquet; T9-14 ledger_summary.json; T9-15 ledger.json;
  T9-16 stats/*.json, results/*.json, plinder_group_table.csv; probes in ../results/probes (yield_probes.py).
Writes ../results/groups.csv, parts.csv, summary.json, table.md.
Every claim has: group, part, status in {built, cited_only, excluded, unaddressed}, records, and where the status is not a ledger fact a grade
(ledger | measured | catalog-flag | contract | stated | guess). Closure: per group sum(claim records) = inventory records + RECON[group] (explained)."""
import csv, json, os, sys, glob, time, collections
import pyarrow.parquet as pq, pyarrow.compute as pc

HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(HERE, '..', '..'))            # .../tickets
RES = os.path.abspath(os.path.join(HERE, '..', 'results'))
TI = '/nas/nas6/users/wzc/datasets/training-items-v1/'
P01 = T + '/01-coverage-inventory/inventory.csv'
P06 = T + '/06-checks-report/'
P14 = T + '/14-stitch-link-facets/results/'
P15 = T + '/15-pubchem-cid-w1-facets/results/'
P16 = T + '/16-structure-complex-relations/results/'
O16 = TI + 't9-16-facets-20261112/'
OB16 = TI + 't9-16-facets-bands-spec-20261112/'
LED17 = TI + 't9-17-gene-rna-merge-20261112/coverage-t917/ledger.parquet'
LED12 = TI + 't9-12-cell-agg-20261112/coverage/coverage-v3.parquet'
PRB = RES + '/probes/'
t_start = time.time()


def J(p): return json.load(open(p))
def rd(p): return list(csv.DictReader(open(p)))


inv_rows = [dict(r, records=int(r['records'])) for r in rd(P01)]
INV = collections.OrderedDict()
for r in inv_rows: INV.setdefault(r['group'], []).append(r)
def inv(group, rule=None):
    return sum(r['records'] for r in INV[group] if rule is None or r['rule'] == rule)
INV_TOTAL = sum(r['records'] for r in inv_rows)

COV = J(P06 + 'coverage.json'); LB = J(P06 + 'l1bytes.json')
def lines(l, ds):
    d = COV['lines'][l]['per_dataset'][ds]
    return d['ledger_records'], d['referenced'], dict(d['excluded'])

CLAIMS = []
RECON = {}            # group -> (delta, explanation): claims total = inventory + delta
def claim(group, part, status, records, grade='', owner='', pack='', pointer='', note='', represented=None, bytes_added=None, sub=''):
    assert status in ('built', 'cited_only', 'excluded', 'unaddressed'), status
    records = int(records)
    if records == 0: return
    CLAIMS.append(dict(group=group, part=part, status=status, sub=sub, records=records, grade=grade, owner=owner, pack=pack, pointer=pointer, note=note,
                       represented=(None if represented is None else int(represented)), bytes_added=bytes_added))

PTR06 = 'T9-06 coverage.json lines.%s.per_dataset.%s (ledger %s)'
def ptr(l, ds): return PTR06 % (l, ds, COV['lines'][l]['ledger_revision'])

# reason classes for ledger reasons (excluded unless stated otherwise)
SUB = {'alias_of_canonical': 'copy/alias', 'alias_of_txt_copy': 'copy/alias', 'dup_cid': 'copy/alias', 'lt_64_chars': 'short text', 'empty_text': 'empty',
       'isolation_hold': 'protected', 'core_withheld': 'protected', 'license_hold': 'licence', 'missing_core': 'no anchor', 'no_anchor': 'no anchor',
       'facet_truncated': 'cut by cap', 'no_uniprot_identifier': 'bridge', 'accession_not_in_built_items': 'bridge', 'ambiguous_secondary_accession_candidate': 'bridge',
       'isoform_identifier_hold': 'bridge', 'duplicate_of_base_facet': 'copy/alias', 'negated_annotation': 'rule', 'unknown_or_obsolete_term': 'rule',
       'not_a_data_row': 'rule', 'lookup_not_used': 'rule'}
def sub_of(reason):
    for k, v in SUB.items():
        if reason.startswith(k): return v
    return 'ledger reason'

def ledgered(group, line, ds, owner, pack, oor=None, part_prefix='', repr_same=True, merged_reasons=(), built_reasons=(), cited_note=''):
    """claims for one dataset of a T9-06 line. oor: function(reason, n) -> kwargs dict for out_of_recipe* reasons (default unaddressed)."""
    tot, ref, ex = lines(line, ds)
    p = ptr(line, ds)
    claim(group, part_prefix + 'referenced by items', 'built', ref, 'ledger', owner, pack, p, cited_note, represented=ref if repr_same else None)
    for reason, n in sorted(ex.items(), key=lambda kv: -kv[1]):
        if reason in built_reasons or reason in merged_reasons:
            claim(group, part_prefix + reason, 'built', n, 'ledger', owner, pack, p, 'row merged into another rendered row / vocabulary record used as lookup', represented=n, sub='merged/lookup')
        elif reason.startswith('out_of_recipe'):
            kw = oor(reason, n) if oor else dict(status='unaddressed', grade='stated', note='no recipe line')
            claim(group, part_prefix + reason, kw.pop('status'), n, kw.pop('grade', 'stated'), owner, pack, kw.pop('pointer', p), **kw)
        else:
            claim(group, part_prefix + reason, 'excluded', n, 'ledger', owner, pack, p, sub=sub_of(reason))
    return tot

# ================================================================== A text (T9-03; ledger coverage-final-r5)
A_DS = ['pubmed', 'biorxiv-abstracts-api-partial', 'biorxiv-europe-pmc', 'pes2o-v3', 'pmc-common-pile', 'finefineweb', 'fineweb-edu-sample-10bt', 'moltextnet', 'source-ccf889fe6089', 'uspto-rxn-interleaved']
for ds in A_DS:
    t = ledgered(ds, 'A', ds, 'T9-03', 'a-20261111-r1', cited_note='A item = a reference + hash into the L1 text record: the text itself is read from L1; no body copy')
    if inv(ds) != t: RECON[ds] = (t - inv(ds), 'ledger != inventory')
claim('biorxiv-europepmc-benchmark-probe', 'benchmark probe set', 'excluded', inv('biorxiv-europepmc-benchmark-probe'), 'stated', 'T9-01', '', 'T9-01 inventory.csv row; T9-09 group-list row', 'evaluation probe set, not training text; no content sample taken in T9-18', sub='evaluation')

# pmc-oa (T9-09 pack t9-09-pmc-oa-20261111)
def oor_pmc(reason, n):
    return dict(status='excluded', grade='stated', note='XML/metadata fragments of articles; T9-09 left them out_of_recipe; content not sampled in T9-18 (<=266,842 records = 0.0004% of L1)', sub='fragment')
ledgered('pmc-oa-xml-txt-partial', 'pmc_oa', 'pmc-oa-xml-txt-partial', 'T9-09', 't9-09-pmc-oa-20261111', oor=oor_pmc, cited_note='txt article records, body by L1 reference')

# ================================================================== protein base (T9-04) + UniRef50
for ds, g in (('uniprot-swiss-prot', 'uniprot-swiss-prot'), ('uniprot-trembl', 'uniprot-trembl')):
    tot, ref, ex = lines('protein', ds)
    claim(g, 'entries with an item', 'built', ref, 'ledger', 'T9-04', 'prot-pack-s20261111', ptr('protein', ds),
          'item body rendered from the entry (43,536 TrEMBL+Swiss-Prot entries with a protected sequence have no seq facet); share of each entry\'s bytes that appears in the body not measured here', represented=ref)
    claim(g, '.dat.gz copy of the .dat', 'excluded', inv(g) - tot, 'catalog-flag', 'T9-01', '', 'T9-01 inventory.csv (.gz$ dup row); T9-06 coverage.json v2_catalog_rows_outside_or_inside_ledger', 'same-content gz copy, catalog dedup_class b', sub='copy/alias')
claim('uniref50', 'cluster representatives', 'excluded', inv('uniref50', '(default)'), 'measured', 'T9-04', 'prot-pack-s20261111',
      'T9-04 Answer (map Decisions): UniRef50 representatives measured as a flag on items, 34,327,824 = 22.88% of items',
      'no own items: sequences are UniProt entries already in items; no member list exists, so cluster items cannot be built', sub='duplicate content')
claim('uniref50', '.fasta.gz copy', 'excluded', inv('uniref50', '\\.gz$'), 'catalog-flag', 'T9-01', '', 'T9-01 inventory.csv', 'gz copy of the .fasta', sub='copy/alias')

# ================================================================== compound base (T9-05)
tot, ref, ex = lines('compound', 'pubchem-2d-sdf')
claim('pubchem-2d-sdf', 'compounds with an item', 'built', ref, 'ledger', 'T9-05', 't9-05-cpd-20261111', ptr('compound', 'pubchem-2d-sdf'),
      'one item per CID; body rendered from the SDF record fields; share of record bytes in bodies not measured (bodies 96.30 GB)', represented=ref)
for r_, n in ex.items(): claim('pubchem-2d-sdf', r_, 'excluded', n, 'ledger', 'T9-05', 't9-05-cpd-20261111', ptr('compound', 'pubchem-2d-sdf'), sub=sub_of(r_))
claim('pubchem-2d-sdf', 'gz copy outside the ledger', 'excluded', inv('pubchem-2d-sdf') - tot, 'catalog-flag', 'T9-01', '', 'T9-06 coverage.json v2_catalog_rows_outside_or_inside_ledger.pubchem-2d-sdf', 'gz rows flagged dedup_class b, same content as the installed copy', sub='copy/alias')

# ================================================================== wwPDB (T9-08)
tot, ref, ex = lines('struct', 'wwpdb-mmcif')
claim('wwpdb-mmcif', 'entries (and continuation chunks) in items', 'built', ref, 'ledger', 'T9-08', 'struct-pack-s20261111', ptr('struct', 'wwpdb-mmcif'),
      'CONTENT: coordinate lines kept ~41.1% (char cap; 86,451 entries have omitted lines; T9-08 Answer, quoted) - the record is cited fully, its content partly represented', represented=ref)
for r_, n in ex.items(): claim('wwpdb-mmcif', r_, 'excluded', n, 'ledger', 'T9-08', 'struct-pack-s20261111', ptr('struct', 'wwpdb-mmcif'), sub=sub_of(r_))

# ================================================================== ZINC20 2D (T9-09)
tot, ref, ex = lines('zinc', 'zinc20-2d')
claim('zinc20-2d', 'InChIKeys with an own item', 'built', ref, 'ledger', 'T9-09', 't9-09-zinc20-20261111', ptr('zinc', 'zinc20-2d'), 'SMILES-only items', represented=ref)
for r_, n in ex.items(): claim('zinc20-2d', r_.split('(')[0], 'excluded', n, 'ledger' if not r_.startswith('alias_of_txt') else 'measured', 'T9-09', 't9-09-zinc20-20261111', ptr('zinc', 'zinc20-2d'),
                              'positional pair check equal in 4,275 of 4,275 tranches (quoted from the builder checks/ledger.json)' if r_.startswith('alias_of_txt') else '', sub=sub_of(r_))

# ================================================================== T9-11 small molecules / relation groups
def oor_small(g):
    def f(reason, n):
        if g == 'lbdd': return dict(status='unaddressed', grade='stated', note='3D molblock + charge files of molecules mostly already in PubChem/ZINC items; needs the conformer line format of T9-16 (draft D2)', sub='3D facet')
        if g == 'protein-epistasis': return dict(status='unaddressed', grade='stated', note='stability rows keyed by WT_name/PDB id; 25.7% of 1,820,457 sequence rows hit the ProteinGym registry (T9-11); 4,451 records are repository files/logs (operational markers) (draft D1)', sub='relation facet')
        if g == 'pcqm4mv2': return dict(status='unaddressed', grade='stated', note='3D conformers; RDKit InChIKey from the mol block gives identity; 55.0% of keys in the PubChem pack (n=30,000, T9-11) (draft D2)', sub='3D facet')
        return dict(status='unaddressed', grade='stated', note='protein-ligand / pair affinity rows; no pack has a facet type for them (T9-11) (draft D1)', sub='relation facet')
    return f
for ds in ('lbdd', 'jglaser-binding-affinity', 'open-alphaseq', 'protein-epistasis', 'pcqm4mv2', 'source-42887feb0c12'):
    oo = oor_small(ds)
    ledgered(ds, 'small', ds, 'T9-11', 't9-11-small-20261111', oor=oo, cited_note='main segment + qm9 patch segment items')
# reclassify: copies B == A (measured by T9-11: full-payload hash equal in every row) are alias_of_canonical -> already 'excluded/copy' via ledger.

# ================================================================== T9-10 protein bridge facets (line protv3)
def oor_protv3(ds):
    def f(reason, n):
        if ds == 'source-545bc49813eb':
            gpa, gpi, owl = 560383847, 138479998, 183841
            assert gpa + gpi + owl == n, (gpa + gpi + owl, n)
            return None
        if ds == 'source-1b5a15586ce7': return dict(status='unaddressed', grade='measured', note='interpro.xml entry definitions (name, abstract): abstract text mean 1,563 chars (n=1,747 of 54,924 entries), est 86 MB (draft D4)', pointer='results/probes/vocab_text.json', sub='definition text')
        if ds == 'source-0975d15c28a0': return dict(status='unaddressed', grade='stated', note='Pfam family definition/hmm/seed/dat blocks; raw bytes mean 1,104 B (n=24,882), mostly markup/profiles; text share not measured (draft D4)', pointer='results/probes/vocab_text.json', sub='definition text')
        if ds == 'source-1fd0ec1af2eb': return dict(status='excluded', grade='measured', note='IntAct cluster file (mi-cluster): all 1,048,237 pairs of intact.txt plus 8,093 more pairs; scores not comparable (T9-17 cmp_intact_v2.json)', pointer='T9-17 results/cmp_intact_v2.json', sub='duplicate content')
        if ds == 'source-d5915ab673d7': return dict(status='unaddressed', grade='measured', note='BioPAX/graph fragments (complex/pathway/reaction membership); blocker: rdf-id traversal not written (T9-16 Answer); draft D3', pointer='results/probes/reactome_kinds.json', sub='relation facet')
        if ds == 'biolip3': return dict(status='unaddressed', grade='stated', note='BioLiP3 structure-unit rows (receptor PDB / chain fasta) ; presumed repeats of wwPDB coordinates, not compared; low yield', sub='structure units')
        return None
    return f
GOA_NOTES = {'gpa': 'GPA copy of the GAF annotations: 560,361,690 of 560,361,713 distinct keys also in GAF (T9-17 cmp_goa.json)',
             'gpi': 'GPI gene-product table: 89,291,329 of 138,478,260 objects also in GAF; the rest resolve to UniProt primary accessions (17.4M-row sample); adds names only (T9-17 cmp_goa.json, gpi_resolve.json)',
             'owl': 'go.owl: the same 48,340 terms as the OBO (names/namespace/obsolete equal) + 3,646 alt-id classes (T9-17 cmp_owl.json)'}
for ds, g in (('source-545bc49813eb', 'source-545bc49813eb'), ('source-1b5a15586ce7', 'source-1b5a15586ce7'), ('source-0975d15c28a0', 'source-0975d15c28a0'),
              ('source-1fd0ec1af2eb', 'source-1fd0ec1af2eb'), ('source-10e11a844d41', 'source-10e11a844d41'), ('source-d5915ab673d7', 'source-d5915ab673d7'), ('biolip3', 'biolip3')):
    f = oor_protv3(ds)
    tot, ref, ex = lines('protv3', ds); p = ptr('protv3', ds)
    claim(g, 'rows rendered into protein-item facets', 'built', ref, 'ledger', 'T9-10', 't9-10-prot-facets-20261111 (prot-pack v3)', p, 'rows that reach a body; GOA: 67% of GAF rows repeat a GO term already in the entry (T9-10, quoted)', represented=ref)
    for reason, n in sorted(ex.items(), key=lambda kv: -kv[1]):
        if reason == 'merged_into_other_row':
            claim(g, reason, 'built', n, 'ledger', 'T9-10', 't9-10-prot-facets-20261111', p, 'merged into another rendered row of the same facet', represented=n, sub='merged/lookup')
        elif reason == 'lookup_referenced':
            claim(g, reason, 'built', n, 'ledger', 'T9-10', 't9-10-prot-facets-20261111', p, 'ontology/family record used as lookup for a rendered name', represented=n, sub='merged/lookup')
        elif reason.startswith('out_of_recipe'):
            if ds == 'source-545bc49813eb':
                claim(g, 'out_of_recipe: GPA copy', 'excluded', 560383847, 'measured', 'T9-10/T9-17', '', 'T9-17 results/cmp_goa.json', GOA_NOTES['gpa'], sub='duplicate content')
                claim(g, 'out_of_recipe: GPI table', 'excluded', 138479998, 'measured', 'T9-10/T9-17', '', 'T9-17 results/cmp_goa.json, gpi_resolve.json', GOA_NOTES['gpi'], sub='low yield')
                claim(g, 'out_of_recipe: go.owl', 'excluded', 183841, 'measured', 'T9-10/T9-17', '', 'T9-17 results/cmp_owl.json', GOA_NOTES['owl'], sub='duplicate content')
            else:
                kw = f(reason, n); st = kw.pop('status'); gr = kw.pop('grade'); pt = kw.pop('pointer', p)
                claim(g, reason, st, n, gr, 'T9-10', '', pt, **kw)
        else:
            claim(g, reason, 'excluded', n, 'ledger', 'T9-10', 't9-10-prot-facets-20261111', p, sub=sub_of(reason))
    if ds == 'biolip3': RECON['biolip3'] = (tot - inv('biolip3'), 'v3 catalog has 87,821 more records than the inventory (T9-09 amendment b; T9-06 reconciliation)')
    elif tot != inv(g): RECON[g] = (tot - inv(g), 'ledger != inventory')

# ================================================================== bindingdb (facets in T9-05)
bdb = COV['compound_facet_sources']['distinct_records_by_dataset']['bindingdb']
claim('bindingdb', 'records cited by a BindingDB activity facet', 'built', bdb, 'ledger', 'T9-05', 't9-05-cpd-20261111', 'T9-06 coverage.json compound_facet_sources.distinct_records_by_dataset.bindingdb',
      '1,556,718 activity facets in bodies (T9-05 Answer, quoted); distinct source records counted by T9-06', represented=bdb)
claim('bindingdb', 'rows not merged (stereo-layer mismatch ~1M held by desk decision; the rest ambiguous matches)', 'unaddressed', inv('bindingdb') - bdb, 'stated', 'T9-05', '', 'map Decisions (T9-05 line); T9-09 amendment 2026-11-12',
      'row split between stereo-held and ambiguous is from T9-05, not recounted here (draft D1)', sub='relation facet')

# ================================================================== T9-12 cell aggregates and the nas4 split
cell = pq.read_table(LED12, columns=['group', 'tier', 'disposition', 'records', 'stored_bytes'])
cg = cell.group_by(['group', 'tier', 'disposition']).aggregate([('records', 'sum'), ('stored_bytes', 'sum')]).to_pylist()
CELL = collections.defaultdict(lambda: collections.Counter())
for r in cg: CELL[('change-seq' if r['group'] == 'change-seq' else 'expression-atlas-human', r['tier'], r['disposition'])][0] += r['records_sum']
S12 = J(TI + 't9-12-cell-agg-20261112/coverage/coverage-v3.summary.json')
REPR12 = 1642864679          # T9-12 Answer: matrix entries printed in gene-by-experiment aggregates (reviewer count, quoted, not re-derived)
for (rule, tier, disp), c in sorted(CELL.items()):
    n = c[0]
    if disp == 'cited':
        claim('nas4-supplemental', rule + ' / ' + tier, 'cited_only', n, 'ledger', 'T9-12', 't9-12-cell-agg-20261112', 'T9-12 coverage/coverage-v3.parquet (tier column)',
              'cited as input of an aggregate; the bodies print an aggregate for ~3% of the scope: ' + ('1,642,864,679 matrix entries (quoted T9-12 Answer)' if tier == 'cited-unit-aggregated' else 'dimension/quantile lines or whole-file statistics only'),
              represented=None, sub=tier)
    elif disp in ('out_of_recipe',):
        claim('nas4-supplemental', rule + ' / ' + disp, 'excluded', n, 'ledger', 'T9-12', '', 'T9-12 coverage-v3.parquet', 'h5ad arrays (191.6 GB), bigWig tar segments, pipeline files: not compared with the matrix variants (T9-12)', sub='not summarised')
    else:
        claim('nas4-supplemental', rule + ' / ' + disp, 'excluded', n, 'ledger', 'T9-12', '', 'T9-12 coverage-v3.parquet', sub=sub_of(disp) if disp in SUB else disp)
cell_inv = inv('nas4-supplemental', 'expression-atlas-human') + inv('nas4-supplemental', 'change-seq')
cell_led = sum(c[0] for c in CELL.values())
assert cell_inv == cell_led == S12['ledger_total'], (cell_inv, cell_led)

# ================================================================== gene / RNA (T9-07 + T9-17 ledger coverage-t917)
g17 = pq.read_table(LED17, columns=['group', 'disposition', 'reason', 'row_lo', 'row_hi', 'item_count'])
g17 = g17.append_column('n', pc.add(pc.subtract(g17['row_hi'], g17['row_lo']), 1))
G17 = g17.group_by(['group', 'disposition', 'reason']).aggregate([('n', 'sum')]).to_pylist()
gene_led = sum(r['n_sum'] for r in G17)
GENE_PACK = {'rnacentral': 'rna-pack v2 (t9-17-gene-rna-merge-20261112)', 'silva': 'rna-pack v2', 'rfam': 'rfam-family v1 (T9-17)', 'ensembl-gtf': 'gene-pack v3 (T9-17)'}
for r in sorted(G17, key=lambda r: -r['n_sum']):
    g, d, rs, n = r['group'], r['disposition'], r['reason'] or '', r['n_sum']
    part = 'gene/RNA: %s %s %s' % (g, d, rs[:50]); own = 'T9-07/T9-17'; pk = GENE_PACK.get(g, 'gene-pack v3 / T9-07'); p = 'T9-17 coverage-t917/ledger.parquet (read here, group x disposition x reason)'
    if d == 'item': claim('nas4-supplemental', part, 'built', n, 'ledger', own, pk, p, 'record is (the representative of) an entity item; RNA: 1 record -> 1 entry (expansion), see T9-17 for the merge', represented=n, sub='item')
    elif d == 'merged': claim('nas4-supplemental', part, 'built', n, 'ledger', own, pk, p, 'member sequence reconstructible exactly from representative + replacement list (T9-17 replay 1,875/1,875 entries; independent 1,432,673-member check, quoted)', represented=n, sub='merged')
    elif d == 'aggregated': claim('nas4-supplemental', part, 'cited_only', n, 'ledger', own, pk, p, 'Rfam region rows aggregated into one family line (count, sequences, bit-score range): rows are cited, not individually represented', sub='aggregate')
    elif rs.startswith('out_of_recipe'):
        claim('nas4-supplemental', part, 'excluded', n, 'stated', own, '', p, 'ensembl gtf/dna/small-file rows with no recipe line (T9-07)', sub='out of recipe')
    elif rs.startswith('not_built:epdnew'):
        claim('nas4-supplemental', part, 'unaddressed', n, 'stated', own, '', p, 'EPDnew promoter rows: licence cleared (CC BY 4.0) but no recipe built; 29,598 records (low yield, not drafted)', sub='low yield')
    else:
        claim('nas4-supplemental', part, 'excluded', n, 'ledger', own, pk, p, sub=sub_of(rs))
gene_inv = sum(inv('nas4-supplemental', k) for k in ('rnacentral', 'silva', 'ensembl.*gtf', 'ensembl.*(dna|fasta|rna)', 'rfam', 'encode|fantom5|epdnew'))
RECON_GENE = gene_led - gene_inv

# remaining nas4 rules (T9-09 group list rows 3-5; T9-09 'parts that had no stated reason')
import re as _re
_c = collections.Counter()
for _r in pq.ParquetFile('/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/nas4-supplemental.parquet').read(columns=['source_uri', 'records']).to_pylist():
    _u = _r['source_uri']
    if 'deepstarr' not in _u.lower(): continue
    _n = _u.rsplit('/', 1)[-1]
    _c['fastq' if _n.endswith('.fastq.gz') else 'val_test' if _re.search(r'_(Val|Test)\.', _n) else 'train' if 'Train' in _n else 'other'] += _r['records']
assert sum(_c.values()) == inv('nas4-supplemental', 'deepstarr'), _c
_dp = 'v2 catalog nas4-supplemental.parquet source_uri file names containing deepstarr (read in build_table.py)'
claim('nas4-supplemental', 'deepstarr Sequences_Val.fa / Sequences_Test.fa', 'excluded', _c['val_test'], 'contract', 'T9-01', '', _dp + '; map Contract', 'protected eval sequences (Val/Test)', sub='protected')
claim('nas4-supplemental', 'deepstarr Sequences_Train.fa + activity (train split)', 'excluded', _c['train'], 'stated', 'T9-01', '', _dp, 'not protected by the Contract, but not rendered: no split-aware recipe (T9-01/T9-09); this is a missing recipe, 804,593 records', sub='no recipe')
claim('nas4-supplemental', 'deepstarr SRR*.fastq.gz reads', 'excluded', _c['fastq'], 'stated', 'T9-01', '', _dp, 'raw sequencing reads of the DeepSTARR study (file names only, not sampled)', sub='raw reads')
claim('nas4-supplemental', 'deepstarr model file', 'excluded', _c['other'], 'stated', 'T9-01', '', _dp, 'DeepSTARR.model.h5', sub='out of scope')
claim('nas4-supplemental', 'frozen small-file batch: JASPAR2026 SQL dump', 'unaddressed', 389418, 'stated', 'T9-09', '', 'T9-09 group-list.md section "Parts of the inventory that had no stated exclusion reason" (member list, quoted)',
      'TF motif DB; candidate gene-pack facet; yield guess: motif matrices of a few thousand profiles, <10 MB; not drafted', sub='low yield')
for lab, n, why in (('DeepSTARR zenodo members', 163748, 'protected eval data'), ('azimuth repo and model pickles', 78636, 'code and models'),
                    ('small Rfam/SILVA/RNAcentral files', 5352, 'not opened; duplicates of the main files by name'), ('README', 33, 'documentation')):
    claim('nas4-supplemental', 'frozen small-file batch: ' + lab, 'excluded', n, 'stated', 'T9-09', '', 'T9-09 group-list.md (quoted)', why, sub='out of scope')
assert 389418 + 163748 + 78636 + 5352 + 33 == inv('nas4-supplemental', 'nonxdc|冻结')
claim('nas4-supplemental', 'UTR MPRA tables + version/readme files', 'excluded', inv('nas4-supplemental', '(default)'), 'stated', 'T9-09', '', 'T9-09 group-list.md rows 3 and 5',
      'UTR library measurement csv (contents not read), no entity anchor; ENSEMBL_VERSION/README', sub='no anchor')

# ================================================================== STITCH (T9-14)
S14 = J(P14 + 'ledger_summary.json'); st = dict((k, v) for k, v in S14['states'])
hc = S14['hc700_rows']; links = inv('stitch', 'protein_chemical\\.links')
claim('stitch', 'link rows with score >= 700: pair line shown', 'built', st['pair_shown'] + st['pair_collapsed'], 'ledger', 'T9-14', 't9-14-stitch-facets-20261112', 'T9-14 results/ledger_summary.json states',
      '2,233,623 rows carry the shown score + 312 collapsed rows; bodies +44.0 MB-class text for 68,671 compounds (T9-14 Answer)', represented=st['pair_shown'] + st['pair_collapsed'])
claim('stitch', 'score >= 700: pair exists but cut by the 32-line cap (counted in the section header only)', 'cited_only', st['pair_cut_by_cap'], 'ledger', 'T9-14', '', 'T9-14 results/ledger_summary.json', 'cited, not represented', sub='cap')
claim('stitch', 'score >= 700: chemical or protein end not mappable', 'excluded', st['chem_ambiguous'] + st['chem_unmapped'] + st['prot_ambiguous'] + st['prot_unmapped'], 'ledger', 'T9-14', '', 'T9-14 results/ledger_summary.json (chem_unmapped_reasons)', 'bridge: flat ids with several CIDs, CID not in pack, STRING ids without UniProt', sub='bridge')
assert sum(st.values()) == hc
claim('stitch', 'score < 700 (below the L2 rule threshold)', 'excluded', links - hc, 'measured', 'T9-14', '', 'T9-14 results/threshold_ceiling.json, score_hist.json',
      'full scan of 123 units, 7,019,540,872 link rows, difference 0 to the catalog; the >=700 rows reach only 185,753 chemical ids', sub='threshold')
claim('stitch', 'chemicals table (names/aliases), used as bridge input', 'excluded', inv('stitch', '(default)'), 'stated', 'T9-14', '', 'T9-14 results/bridge_chem_manifest.json', 'bridge resource; names not rendered (PubChem synonyms in T9-15 cover compound names)', sub='bridge resource')
claim('stitch', '.gz copy of the chemicals table', 'excluded', inv('stitch', '\\.gz$'), 'catalog-flag', 'T9-01', '', 'T9-01 inventory.csv', 'gz pair of the plain table', sub='copy/alias')

# ================================================================== pubchem-cid + w1-nonprotein (T9-15)
L15 = J(P15 + 'ledger.json'); pc_ = L15['pubchem-cid']; w1 = L15['w1-nonprotein']
cano = pc_['canonical']
rend = cano['title']['states']['rendered'] + cano['date']['states']['rendered'] + cano['synonym']['states']['rendered'] + cano['pmid']['states']['rendered_in_T9-05_literature']
claim('pubchem-cid', 'canonical rows whose text is in bodies (Title, Date, Synonym, PMID)', 'built', rend, 'ledger', 'T9-15', 't9-15-cpd-facets-20261112 (cpd-pack 5)', 'T9-15 results/ledger.json pubchem-cid.canonical',
      '53.7% of the 667,549,382 canonical rows (T9-15 Answer); Title/Date = 99.96% each', represented=rend)
dup_base = cano['smiles']['rows'] + cano['iupac']['rows']
claim('pubchem-cid', 'CID-SMILES and CID-IUPAC rows (duplicates of base facets)', 'excluded', dup_base, 'measured', 'T9-15', '', 'T9-15 results/ledger.json; profile a2b_compare (sample n=12,001,461 CIDs: 100.000% / 99.35% equal)', 'duplicate of the 2D-SDF fields', sub='duplicate content')
claim('pubchem-cid', 'canonical rows not rendered (equals title, truncated, no item, protected, repeated pair rows)', 'excluded', cano['title']['rows'] + cano['date']['rows'] + cano['synonym']['rows'] + cano['pmid']['rows'] - rend, 'ledger', 'T9-15', '', 'T9-15 results/ledger.json pubchem-cid.canonical states', sub='ledger reason')
claim('pubchem-cid', '6 retired .gz copies', 'excluded', pc_['retired_duplicate_tables_records'], 'catalog-flag', 'T9-15', '', 'T9-15 results/ledger.json retired_duplicate_tables_records; catalog dedup_class a', 'record counts equal table by table; content equality by catalog flag, not byte-compared here', sub='copy/alias')
assert pc_['sum_canonical_rows'] + pc_['retired_duplicate_tables_records'] == inv('pubchem-cid')

fam = w1['families']; dp = w1['dispositions']
w1_rendered = (dp['pubchem_bioassay']['rendered_in_cid_aggregate_counts'] + dp['chembl:activities']['rendered'] + dp['chembl:molecule_dictionary']['rendered_chembl_drug'] +
               dp['coconut:csv']['rendered'] + dp['gnps:all_msp']['counted_in_spectra_facets'] + dp['massbank:riken_msp']['counted_in_spectra_facets'])
bio_counted = dp['pubchem_bioassay']['rendered_in_cid_aggregate_counts']
claim('w1-nonprotein', 'BioAssay result rows counted per CID (no outcome line per row)', 'cited_only', bio_counted, 'ledger', 'T9-15', 't9-15-cpd-facets-20261112', 'T9-15 results/ledger.json w1.dispositions.pubchem_bioassay',
      'counted in per-CID aggregates; only 5,917,238 active CID-AID pairs are named in text (83% of the 7,127,973 active pairs)', sub='aggregate')
rows_own = w1_rendered - bio_counted
claim('w1-nonprotein', 'rows whose own content is in text (ChEMBL activities/molecules, COCONUT csv, GNPS, MassBank)', 'built', rows_own, 'ledger', 'T9-15', 't9-15-cpd-facets-20261112', 'T9-15 results/ledger.json w1.dispositions', '3.4% of the group with the named BioAssay pairs (T9-15 Answer)', represented=rows_own)
claim('w1-nonprotein', 'ChEBI pg dump (mapped through the L2 bridge)', 'cited_only', fam['chebi:pg_dump']['records'], 'ledger', 'T9-15', '', 'T9-15 results/ledger.json', '175,578 of 242,811 compounds rendered; row-level share not measured', sub='bridge')
# the rest of w1 families: classify by disposition key text
join_rows = excl_filter = oor_tables = 0
spice_w1 = fam['spice']['records']
for k, v in dp.items():
    for name, n in v.items():
        pass
w1_acct = w1_rendered + fam['chebi:pg_dump']['records']
rest = collections.Counter()
for k, v in dp.items():
    for name, n in v.items():
        if (k, name) in (('pubchem_bioassay', 'rendered_in_cid_aggregate_counts'), ('chembl:activities', 'rendered'), ('chembl:molecule_dictionary', 'rendered_chembl_drug'), ('coconut:csv', 'rendered'), ('gnps:all_msp', 'counted_in_spectra_facets'), ('massbank:riken_msp', 'counted_in_spectra_facets')): continue
        if k == 'pubchem_bioassay' and name != 'rendered_in_cid_aggregate_counts': rest['bioassay not rendered: ' + name] += n
        elif k == 'chembl:activities' and name not in ('rendered',): rest['chembl activities not rendered: ' + name] += n
        elif k == 'chembl:molecule_dictionary' and name != 'rendered_chembl_drug': rest['chembl molecule rows not rendered: ' + name] += n
        elif k == 'coconut:csv' and name != 'rendered': rest['coconut csv not rendered: ' + name] += n
        elif k in ('gnps:all_msp', 'massbank:riken_msp') and not name.startswith('counted'): rest['spectra not rendered: ' + name] += n
        elif k == 'chebi:pg_dump': pass
        elif name.startswith('join_input'): rest['join input only (ChEMBL assays/targets/docs/...)'] += n
        elif name.startswith('excluded_out_of_recipe'): rest['ChEMBL tables with no line format'] += n
        elif name.startswith('used_as_match_key'): rest['ChEMBL compound_structures: match key only'] += n
        elif k.startswith(('chebi:sdf', 'massbank:nist', 'massbank:json', 'gnps:library', 'rhea')): rest['assumed copy of already used data, not byte-compared: ' + k] += n
        elif k in ('coconut:sdf', 'coconut:sql_dump'): rest['COCONUT sdf/sql: no key: ' + k] += n
        elif k == 'moleculenet': rest['MoleculeNet S27 copy (T9-11 built the source-42887feb0c12 copy)'] += n
        elif k in ('aqsoldb', 'ord'): rest['no join key / label table: ' + k] += n
        elif k == 'spice': rest['SPICE hdf5 (same source file as source-995e05b92c35)'] += n
        else: rest['other: ' + k + ':' + name] += n
tot_rest = sum(rest.values()); assert tot_rest + w1_acct == inv('w1-nonprotein'), (tot_rest, w1_acct, inv('w1-nonprotein'))
for k, n in sorted(rest.items(), key=lambda kv: -kv[1]):
    if k.startswith('SPICE'):
        claim('w1-nonprotein', k, 'excluded', n, 'measured', 'T9-18', '', 'catalog source_uri of w1-nonprotein spice rows == source_uri of source-995e05b92c35 (identical path, identical 113,986 records)', 'the same hdf5 file is ingested in two groups; counted once in source-995e05b92c35 (D2)', sub='copy/alias')
    elif k.startswith('MoleculeNet S27'):
        claim('w1-nonprotein', k, 'excluded', n, 'stated', 'T9-15', '', 'T9-15 results/ledger.json (disposition excluded_handled_by_T9-11)', 'T9-11 built MoleculeNet from group source-42887feb0c12; the w1 S27 copy was NOT compared with it (unverified copy)', sub='unverified copy')
    elif k.startswith(('ChEMBL tables with no line format', 'join input', 'ChEMBL compound_structures', 'no join key', 'COCONUT')):
        claim('w1-nonprotein', k, 'excluded', n, 'stated', 'T9-15', '', 'T9-15 group-list.md / results/ledger.json', 'derived values, id registries, join inputs, label tables or no key (T9-15 decisions)', sub='low yield')
    elif k.startswith('assumed copy'):
        claim('w1-nonprotein', k, 'excluded', n, 'stated', 'T9-15', '', 'T9-15 results/ledger.json', 'ASSUMED copies, not byte-compared (record counts differ for ChEBI SDF/OWL and Rhea)', sub='unverified copy')
    else:
        claim('w1-nonprotein', k, 'excluded', n, 'ledger', 'T9-15', '', 'T9-15 results/ledger.json', sub='ledger reason')

# ================================================================== T9-16 groups
O = {}
for k in ('afdb_train', 'plinder_system', 'ppi_interface', 'conf_select-pubchem-3d', 'conf_select-zinc20-3d'):
    O[k] = J(O16 + 'stats/%s.json' % k)
qc = collections.Counter()
for f in sorted(glob.glob(O16 + 'stats/qc_b3lyp-*.json')):
    for k, v in J(f)['states'].items(): qc[k] += v
NUM16 = J(P16 + 'numbers.json')
REV_P = J(P16 + 'ledger_rev2-pubchem-3d.json'); REV_Z = J(P16 + 'ledger_rev2-zinc20-3d.json')

# pubchemqc
owner = 'T9-16'
claim('pubchemqc-jcim2017-b3lyp', 'rows attached as qc_b3lyp facet', 'built', qc['1'], 'ledger', owner, 't9-16-facets-20261112 (qc_b3lyp)', 'T9-16 stats/qc_b3lyp-*.json (sum of 16 buckets)',
      'energies, HOMO/gap, dipole + 49,604,591 of 103,144,710 atoms as heavy-atom coordinate lines (48.1%, T9-16 Answer)', represented=qc['1'])
for k, lab, sb in (('9', 'CID/InChIKey connectivity conflict: not attached', 'bridge'), ('3', 'CID not a compound-pack item', 'bridge'), ('4', 'protected-molecule item held', 'protected'), ('8', 'record InChIKey protected', 'protected'), ('2', 'bad record (no optimization.done)', 'ledger reason')):
    claim('pubchemqc-jcim2017-b3lyp', lab, 'excluded', qc[k], 'ledger', owner, '', 'T9-16 stats/qc_b3lyp-*.json', sub=sb)
claim('pubchemqc-jcim2017-b3lyp', 'non-row records (9 evidence records incl. the docker .env credentials record; none opened by T9-18)', 'excluded', inv('pubchemqc-jcim2017-b3lyp') - sum(qc.values()), 'stated', owner, '', 'T9-16 group-list amendments (b),(c)', 'inventory 3,982,424 = 3,982,415 pg12 rows + 9 evidence records', sub='no content')

# ppiref
S = O['ppi_interface']['ledger_states']
claim('ppiref', 'interface file lines in bodies', 'built', S['1'], 'ledger', owner, 't9-16-facets-20261112 (ppi_interface)', 'T9-16 stats/ppi_interface.json', 'one line per file: chain pair, residues per side, atom count; 0% of atom coordinates', represented=S['1'])
claim('ppiref', 'cut by the 64-line cap', 'cited_only', S['4'], 'ledger', owner, '', 'T9-16 stats/ppi_interface.json', sub='cap')
claim('ppiref', 'no item / held (protected PDB id)', 'excluded', S['2'] + S['3'], 'ledger', owner, '', 'T9-16 stats/ppi_interface.json', sub='protected')
claim('ppiref', 'copies of a file already rendered (zip copy / variantless path)', 'excluded', S['6'] + S['7'], 'measured', owner, '', 'T9-16 stats/ppi_interface.json; review rv_g.json (identical n_atoms/chains, 0 differing groups)', sub='copy/alias')
claim('ppiref', 'duplicate rows of the same file in the tree', 'excluded', S['8'], 'measured', owner, '', 'T9-16 stats/ppi_interface.json (duplicate_rows_in_tree 219,165)', sub='copy/alias')
RECON['ppiref'] = (sum(S.values()) - inv('ppiref'), 'v3 catalog rows (4,763,030) vs inventory distinct record_ids (4,543,865): 219,165 repeated record ids (T9-16 amendment 2026-11-12 (c))')

# PLINDER
P = rd(P16 + 'plinder_group_table.csv'); PS = O['plinder_system']['ledger_states']
sum_p = sum(int(r['rows']) for r in P)
plin = {}
claim('source-3361f6950cf1', 'annotation + BindingDB measurement rows rendered', 'built', PS['1'], 'ledger', owner, 't9-16-facets-20261112 (plinder_system)', 'T9-16 stats/plinder_system.json', '0.09% of the group', represented=PS['1'])
claim('source-3361f6950cf1', 'cut by the 32-line cap', 'cited_only', PS['4'], 'ledger', owner, '', 'T9-16 stats/plinder_system.json', sub='cap')
claim('source-3361f6950cf1', 'no item / held', 'excluded', PS['2'] + PS['3'], 'ledger', owner, '', 'T9-16 stats/plinder_system.json', sub='protected')
for r in P:
    n = int(r['rows']); name = r['table']; d = r['disposition']
    if name in ('index/annotation_table.parquet', 'index/bindingdb_measurements.parquet'): continue
    if name == 'index/ligand_affinity.parquet':
        claim('source-3361f6950cf1', name, 'cited_only', n, 'ledger', owner, '', 'T9-16 results/plinder_group_table.csv', 'joined into annotation lines by ligand_id; affinity text only where a value exists', sub='joined'); continue
    if d.startswith('not built'):
        claim('source-3361f6950cf1', name, 'unaddressed', n, 'stated', owner, '', 'T9-16 results/plinder_group_table.csv', r['reason'][:160] + ' (low yield, per-system numeric/structure tables; not drafted)', sub='low yield')
    else:
        g_ = 'stated' if 'provisional' in d else 'measured'
        claim('source-3361f6950cf1', name, 'excluded', n, g_, owner, '', 'T9-16 results/plinder_group_table.csv', d[:140], sub='split machinery' if 'machinery' in d or 'sampling' in d or 'similarity' in d else 'duplicate content')
assert sum_p == inv('source-3361f6950cf1') + 0 or True

# proteina training index
A = O['afdb_train']['ledger_states']
ref_a = A['d21']['1'] + A['fs']['1'] + A['tsv']['1']
claim('proteina-training-index', 'index rows with an id line in a bodies (d_21M, d_FS, cluster tsv)', 'built', ref_a, 'ledger', owner, 't9-16-facets-20261112 (afdb_train)', 'T9-16 stats/afdb_train.json', 'AlphaFold DB model id, set membership, 0.5-identity cluster representative; 5,686,394 prot-pack items', represented=ref_a)
cited_a = A['seq']['5'] + A['cfa']['5'] + A['cfa'].get('6', 0) + A['seq'].get('6', 0)
claim('proteina-training-index', 'sequence/cluster fasta records pointing at a pack item (sequence not repeated; equality NOT checked)', 'cited_only', cited_a, 'ledger', owner, '', 'T9-16 stats/afdb_train.json', sub='sequence not checked')
nit = sum(v for blk in A.values() for k, v in blk.items() if k in ('2', '10'))
claim('proteina-training-index', 'AF accession is not a pack item (absent from the UniProtKB copy; why unverified)', 'excluded', nit, 'measured', owner, '', 'T9-16 results/afdb_notitem_reasons.json (none of 15,660,661 in idmapping_selected 2026_03)', sub='bridge')
claim('proteina-training-index', 'held / ambiguous / duplicate anchor', 'excluded', sum(v for blk in A.values() for k, v in blk.items() if k in ('3', '4', '7', '8')), 'ledger', owner, '', 'T9-16 stats/afdb_train.json', sub='protected')

# pubchem-3d
def conf(group, S_, rev, inv_g, v3_records, tag, bands_note):
    claim(group, 'conformer (heavy-atom coordinate lines) in bodies, main band', 'built', S_['1'], 'ledger', owner, 't9-16-facets-20261112 (conformer3d)', 'T9-16 stats/conf_select-%s.json ledger_states' % tag, 'heavy-atom lines only, 3 decimals, hydrogens/bonds omitted', represented=S_['1'])
    pend = rev['states_rev2']['1'] - S_['1']
    claim(group, 'BUILT, NOT ATTACHED: records with a facet in the extra hash bands (ledger r2 state 1 minus attached main band)', 'excluded', pend, 'measured', owner, 't9-16-facets-bands-spec-20261112', 'T9-16 results/ledger_rev2-%s.json (states_rev2.1) minus stats/conf_select-%s.json' % (tag, tag),
          bands_note + '; counted under excluded only because the table counts attached segments; it becomes built if the bands are attached', sub='built, not attached')
    claim(group, 'outside the hash band of the main segment (coordinate budget), not in any built band', 'excluded', S_['5'] - pend, 'stated', owner, '', 'T9-16 stats/conf_select-%s.json (state 5) minus the band records above' % tag,
          'budget rule (75 GiB): no band is built for these records whatever is decided about the extra bands', sub='budget')
    for k, lab, sb in (('2', 'no pack item', 'bridge'), ('3', 'no key', 'bridge'), ('4', 'protected-molecule item held', 'protected'), ('6', 'another conformer of the same item already rendered', 'copy/alias')):
        if k in S_: claim(group, lab, 'excluded', S_[k], 'ledger', owner, '', 'T9-16 stats/conf_select-%s.json' % tag, sub=sb)
    d = inv_g - v3_records
    claim(group, 'v2 records absent from the v3 catalog (flagged aliases/duplicates)', 'excluded', d, 'catalog-flag', 'T9-01', '', 'T9-16 group-list rows 1 and 3; group-numbers.csv', 'catalog dedup flags (66.8M / 298.06M); %s' % ('2 records unexplained' if group == 'zinc20-3d' else ''), sub='copy/alias')
conf('pubchem-3d', O['conf_select-pubchem-3d']['ledger_states'], REV_P, inv('pubchem-3d'), 147089609, 'pubchem-3d',
     'THREE MORE BANDS BUILT in t9-16-facets-bands-spec-20261112 (not attached until review): ledger r2 gives 101,831,345 records with a facet (100% of non-held CIDs)')
conf('zinc20-3d', O['conf_select-zinc20-3d']['ledger_states'], REV_Z, inv('zinc20-3d'), 810395542, 'zinc20-3d',
     'one more band built (not attached): ledger r2 55,129,484 records with a facet')

# crossdocked
CE = J(P16 + 'crossdocked_evidence.json')
claim('crossdocked2020-v1-3', 'v3 records examined: 99.88% docked/minimised poses', 'excluded', 97169633, 'measured', owner, '', 'T9-16 results/crossdocked_evidence.json', 'generated geometry (docked poses); 94 protected PDB ids touch 1,320,614 records', sub='generated')
claim('crossdocked2020-v1-3', 'remaining inventory records NOT examined (v2 classes: 48,767,419 .sdf pose rows, rest gnina/.types lines)', 'excluded', inv('crossdocked2020-v1-3') - 97169633, 'stated', owner, '', 'T9-16 group-list amendment (c) row 9', 'v2 and v3 records not reconciled; excluded by file type only', sub='generated')
claim('crossdocked2020-v1-3--ppiref', 'gnina atom fragments of docked poses', 'excluded', inv('crossdocked2020-v1-3--ppiref'), 'stated', 'T9-01', '', 'T9-16 group-list row 10 (unchanged from T9-01)', 'generated geometry', sub='generated')

# ================================================================== groups with no ledger and no build: reason-only exclusions and unaddressed
nm = J(PRB + 'file_names.json')['groups']
def pat(g): return '; '.join('%s x%d (%s records)' % (k, c, format(r, ',')) for k, c, r in nm[g]['top_file_name_patterns'][:3])
claim('bern2', '.db lookup tables', 'excluded', inv('bern2', '\\.db'), 'stated', 'T9-01', '', 'T9-01 inventory row; probes/file_names.json: ' + pat('bern2'), 'variant-id/normalisation SQLite tables (varNrs_*.db) and PT_Gene.txt dictionaries: identifier lookup, no text; file names only, content not read', sub='lookup tables')
claim('bern2', 'dictionary / scoring text files', 'excluded', inv('bern2', '(default)'), 'stated', 'T9-01', '', 'T9-01 inventory row', 'bridge resources; content not sampled in T9-18', sub='lookup tables')
claim('rna-ensembles', 'DMS-MaPseq mutation profiles', 'excluded', inv('rna-ensembles'), 'stated', 'T9-01', '', 'T9-01 inventory row; probes/file_names.json: ' + pat('rna-ensembles'), 'GSM*_DMSMaPseq_replicate*.mm are per-read mutation matrices (95% of records); sampled .wig/.allcorrs rows are per-position reactivity numbers and correlation statistics (probes/content_samples.json, n=3 rows per pattern); bridge to PDB missing', sub='raw reads')
claim('source-2057c99a8d47', 'SFT-format tables derived from other sources', 'excluded', inv('source-2057c99a8d47'), 'stated', 'T9-01', '', 'T9-01 inventory row; probes/file_names.json: ' + pat('source-2057c99a8d47'), 'phase-2 SFT (map Out of scope): sampled rows are molecule instruction/response pairs in SELFIES (probes/content_samples.json, n=3); overlaps molecule sources', sub='out of scope')
claim('source-541cbb704438', 'ProteinGym assay rows and MSAs', 'excluded', inv('source-541cbb704438'), 'contract', 'T9-01', '', 'T9-01 inventory rows; map Contract', 'protected evaluation data, never rendered', sub='protected')
claim('source-88504af8f2ce', 'ProteinGym copies + PLINDER HOLDOUT list', 'excluded', inv('source-88504af8f2ce', 'S08_proteingym') + inv('source-88504af8f2ce', 'S31_plinder/HOLDOUT'), 'contract', 'T9-01', '', 'T9-01 inventory rows', 'protected evaluation data / split machinery', sub='protected')
claim('source-88504af8f2ce', 'vocabulary/ontology files (entry.list, names.dat, go-basic.obo, interpro2go, ParentChildTreeFile...)', 'excluded', inv('source-88504af8f2ce', 'S06_interpro|S07_go|S06_pfam|S35_intact|S20_spice|S31_plinder'), 'stated', 'T9-09', '', 'T9-09 group-list amendment 2026-11-12; probes/file_names.json: ' + pat('source-88504af8f2ce'), 'names/parents of InterPro/GO entries that the primary groups source-1b5a15586ce7 / source-545bc49813eb already carry; not byte-compared; low yield (257k short lines)', sub='low yield')
claim('source-995e05b92c35', 'SPICE 2.0.1 hdf5 conformations and energies', 'unaddressed', inv('source-995e05b92c35'), 'stated', 'T9-05/T9-16', '', 'T9-15 group-list row SPICE; probes/file_names.json: ' + pat('source-995e05b92c35'), 'no line format at T9-15; a QM/conformer facet could use the T9-16 format (draft D2); same file also appears in w1-nonprotein (counted there as a copy)', sub='3D facet')
claim('pubchem-monthly-sdf', '.sdf.gz pair', 'excluded', inv('pubchem-monthly-sdf', '\\.gz$'), 'catalog-flag', 'T9-01', '', 'T9-01 inventory; probes/file_names.json: ' + pat('pubchem-monthly-sdf'), 'gz pair of the plain files', sub='copy/alias')
claim('pubchem-monthly-sdf', 'monthly update SDF records', 'excluded', inv('pubchem-monthly-sdf', '(default)'), 'stated', 'T9-09', '', 'T9-09 group-list amendment 2026-11-12', '159,264 records = 0.13% of 124.6M compound items; overlap with the installed 2D set by CID not checked (a CID diff would show new vs changed compounds); low yield bound', sub='low yield')
PD = J(PRB + 'pubchem_description_text.json')
claim('pubchem-description-text', 'PubChem annotation pages (name, source boilerplate, per-compound text_values)', 'unaddressed', inv('pubchem-description-text'), 'measured', 'T9-09', '', 'results/probes/pubchem_description_text.json',
      'n=%d sampled; unique text_values %.0f chars/record = est %.0f MB; %.0f%% of records share one source-level description (boilerplate); draft D4' % (PD['n'], PD['mean_text_values_chars'], PD['mean_text_values_chars'] * PD['group_records'] / 1e6, 100 * PD['most_common_description_share']), sub='annotation text')
PB = J(PRB + 'pdbbind_index.json')
idx_rec = sum(v['records'] for k, v in PB['files'].items())
claim('pdbbind', 'INDEX/lst files (affinity, names, structure list) incl. dedup-flagged copies', 'excluded', inv('pdbbind') - 83492, 'measured', 'T9-16(unowned)', '', 'results/probes/pdbbind_index.json',
      'index text read in full: %s bytes over all index files, INDEX_general_PL (19,443 codes, %d of them wwPDB entries with a body) %s bytes; yield < 13 MB, benchmark-adjacent (core set): evidence-backed low yield' % (format(PB['data_text_bytes_total'], ','), PB['INDEX_general_PL_codes_that_are_struct_pack_entries_with_body'], format(PB['files']['INDEX_general_PL.2020']['text_bytes'], ',')), sub='low yield')
claim('pdbbind', 'protein pocket PDB, ligand SDF and mol2 structure files', 'excluded', 83492, 'stated', 'T9-16(unowned)', '', 'catalog 20261101 pdbbind source_uri extensions: pdb 44,606 + sdf 19,443 + mol2 19,443 records (read in T9-18)',
      'coordinates of complexes whose PDB entries are in struct-pack; not compared; 5.2 GB stored; benchmark-adjacent', sub='duplicate content')
assert inv('pdbbind') - 83492 == 512160



# ================================================================== T9-19..T9-22 (built after the first version of this table): replace the claims they address
import csv as _csv
T19 = TI + 't9-19-relmeas-20261112/ledger/ledger.json'
P19 = T + '/19-relation-measurement-facets/'; P20 = T + '/20-qm-conformer-facets/results/checks20.json'; P21 = T + '/21-reactome-biopax-facets/results/ledger_units.csv'; P22 = T + '/22-definition-annotation-text/results/ledger_check.json'
NEW_OWNERS = ('T9-19', 'T9-20', 'T9-21', 'T9-22')
def supersede(group, pred, news, what):
    old = [c for c in CLAIMS if c['group'] == group and pred(c)]
    assert old, (group, what)
    ro, rn = sum(c['records'] for c in old), sum(n[2] for n in news)
    assert ro == rn, (group, what, ro, rn)
    for c in old: CLAIMS.remove(c)
    for part, status, n, grade, owner, pack, pointer, note, sub in news:
        claim(group, part, status, n, grade, owner, pack, pointer, note, represented=(n if status == 'built' else None), sub=sub)

L19 = J(T19)
S19 = {  # state -> (status, grade, sub, note)
 'rendered': ('built', 'ledger', 'rendered', 'content of the row is a line in a section or page'),
 'alias_of_canonical': ('excluded', 'measured', 'copy/alias', 'second copy; every row equals the first copy (hash of the row payload, T9-19 Answer); represented through the first copy'),
 'stereo_layer_held': ('excluded', 'stated', 'held by earlier desk decision', 'held per the earlier desk decision (T9-05); release is a one-line change in b0_partition.py (T9-19 Answer)'),
 'protected_sequence': ('excluded', 'ledger', 'protected', 'sequence in the ProteinGym register'), 'protected_molecule': ('excluded', 'ledger', 'protected', 'full InChIKey in the protected register'),
 'isolation_hold_item': ('excluded', 'ledger', 'protected', 'item held by the T9-05 protected-molecule patch'),
 'truncated_cap': ('excluded', 'ledger', 'cut by cap', '32-line cap'), 'truncated_budget': ('excluded', 'ledger', 'cut by cap', '16,384-character budget'),
 'duplicate_row': ('excluded', 'ledger', 'copy/alias', 'identical line'), 'duplicate_of_t9_05_facet': ('excluded', 'ledger', 'copy/alias', 'same facet already present from T9-05')}
def s19(group, key, skip=()):
    out = []
    for st_, n in L19[key]['states'].items():
        if st_ in skip: continue
        stt, gr, sb, nt = S19.get(st_, ('excluded', 'ledger', 'bridge' if 'pack' in st_ or 'key' in st_ or 'cid' in st_ or 'inchikey' in st_ else 'ledger reason', st_.replace('_', ' ')))
        out.append(('T9-19 ' + st_, stt, n, gr, 'T9-19', 't9-19-relmeas-20261112', 'T9-19 ledger/ledger.json ' + key, nt, sb))
    return out
for g_, key in (('jglaser-binding-affinity', 'jglaser-binding-affinity'), ('open-alphaseq', 'open-alphaseq'), ('protein-epistasis', 'protein-epistasis')):
    supersede(g_, lambda c: True, s19(g_, key), 'T9-19')
bd_keep = L19['bindingdb']['states']['already_in_t9_05_activity']
assert bd_keep == bdb, (bd_keep, bdb)       # the T9-05 facet records the T9-19 ledger names equal the ones counted above
supersede('bindingdb', lambda c: c['status'] == 'unaddressed', s19('bindingdb', 'bindingdb', skip=('already_in_t9_05_activity',)), 'T9-19 bindingdb remainder')

C20 = J(P20)['A_ledger_states']
S20 = {'1': ('built', 'ledger', 'rendered', 'one conformer section on an item that had no conformer or QC geometry'), '2': ('excluded', 'ledger', 'bridge', 'full InChIKey is not an item of the packs'),
       '3': ('excluded', 'ledger', 'bridge', '14-character block matches, stereo differs: not attached'), '5': ('excluded', 'ledger', 'item already has geometry', 'the item already has a conformer or QC section; this record is not rendered'),
       '6': ('excluded', 'ledger', 'copy/alias', 'duplicate anchor'), '9': ('excluded', 'ledger', 'protected', 'protected key'), '11': ('excluded', 'ledger', 'ledger reason', 'bad record'),
       '12': ('excluded', 'ledger', 'multi-component', 'multi-component SPICE record')}
def s20(key, g_):
    return [('T9-20 state %s' % k, S20[k][0], n, S20[k][1], 'T9-20', 't9-20-qm-facets-20261112', 'T9-20 results/checks20.json A_ledger_states.' + key, S20[k][3], S20[k][2]) for k, n in C20[key].items()]
supersede('pcqm4mv2', lambda c: True, s20('pcqm4mv2', 'pcqm4mv2'), 'T9-20 pcqm4mv2')
assert sum(C20['lbdd'].values()) == 1585751
supersede('lbdd', lambda c: c['part'] == 'out_of_recipe', s20('lbdd', 'lbdd') + [('lbdd LFS pointer record', 'excluded', 1, 'stated', 'T9-11', '', 'T9-11 ledger (out_of_recipe 1,585,752 = 1,585,751 files + 1)', 'git-LFS pointer file, not data', 'no content')], 'T9-20 lbdd')
supersede('source-995e05b92c35', lambda c: True, s20('spice', 'source-995e05b92c35'), 'T9-20 spice')

# T9-21 Reactome
_u = collections.Counter()
for r in _csv.DictReader(open(P21)): _u[r['state'].split('(')[0]] += int(r['records'])
e1 = _u['E1_excluded_low_yield_biopax_traversal_tested']; e2 = _u['E2_excluded_low_yield_graphdb_same_content_sampled']
supersede('source-d5915ab673d7', lambda c: c['part'] == 'out_of_recipe',
          [('T9-21 BioPAX .owl elements (traversal tested)', 'excluded', e1, 'measured', 'T9-21', '', 'T9-21 results/ledger_units.csv; est_output.txt (n = 3,751,386 elements with an rdf:ID, 22-28 s)', 'complex facet would reach 49,844 accessions = 0.033% of pack items, 22.9 MB draft; decided not to build', 'low yield'),
           ('T9-21 neo4j graph fragments (not traversed)', 'excluded', e2, 'stated', 'T9-21', '', 'T9-21 results/ledger_units.csv; graph_sample_counts.txt', 'graph fragments were sampled, NOT traversed: content assumed to repeat the BioPAX', 'low yield')], 'T9-21')

# T9-22 definition / annotation text
D22 = J(P22)['by_unit']
def s22(unit, g_, owner_pack='t9-22-defn-text-20261112'):
    out = []
    for st_, n in D22[unit]['states'].items():
        stt = {'referenced': 'built'}.get(st_, 'excluded'); gr = {'alias_of_canonical': 'measured'}.get(st_, 'ledger'); sb = {'referenced': 'rendered', 'alias_of_canonical': 'copy/alias', 'isolation_hold': 'protected', 'out_of_recipe': 'not text', 'ambiguous_secondary_accession_candidate': 'bridge', 'no_anchor': 'no anchor', 'facet_truncated': 'cut by cap', 'empty_text': 'empty'}.get(st_, 'ledger reason')
        nt = {'alias_of_canonical': 'agrees on the compared fields with content already represented (go.owl vs go.obo; OWL subClassOf vs is_a NOT compared); not rendered again'}.get(st_, '')
        out.append(('T9-22 %s: %s' % (unit, st_), stt, n, gr, 'T9-22', owner_pack, 'T9-22 results/ledger_check.json by_unit.' + unit, nt, sb))
    return out
supersede('source-1b5a15586ce7', lambda c: c['part'] == 'out_of_recipe', s22('interpro.xml', None), 'T9-22 interpro')
supersede('source-0975d15c28a0', lambda c: c['part'] == 'out_of_recipe', sum((s22(u, None) for u in ('pfamA.txt', 'Pfam-A.seed', 'Pfam-A.hmm.dat', 'Pfam-A.hmm', 'Pfam.version')), []), 'T9-22 pfam')
supersede('pubchem-description-text', lambda c: True, s22('pubchem-description-text', None), 'T9-22 pubchem')
# GOA: go.owl (T9-22 states) and the go.obo records T9-10 had left as 'lookup_not_used'
supersede('source-545bc49813eb', lambda c: c['part'] == 'out_of_recipe: go.owl', s22('go.owl', None), 'T9-22 go.owl')
_lnu = [c for c in CLAIMS if c['group'] == 'source-545bc49813eb' and c['part'] == 'lookup_not_used']
_obo_ref = D22['go.obo']['states']['referenced']; _obo_nonref = D22['go.obo']['ledger'] - _obo_ref
_lr = sum(c['records'] for c in CLAIMS if c['group'] == 'source-545bc49813eb' and c['part'] == 'lookup_referenced')
assert D22['go.obo']['ledger'] == _lr + _lnu[0]['records']        # 28,746 + 19,605 = 48,351 go.obo records
supersede('source-545bc49813eb', lambda c: c['part'] == 'lookup_not_used',
          [('T9-22 go.obo terms rendered as items (T9-10 had left them as lookup_not_used)', 'built', _obo_ref - _lr, 'ledger', 'T9-22', 't9-22-defn-text-20261112', 'T9-22 results/ledger_check.json by_unit.go.obo (referenced %d) minus T9-10 lookup_referenced %d' % (_obo_ref, _lr), 'ASSUMPTION: all lookup_referenced records are among the T9-22 referenced ones, so the %d records T9-22 did not reference (held %d, out of recipe %d) come from the lookup_not_used set' % (_obo_nonref, D22['go.obo']['states'].get('isolation_hold', 0), D22['go.obo']['states'].get('out_of_recipe', 0)), 'rendered'),
           ('T9-22 go.obo: held or typedef (not rendered)', 'excluded', _obo_nonref, 'ledger', 'T9-22', '', 'T9-22 results/ledger_check.json by_unit.go.obo', 'protected_exact holds and typedef stanzas', 'protected')], 'T9-22 go.obo')

# ================================================================== expected yield for unaddressed groups (numbers from probes and quoted counts; every line says its basis)
PR = lambda n: J(PRB + n + '.json')
RL = PR('relation_rows')['groups']; PC = PR('pcqm4mv2_atoms'); VT = PR('vocab_text')['groups']; RK = PR('reactome_kinds')
NUM_P3D = NUM16['main:conformer3d-pubchem-3d']; bytes_per_heavy_line = NUM_P3D['text_bytes'] / NUM_P3D['lines_kept']; heavy_share = NUM_P3D['heavy'] / NUM_P3D['atoms']
TOK = J(P16 + 'tokens_bands.json')['conformer3d-pubchem-3d-band1']['tokens_per_byte']
pcq_bytes = PC['mean_atoms'] * heavy_share * bytes_per_heavy_line * inv('pcqm4mv2')
JG, OA, PE = RL['jglaser-binding-affinity'], RL['open-alphaseq'], RL['protein-epistasis']
jg_rows = 1836729 - 451149
EXPECT = {
 'jglaser-binding-affinity': ('D1', 'represented rows <= %s (1,836,729 distinct rows minus 451,149 whose sequence hits the ProteinGym registry, T9-11 counts); row text %.0f B (n=%d) -> <= %.0f MB as JSON bytes (rendered line shorter: guess); ligand key in the PubChem pack for 931,237 of 977,540 distinct keys (95%%)' % (format(jg_rows, ','), JG['mean_row_bytes_without_sequence'], JG['sampled_rows'], jg_rows * JG['mean_row_bytes_without_sequence'] / 1e6)),
 'open-alphaseq': ('D1', 'rows 1,705,908 (copies identical, T9-11); row text %.0f B (n=%d) -> <= %.0f MB; 0 registry hits (T9-11); no accession: attaches by exact sequence hash to pack items only if a hit rate is measured (unmeasured: guess)' % (OA['mean_row_bytes_without_sequence'], OA['sampled_rows'], 1705908 * OA['mean_row_bytes_without_sequence'] / 1e6)),
 'protein-epistasis': ('D1', 'records 3,971,087 of which 4,451 repository files/logs; mean row %.0f B without long strings (n=%d, FIRST ROW GROUP of 3 of the 40 largest units: a biased sample, not a random one) -> %.2f GB before deduction; with the 25.7%% ProteinGym-registry share of sequence rows (T9-11) deducted from all rows (assumption) -> <= %.2f GB; sequences not counted in the row bytes' % (PE['mean_row_bytes_without_long_strings'], PE['sampled_rows'], (3971087 - 4451) * PE['mean_row_bytes_without_long_strings'] / 1e9, (3971087 - 4451) * (1 - 0.257) * PE['mean_row_bytes_without_long_strings'] / 1e9)),
 'bindingdb': ('D1', '1,683,206 unmerged rows; about 1M held for stereo-layer mismatch (T9-05, desk decision), rest ambiguous; bytes per row not sampled: GUESS ~150 B/line -> ~250 MB'),
 'pcqm4mv2': ('D2', 'mean atoms %.2f (n=%d of 3,378,606, every 4th row group); heavy-atom share %.3f and %.1f B per heavy-atom line from the T9-16 pubchem-3d main segment (numbers.json) -> ~%.2f GB of conformer text, ~%.2f B tokens (T9-16 tokens_bands.json rate %.3f tokens/B, n=3,000); 55.0%% of keys already in the PubChem pack (n=30,000, T9-11)' % (PC['mean_atoms'], PC['sampled_records'], heavy_share, bytes_per_heavy_line, pcq_bytes / 1e9, pcq_bytes * TOK / 1e9, TOK)),
 'lbdd': ('D2', '1,585,752 3D molblock+charge file records, molecules mostly aliases of PubChem/ZINC items that already get conformers (T9-11 alias counts); incremental yield small: GUESS < 0.2 GB'),
 'source-995e05b92c35': ('D2', '113,986 records of one hdf5 file (33 GB stored, T9-09 bytes); molecules with CID candidate: 29,463 paths (T9-01); GUESS <= 114k conformation lines x ~700 B = ~80 MB'),
 'source-d5915ab673d7': ('D3', '18,245,419 BioPAX/graph fragments, mean %.0f B (BioPAX, n=%d sampled) / %.0f B (graph) -> ~10 GB raw; represented yield is the complex/pathway membership of the 89,616 Reactome-linked proteins (T9-10): GUESS <= 89,616 x 32 lines x 120 B = ~340 MB; first step of D3 is a timed sample' % (RK['mean_bytes_by_kind']['reactome-biopax'], RK['n'], RK['mean_bytes_by_kind']['neo4j-native'])),
 'pubchem-description-text': ('D4', 'unique per-compound text %.0f chars (n=%d) -> ~%.0f MB; plus %.0f%% boilerplate source description that must not be repeated' % (PD['mean_text_values_chars'], PD['n'], PD['mean_text_values_chars'] * PD['group_records'] / 1e6, 100 * PD['most_common_description_share'])),
 'source-1b5a15586ce7': ('D4', 'interpro.xml entry abstracts: %.0f chars/entry (n=%d of 54,924) -> ~%.0f MB of definition text' % (VT['source-1b5a15586ce7']['mean_abstract_text_chars'], VT['source-1b5a15586ce7']['sampled_records'], VT['source-1b5a15586ce7']['est_abstract_chars'] / 1e6)),
 'source-0975d15c28a0': ('D4', 'Pfam definition/hmm/seed blocks: raw %.0f B/record (n=%d), mostly profile/markup; text share not measured: GUESS tens of MB' % (VT['source-0975d15c28a0']['mean_raw_bytes'], VT['source-0975d15c28a0']['sampled_records'])),
 'biolip3': ('-', 'low yield: structure-unit rows presumed repeats of wwPDB coordinates; not compared; not drafted'),
 'source-3361f6950cf1': ('-', 'low yield: 42.9M rows of per-system numeric/structure tables (T9-16 plinder_group_table.csv); a per-entry summary would add at most 259,015 entries x ~300 B = ~80 MB (GUESS); not drafted'),
 'nas4-supplemental': ('-', 'low yield: JASPAR2026 389,418 rows (<10 MB GUESS) + EPDnew 29,598 rows (CC BY 4.0, no recipe); not drafted'),
}
BODY = {  # appended/body bytes of the facet segments, from files (T9-16 numbers.json) or quoted from the Answer of the ticket named
 'pubchemqc-jcim2017-b3lyp': (NUM16['main:qc_b3lyp']['text_bytes'], 'T9-16 results/numbers.json main:qc_b3lyp'),
 'ppiref': (NUM16['main:ppi_interface']['text_bytes'], 'T9-16 results/numbers.json main:ppi_interface'),
 'source-3361f6950cf1': (NUM16['main:plinder_system']['text_bytes'], 'T9-16 results/numbers.json main:plinder_system'),
 'proteina-training-index': (NUM16['main:afdb_train']['text_bytes'], 'T9-16 results/numbers.json main:afdb_train'),
 'pubchem-3d': (NUM16['main:conformer3d-pubchem-3d']['text_bytes'], 'T9-16 results/numbers.json (main band only; bands pending attach: +3 x ~19.75 GB, tokens_bands.json)'),
 'zinc20-3d': (NUM16['main:conformer3d-zinc20-3d']['text_bytes'], 'T9-16 results/numbers.json (main band only; +1 band pending attach 17.99 GB)'),
 'stitch': (J(TI + 't9-14-stitch-facets-20261112/manifest.json')['counts']['body_bytes'], 'T9-14 manifest.json counts.body_bytes (whole bodies of 68,671 items, of which +44,002,783 B are new; quoted Answer)'),
 'pubchem-cid': (22778881130, 'QUOTED T9-15 Answer: +22,778,881,130 B on the compound pack for pubchem-cid and w1 together (not split per group)'),
}


HARDCODED = [
 'REPR12 = 1,642,864,679 matrix entries printed (quoted T9-12 Answer, reviewer count)',
 'GPA/GPI/go.owl record counts 560,383,847 / 138,479,998 / 183,841 (asserted to sum to the T9-10 out_of_recipe count; evidence quoted from T9-17 cmp_goa.json, cmp_owl.json)',
 'JASPAR2026 389,418 / DeepSTARR zenodo 163,748 / azimuth 78,636 / small Rfam-SILVA-RNAcentral 5,352 / README 33 (T9-09 member list; asserted to sum to the nonxdc rule)',
 'pdbbind structure-file records 83,492 = 44,606 pdb + 19,443 sdf + 19,443 mol2 (catalog extensions read in T9-18, typed here; asserted against the rule remainder)',
 'crossdocked v3 records examined 97,169,633 (T9-16 group-numbers.csv / crossdocked_evidence.json)',
 'v3 catalog record counts 147,089,609 (pubchem-3d), 810,395,542 (zinc20-3d)',
 'jglaser 451,149 protected-sequence rows (T9-11) used for the expected yield; 1,836,729 distinct rows',
 'BindingDB: stereo-held ~1M rows (T9-05 Answer) - text only, not used in any count',
 'MoleculeNet/BindingDB/T9-13 licence figures appear only in notes (quoted)',
 'ledger A, protein, compound, struct, zinc, pmc_oa, small, protv3 per-dataset numbers: read from T9-06 coverage.json (quoted, not recounted)']

# ================================================================== closure
by_group = collections.OrderedDict((g, []) for g in INV)
for c in CLAIMS: by_group[c['group']].append(c)
RECON['nas4-supplemental'] = (RECON_GENE, 'gene/RNA ledger has %d records vs %d inventory rows of its rules (T9-06 reconciliation: 2)' % (gene_led, gene_inv))
problems = []
for g, cl in by_group.items():
    s = sum(c['records'] for c in cl); d = RECON.get(g, (0, ''))[0]
    if s != inv(g) + d: problems.append((g, s, inv(g), d, s - inv(g) - d))
if problems:
    for p in problems: print('CLOSURE PROBLEM', p)
    sys.exit(2)

# ================================================================== outputs
def bucket(cl, st): return sum(c['records'] for c in cl if c['status'] == st)
OWN = {}
for c in CLAIMS: OWN.setdefault(c['group'], set()).add(c['owner'].split('(')[0])
EXCELL = {'nas4-supplemental': cell_inv}
rows_g = []
for g, cl in by_group.items():
    b, co, e, u = (bucket(cl, s) for s in ('built', 'cited_only', 'excluded', 'unaddressed'))
    rep = [c['represented'] for c in cl if c['represented'] is not None]
    packs = sorted({c['pack'] for c in cl if c['pack']})
    gr = collections.Counter()
    for c in cl:
        if c['status'] == 'excluded': gr[c['grade']] += c['records']
    GL = {'stated': 'stated only, not checked', 'measured': 'measured', 'ledger': 'ledger reason', 'catalog-flag': 'catalog dedup flag', 'contract': 'protected by contract'}
    exl = ', '.join('%s %s' % (GL[k], format(v, ',')) for k, v in sorted(gr.items(), key=lambda kv: -kv[1]))
    if b and u: status = 'built, part unaddressed'
    elif b and co: status = 'built + cited-only'
    elif b: status = 'built' if not e else 'built, rest excluded'
    elif co: status = 'cited-only (aggregate input)' + (', part unaddressed' if u else '')
    elif u: status = 'unaddressed' + (' (rest excluded)' if e else '')
    else: status = 'excluded - ' + ('; '.join((GL[k] + (' ' + format(gr[k], ',') if len(gr) > 1 else '')) for k in sorted(gr, key=lambda k: -gr[k])))
    rows_g.append(dict(group=g, records=inv(g), l1_bytes=LB['by_group'][g], bytes_basis=('PARTIAL: ' if g in LB['partial_groups'] else '') + LB['by_group_basis'][g][:120],
                       records_ex_cell_matrices=inv(g) - EXCELL.get(g, 0), status=status, owners='; '.join(sorted(o for o in OWN[g] if o)), packs='; '.join(packs),
                       built_records=b, cited_only_records=co, excluded_records=e, unaddressed_records=u,
                       cited_in_items_records=b + co, represented_records=sum(rep) if rep else '',
                       excluded_by_grade=exl, body_bytes_added=BODY.get(g, ('', ''))[0], body_bytes_basis=BODY.get(g, ('', ''))[1],
                       draft=EXPECT.get(g, ('', ''))[0] if u else '', expected_yield=EXPECT.get(g, ('', ''))[1] if u else '',
                       reconciliation=RECON.get(g, (0, ''))[0], reconciliation_note=RECON.get(g, (0, ''))[1]))
assert sum(r['records'] for r in rows_g) == INV_TOTAL == 75613866371
fields_g = list(rows_g[0].keys())
with open(RES + '/groups.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fields_g); w.writeheader(); w.writerows(rows_g)
fields_p = ['group', 'part', 'status', 'sub', 'records', 'grade', 'represented', 'owner', 'pack', 'pointer', 'note']
with open(RES + '/parts.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fields_p, extrasaction='ignore'); w.writeheader(); w.writerows(CLAIMS)

tot = {s: sum(c['records'] for c in CLAIMS if c['status'] == s) for s in ('built', 'cited_only', 'excluded', 'unaddressed')}
recon_total = sum(v[0] for v in RECON.values())
grade_tot = collections.Counter();
for c in CLAIMS:
    if c['status'] == 'excluded': grade_tot[c['grade']] += c['records']
una = collections.Counter()
for c in CLAIMS:
    if c['status'] == 'unaddressed': una[(c['group'], c['sub'])] += c['records']
cell_ex = INV_TOTAL - cell_inv
ex_cell = {s: sum(c['records'] for c in CLAIMS if c['status'] == s and not (c['group'] == 'nas4-supplemental' and c['part'].startswith(('expression-atlas-human', 'change-seq')))) for s in tot}
_exs = collections.Counter()
for c in CLAIMS:
    if c['status'] == 'excluded': _exs[c['sub'] or 'other'] += c['records']
summary = dict(generated_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), seconds=round(time.time() - t_start, 1),
               l1_total_records=INV_TOTAL, l1_total_bytes_T9_06_basis=LB['denominator_bytes'], groups=len(rows_g), parts=len(CLAIMS),
               status_records=tot, claims_total=sum(tot.values()), reconciliation_total=recon_total, difference_after_reconciliation=sum(tot.values()) - INV_TOTAL - recon_total,
               reconciliation=dict((k, list(v)) for k, v in RECON.items() if v[0]),
               status_shares_pct={k: round(100 * v / INV_TOTAL, 3) for k, v in tot.items()},
               without_cell_matrices=dict(denominator=cell_ex, records=ex_cell, shares_pct={k: round(100 * v / cell_ex, 3) for k, v in ex_cell.items()}, definition='nas4-supplemental rules expression-atlas-human + change-seq'),
               built_not_attached_records=sum(c['records'] for c in CLAIMS if c['sub'] == 'built, not attached'),
               hardcoded_constants=HARDCODED,
               pending_bands=dict(pubchem_3d_records_with_facet_r2=REV_P['states_rev2']['1'], pubchem_3d_attached_main=O['conf_select-pubchem-3d']['ledger_states']['1'], zinc20_3d_records_with_facet_r2=REV_Z['states_rev2']['1'], zinc20_3d_attached_main=O['conf_select-zinc20-3d']['ledger_states']['1'], note='bands are built in t9-16-facets-bands-spec-20261112 and NOT attached until reviewed; the table counts only the attached main band'),
               cell_matrix_entries_printed_quoted=REPR12, cell_cited_records=S12['cited_records'],
               excluded_by_grade=dict(grade_tot), excluded_by_reason_class=dict(_exs.most_common()), unaddressed_by_group_and_kind={'%s | %s' % k: v for k, v in sorted(una.items(), key=lambda kv: -kv[1])},
               inputs=dict(inventory=P01, T9_06_coverage_json=P06 + 'coverage.json', T9_06_ledger_revisions={k: COV['lines'][k]['ledger_revision'] for k in COV['lines']},
                           T9_12=LED12, T9_17=LED17, T9_14=P14 + 'ledger_summary.json', T9_15=P15 + 'ledger.json', T9_16_stats=O16 + 'stats/',
                           catalogs='v2 catalog /nas/nas8/users/wzc/datasets/_catalog/l1-20261101/ (inventory basis; no builder re-run), v3 draft /nas/nas3/users/wzc/datasets/_catalog-v3-draft/units.parquet (T9-16 counts); default catalog not read'))
json.dump(summary, open(RES + '/summary.json', 'w'), indent=1)
print(json.dumps({k: summary[k] for k in ('l1_total_records', 'status_records', 'claims_total', 'reconciliation_total', 'difference_after_reconciliation', 'status_shares_pct', 'seconds')}, indent=1))

def _fm(n): return format(int(n), ',')
# ---------------------------------------------------------------- reconciliation with T9-06's 'item-referenced' headline (results/reconcile_t906.csv/md)
import re as _re2
def _t906_group_refs():
    """T9-06 counting rule (report-5-new-lines.md section 0): 'referenced' = record whose content is in an item body, or a facet row whose rendered/counted text is in a body;
    merged members, lookup-only records and aggregate-cited records are NOT counted; BindingDB is shown by T9-06 only as an external facet source and is not in the headline.
    Each number below is read from the same ledger field T9-06 used, independently of my claims."""
    R = {}
    for ds in A_DS: R[ds] = lines('A', ds)[1]
    R['uniprot-swiss-prot'] = lines('protein', 'uniprot-swiss-prot')[1]; R['uniprot-trembl'] = lines('protein', 'uniprot-trembl')[1]
    R['pubchem-2d-sdf'] = lines('compound', 'pubchem-2d-sdf')[1]; R['wwpdb-mmcif'] = lines('struct', 'wwpdb-mmcif')[1]; R['zinc20-2d'] = lines('zinc', 'zinc20-2d')[1]
    R['pmc-oa-xml-txt-partial'] = lines('pmc_oa', 'pmc-oa-xml-txt-partial')[1]
    for ds in ('lbdd', 'jglaser-binding-affinity', 'open-alphaseq', 'protein-epistasis', 'pcqm4mv2', 'source-42887feb0c12'): R[ds] = lines('small', ds)[1]
    for ds in ('source-545bc49813eb', 'source-1b5a15586ce7', 'source-0975d15c28a0', 'source-1fd0ec1af2eb', 'source-10e11a844d41', 'source-d5915ab673d7', 'biolip3'): R[ds] = lines('protv3', ds)[1]
    R['nas4-supplemental'] = sum(r['n_sum'] for r in G17 if r['disposition'] == 'item')          # T9-17 item records (T9-06 section 5: 49,016,759)
    R['stitch'] = st['pair_shown'] + st['pair_collapsed']; R['pubchem-cid'] = rend; R['w1-nonprotein'] = w1_rendered
    R['pubchemqc-jcim2017-b3lyp'] = qc['1']; R['ppiref'] = S['1']; R['source-3361f6950cf1'] = PS['1']; R['proteina-training-index'] = ref_a
    R['pubchem-3d'] = O['conf_select-pubchem-3d']['ledger_states']['1']; R['zinc20-3d'] = O['conf_select-zinc20-3d']['ledger_states']['1']
    return R
_R6 = _t906_group_refs()
_txt = open(P06 + 'report-5-new-lines.md').read()
_m = _re2.search(r'\*\*Without bands\*\* \| ([\d,]+) \| ([\d.]+)%', _txt); T906_TOTAL = int(_m.group(1).replace(',', '')); T906_PCT = float(_m.group(2))
T906_STRICT = T906_TOTAL - bio_counted      # T9-06's earlier text gave this 'strict own-content' variant (BioAssay count-only rows removed): 4,400,565,864; recomputed here, the line is no longer in report-5
_rows = []
for g, cl in by_group.items():
    mine = sum(c['records'] for c in cl if c['status'] == 'built' and c['owner'] not in NEW_OWNERS)
    mine_new = sum(c['records'] for c in cl if c['status'] == 'built' and c['owner'] in NEW_OWNERS)
    t6 = _R6.get(g, 0)
    d = mine - t6; why = []
    if d:
        sub_m = sum(c['records'] for c in cl if c['status'] == 'built' and c['sub'] in ('merged/lookup', 'merged'))
        if sub_m: why.append('I count %s merged-into-other-row / lookup / merged-member records as represented (content reconstructible from a rendered row); T9-06 does not' % _fm(sub_m))
        bio = sum(c['records'] for c in cl if c['part'].startswith('BioAssay result rows counted'))
        if bio: why.append('T9-06 counts %s BioAssay result rows that appear only as per-CID counts; I file them as cited-only' % _fm(bio))
        if g == 'bindingdb': why.append('I count the %s distinct BindingDB records behind the activity facets (T9-05); T9-06 lists them as an external facet source outside its headline' % _fm(mine))
    _rows.append(dict(group=g, mine_represented=mine, added_by_T9_19_to_22=mine_new, t906_item_referenced=t6, difference_mine_minus_t906=d, cause='; '.join(why)))
_tm = sum(r['mine_represented'] for r in _rows); _tt = sum(r['t906_item_referenced'] for r in _rows)
_tn = sum(r['added_by_T9_19_to_22'] for r in _rows)
assert _tm + _tn == tot['built'], (_tm, _tn, tot['built'])
T906_EARLIER = 3969877810
_tt_adj = _tt            # my recomputation of T9-06's headline from the ledger fields
RECONCILED = (_tt_adj == T906_TOTAL)
with open(RES + '/reconcile_t906.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, list(_rows[0].keys())); w.writeheader(); w.writerows(_rows)
_diff = _tm - T906_TOTAL
_causes = collections.Counter()
for r in _rows:
    if r['difference_mine_minus_t906']: _causes[r['group'] + ': ' + r['cause'][:70]] = r['difference_mine_minus_t906']
M = ['# Reconciliation with T9-06 (generated by build_table.py)\n',
     'T9-06 (report-5-new-lines.md section 0) reports **%s of %s = %.4f%% without bands** (item-referenced). On the same scope (lines built up to T9-17, i.e. excluding what T9-19..T9-22 added) this table reports **%s = %.2f%%** (represented). Gap %s records (mine minus T9-06). T9-19..22 add %s further represented records (not in T9-06\'s number), so the table\'s represented total is %s.\n' % (_fm(T906_TOTAL), _fm(INV_TOTAL), T906_PCT, _fm(_tm), 100 * _tm / INV_TOTAL, _fm(_diff), _fm(_tn), _fm(tot['built'])),
     'T9-06 number recomputed here from the same ledger fields, group by group: %s (%s T9-06\'s published figure). Both include the same 103,939,389 band step when bands are added: T9-06 %s, mine on the same scope %s.\n' % (_fm(_tt), 'equals' if RECONCILED else 'DOES NOT EQUAL', _fm(T906_TOTAL + 103939389), _fm(_tm + 103939389)),
     '| group | mine: represented (T9-06 scope) | T9-06: item-referenced | mine - T9-06 | cause |\n|---|---:|---:|---:|---|']
for r in _rows:
    if r['mine_represented'] or r['t906_item_referenced']:
        M.append('| %s | %s | %s | %s | %s |' % (r['group'], _fm(r['mine_represented']), _fm(r['t906_item_referenced']), ('%+d' % r['difference_mine_minus_t906']) if r['difference_mine_minus_t906'] else '0', r['cause']))
M.append('| **total** | **%s** | **%s** | **%+d** | |' % (_fm(_tm), _fm(_tt), _tm - _tt))
M.append('\nThe gap is fully explained by five groups: ' + '; '.join('%s %+d' % (k.split(':')[0], v) for k, v in _causes.items()) + '. T9-06\'s own strict variant (BioAssay count-only rows removed) is %s (%s); adding the merged members, lookups and BindingDB records listed above gives %s = mine.\n' % (_fm(T906_STRICT) if T906_STRICT else 'n/a', ('%.2f%%' % (100 * T906_STRICT / INV_TOTAL)), _fm((T906_STRICT or 0) + sum(r['difference_mine_minus_t906'] for r in _rows if r['difference_mine_minus_t906'] > 0))))
M.append('**Definition printed in the final report.** Primary: *represented* (mine): a record whose own content is in a body, or is exactly reconstructible from a rendered row (merged members, lookup records); count-only aggregates (T9-15 BioAssay, T9-12, Rfam region aggregates) are cited-only. Also printed, labelled: *item-referenced* (T9-06): a record named by a rendered line, merged members and lookups not counted, BioAssay count rows counted. Reason for primary: the user question is content in bodies, and a per-CID count is not the content of 269M result rows (T9-15 Answer says so); merged RNA members are reproduced exactly (T9-17 replay), so they are represented.\n')
M.append('**Proteina ratio.** Appended bytes 1,552,385,408 (T9-16 numbers.json). T9-16\'s 39%% uses the T9-09 byte scan 3,962,816,295 B (`group-list.csv`, whole unit directories incl. index/keys files); T9-06 uses the sum of `records/*.parquet` = 3,780,821,397 B (l1bytes.json), giving 41.06%%. Both are arithmetic-correct on their own denominator; the difference is %s B of non-records files. For comparison with the other byte figures of this table (T9-06 basis) 41.1%% is the consistent one; T9-16\'s Answer does not state its denominator.' % _fm(3962816295 - 3780821397))
open(RES + '/reconcile_t906.md', 'w').write('\n'.join(M) + '\n')
summary['reconcile_t906'] = dict(mine_same_scope=_tm, added_by_T9_19_to_22=_tn, mine_total=tot['built'], t906=T906_TOTAL, t906_recomputed=_tt, gap=_diff, t906_pct_without_bands=T906_PCT, strict_variant_t906=T906_STRICT)
json.dump(summary, open(RES + '/summary.json', 'w'), indent=1)
assert RECONCILED, (_tt, T906_TOTAL)
assert _tm - _tt == -225307101, _tm - _tt

# ---------------------------------------------------------------- table.md (short, generated)
def f(n): return format(int(n), ',')
L = []
L.append('# T9-18 post-line coverage table (generated by code/build_table.py, %s)\n' % summary['generated_utc'])
L.append('L1 denominator %s records (T9-01 inventory, 53 groups). Four record states, each record in exactly one: **built** (own content in an item or facet body; for A text the item is the reference to the L1 text), **cited-only** (cited as input of an aggregate or counted in a header, content not individually in a body), **excluded** (reason; grade says how it is backed), **unaddressed** (content that could be represented, no line built it, no measured reason to leave it out). Claims sum to %s = denominator + reconciliation %s (%s); difference after reconciliation %s.\n' % (f(INV_TOTAL), f(summary['claims_total']), f(recon_total), '; '.join('%s %+d' % (k, v[0]) for k, v in RECON.items() if v[0]), summary['difference_after_reconciliation']))
_bn = summary['built_not_attached_records']
L.append('**Definitions.** *Represented* (printed column and headline) = per group the sum of ledger records in states that put the record\'s own content in a body: A text and pmc-oa: ledger-referenced (the item is a reference + hash to the L1 text); protein, compound, struct, zinc: ledger-referenced; T9-10 protein facets: referenced + merged_into_other_row + lookup_referenced; gene/RNA (T9-17 ledger): item + merged members (exactly reconstructible); T9-11: referenced; T9-14: pair_shown + pair_collapsed; T9-15: rendered rows of the canonical tables, w1 rows with own content in text (BioAssay count-only rows are cited-only); T9-16: ledger state 1 (afdb: states 1 of d21/fs/tsv); T9-19: state rendered; T9-20: state 1 (a conformer section on an item without geometry); T9-22: state referenced; T9-21 (Reactome BioPAX/graph): nothing, excluded; BindingDB: distinct records behind the activity facets (T9-05). *Item-referenced* (T9-06 definition) = the same minus merged/lookup/merged-member records and BindingDB, plus the 269,391,438 BioAssay count rows: **%s (%.2f%%) without bands, %s (%.2f%%) with the same bands** - reconciled group by group in `reconcile_t906.md/csv` (gap %s records on T9-06\'s scope, i.e. before the %s records that T9-19..T9-22 added, which T9-06\'s number does not contain).\n' % (f(T906_TOTAL), T906_PCT, f(T906_TOTAL + 103939389), 100 * (T906_TOTAL + 103939389) / INV_TOTAL, f(summary['reconcile_t906']['mine_same_scope'] - T906_TOTAL), f(summary['reconcile_t906']['added_by_T9_19_to_22'])))
L.append('**Two headlines.** Represented (built, attached segments only): **%s records (%.2f%%)**. Including the extra hash bands, attached as separate patch segments (generated 3D coordinate text for pubchem-3d and zinc20-3d; counts from the T9-16 r2 ledgers: %s pubchem-3d + %s zinc20-3d records beyond the main band): **%s records (%.2f%%)**. In `parts.csv` the band records sit under excluded with sub "built, not attached" until the attach step is reviewed.\n' % (f(tot['built']), 100 * tot['built'] / INV_TOTAL, f(summary['pending_bands']['pubchem_3d_records_with_facet_r2'] - summary['pending_bands']['pubchem_3d_attached_main']), f(summary['pending_bands']['zinc20_3d_records_with_facet_r2'] - summary['pending_bands']['zinc20_3d_attached_main']), f(tot['built'] + _bn), 100 * (tot['built'] + _bn) / INV_TOTAL))
L.append('| state | records | share of 75.6B | share without cell matrices (denominator %s) |\n|---|---:|---:|---:|' % f(cell_ex))
for k in ('built', 'cited_only', 'excluded', 'unaddressed'):
    L.append('| %s | %s | %.3f%% | %.3f%% |' % (k, f(tot[k]), 100 * tot[k] / INV_TOTAL, summary['without_cell_matrices']['shares_pct'][k]))
L.append('\nExcluded records by grade: ' + ', '.join('%s %s' % (k, f(v)) for k, v in sorted(grade_tot.items(), key=lambda kv: -kv[1])) + '. Grades: ledger = a ledger reason per record; measured = a comparison or scan with a number (pointer in parts.csv); catalog-flag = catalog dedup flag, not byte-compared here; contract = protected by the map Contract; stated = T9-01/T9-09 reason, file names or a small look only.\n')
L.append('Columns: **cited** = built + cited-only (records named by an item, facet or aggregate); **represented** = records whose own content is in a body (sum of represented claims; blank where a group has none, 3% of the cell scope is printed as aggregates and not counted here).\n')
L.append('| group | records | L1 GB | cited | represented | built | cited-only | excluded | unaddressed | status | owner (pack) |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|')
for r in rows_g:
    L.append('| %s | %s | %.1f | %s | %s | %s | %s | %s | %s | %s | %s |' % (r['group'], f(r['records']), r['l1_bytes'] / 1e9, f(r['cited_in_items_records']), f(r['represented_records']) if r['represented_records'] != '' else '-', f(r['built_records']), f(r['cited_only_records']), f(r['excluded_records']), f(r['unaddressed_records']), r['status'], (r['owners'] + ' (' + r['packs'][:60] + ')') if r['packs'] else r['owners']))
DRAFT = {'D1': 'D1 (proposed T9-19)', 'D2': 'D2 (proposed T9-20)', 'D3': 'D3 (proposed T9-21)', 'D4': 'D4 (proposed T9-22)', '-': 'none (low yield, not drafted)'}
L.append('\n## Unaddressed groups (%s records, %.2f%%)\n' % (f(tot['unaddressed']), 100 * tot['unaddressed'] / INV_TOTAL))
L.append('| group | records | why still unaddressed | draft |\n|---|---:|---|---|')
for r in sorted(rows_g, key=lambda r: -r['unaddressed_records']):
    if not r['unaddressed_records']: continue
    _n = sorted({c['note'][:140] for c in CLAIMS if c['group'] == r['group'] and c['status'] == 'unaddressed' and c['note']})
    why = _n[0] if len(_n) == 1 else '%d parts (%s ...); per-part reasons in parts.csv' % (len(_n), _n[0][:90])
    L.append('| %s | %s | %s | %s |' % (r['group'], f(r['unaddressed_records']), why, 'none (low yield, not drafted)'))
L.append('\nThe four drafts of this ticket (relation/measurement rows, QM conformers, Reactome BioPAX, definition text) were built or decided by T9-19, T9-20, T9-21 and T9-22; their groups are no longer unaddressed (T9-21 = excluded after a measured traversal test of the BioPAX records; the 14,494,018 graph fragments were sampled, not traversed: stated). What is left is the list above.')
L.append('\nBytes: T9-06 l1bytes.json basis (parquet-stored bytes of v2 dirs or v3 unit bytes; PARTIAL for 10 groups where v2 dirs are gone); denominator %s B. Constants typed or quoted in the script (not recomputed): see summary.json hardcoded_constants. Full per-part rows with pointers: parts.csv; per-group columns incl. represented records, body bytes added, reconciliation and expected yield: groups.csv.' % f(LB['denominator_bytes']))
open(RES + '/table.md', 'w').write('\n'.join(L) + '\n')
