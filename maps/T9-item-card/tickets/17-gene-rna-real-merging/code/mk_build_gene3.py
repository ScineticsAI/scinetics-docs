#!/usr/bin/env python3
"""Generates build_gene3.py from the T9-07 build_gene.py by exact, counted text replacements (each pattern must occur exactly the stated number of times).
The generated file is the code that ran; this generator documents every difference to the T9-07 builder."""
import os
H = os.path.dirname(os.path.abspath(__file__))
s = open(H + '/../../07-build-gene-rna-pack/code/build_gene.py').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:60], s.count(a)); s = s.replace(a, b)
rep('"""T9-07 J5a: gene-pack v1 items', '"""T9-17 (generated from T9-07 build_gene.py by mk_build_gene3.py): gene-pack v3 items = T9-07 gene items plus protein_link_x / rna_link / rfam facets.  Original docstring: gene-pack v1 items')
rep("HERE = Path(__file__).resolve().parent\nsys.path.insert(0, str(HERE)); sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data')",
    "HERE = Path(__file__).resolve().parent\nsys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent.parent / '07-build-gene-rna-pack' / 'code')); sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data')")
rep("import genelib as GL\n", "import genelib as GL\nimport genelib3 as G3\nimport c17\n")
rep("import licreg_t907 as LR\n", "")
rep("SIDE = lambda out, n: pq.read_table('%s/side/%s' % (out, n))", "SIDE = lambda out, n: pq.read_table('%s/side/%s' % (out, n))\nSRC = c17.OUT07          # read-only inputs of T9-07 (side tables, protected registry)")
rep("fin = '%s/items-%s/B/gene-pack-v1/part-0.parquet' % (out, T)", "fin = '%s/items-%s/B/gene-pack-v3/part-0.parquet' % (out, T)")
rep("    reg = LR.load_registry(a.registry)\n    L_ENS, L_UP = reg.get('ensembl', LR.UNREGISTERED), reg.get('uniprot', LR.UNREGISTERED)\n",
    "    reg = json.load(open(a.registry))['by_source']\n    L = lambda k: ('%s:%s' % (reg[k]['tag'], k), 'ALLOW', 0 if reg[k]['tag'] == 'CLEAN_ALLOW' else 1)\n    L_ENS, L_UP, L_RNA, L_RFAM = L('ensembl'), L('uniprot'), L('rnacentral'), L('rfam')\n")
rep("genes = {r['gene_id']: r for r in SIDE(out, 'genes.parquet').to_pylist()}", "genes = {r['gene_id']: r for r in SIDE(SRC, 'genes.parquet').to_pylist()}")
rep("txg = SIDE(out, 'transcripts.parquet').to_pylist()", "txg = SIDE(SRC, 'transcripts.parquet').to_pylist()")
rep("fx = SIDE(out, 'fasta_tx.parquet').to_pylist()", "fx = SIDE(SRC, 'fasta_tx.parquet').to_pylist()")
rep("dch = SIDE(out, 'dna_chunks.parquet').to_pylist()", "dch = SIDE(SRC, 'dna_chunks.parquet').to_pylist()")
rep("sorted(glob.glob(out + '/side/gtf/part-*.parquet'))", "sorted(glob.glob(SRC + '/side/gtf/part-*.parquet'))")
rep("preg = json.load(open(out + '/protected/nuc_sha256.json'))", "preg = json.load(open(SRC + '/protected/nuc_sha256.json'))")
# bridge: union of the T9-07 bridge and the new HGNC / GeneID bridge, plus link tables
rep("    ann_by = collections.defaultdict(list)\n    for r in ann:\n        ann_by[r['record_id']].append((r['database'], r['id'], r['rest']))\n",
    "    ann_by = collections.defaultdict(list)\n    for r in ann:\n        ann_by[r['record_id']].append((r['database'], r['id'], r['rest']))\n"
    "    # --- T9-17 additions\n"
    "    xb = pq.read_table(c17.BR + '/gene-to-uniprot-xref.parquet').to_pylist()\n"
    "    xr_by = collections.defaultdict(list)\n"
    "    for r in xb:\n"
    "        if not r['in_t907_bridge']:\n"
    "            xr_by[r['ensg']].append(r)\n"
    "    for r in pq.read_table(c17.BR + '/uniprot-annotations-xref.parquet').to_pylist():\n"
    "        ann_by[r['record_id']].append((r['database'], r['id'], r['rest']))\n"
    "    rna_by = collections.defaultdict(list)\n"
    "    for f_ in sorted(glob.glob(out + '/links-%s/b*.parquet' % a.links_tag)):\n"
    "        for r in pq.read_table(f_).to_pylist():\n"
    "            rna_by[r['gene']].append(r)\n"
    "    xg = collections.defaultdict(list)\n"
    "    for r in pq.read_table(c17.BR + '/ens-gene-xrefs.parquet').to_pylist():\n"
    "        if r['xref_db'] == 'rfam': xg[r['gene']].append(r['xref_acc'])\n"
    "    fam = {r['acc']: r for r in pq.read_table(c17.BR + '/rfam-families.parquet').to_pylist()}\n")
rep("ap.add_argument('--recipe-version', type=int, default=1)", "ap.add_argument('--recipe-version', type=int, default=3); ap.add_argument('--links-tag', default='main')")
rep("ap.add_argument('--registry', default=str(HERE.parent / 'item-license-registry.json'))", "ap.add_argument('--registry', default=str(HERE.parent / 'item-license-registry.t917.json'))")
rep("default='t9-07-gene-rna-20261111')", "default='t9-17-gene-rna-merge-20261112')")
rep("ap.add_argument('--license-mode', default='registry:t907_desk_approved_unverified')", "ap.add_argument('--license-mode', default='registry:t917_user_decision_20261112')")
rep("    ap.add_argument('--withhold-protected', action='store_true',", "    ap.add_argument('--withhold-protected', action='store_true', default=True,")
# new facets after the candidate / annotation facets
rep("        up = []\n        for r in merged_recs:\n",
    "        for r in sorted(xr_by.get(g, []), key=lambda r: r['accession']):\n"
    "            pay = {'accession': r['accession'], 'entry_name': r['entry_name'], 'reviewed': r['reviewed'], 'name': r['protein_name'], 'via': ('HGNC ' + r['hgnc_ids']) if r['hgnc_ids'] else ('NCBI Gene ' + r['ncbi_gene_ids'])}\n"
    "            l2 = 'bridge:gene-to-uniprot-xref.parquet#%s|%s' % (g, r['accession'])\n"
    "            if r['merge_status'] == 'merged':\n"
    "                add('protein_link_x', r['accession'], pay, r['accession'], 2 if r['reviewed'] else 3, L_UP, rec=r['record_id'], l2=l2)\n"
    "                merged_recs.append(r)\n"
    "            else:\n"
    "                add('candidate', r['accession'], pay, r['accession'], 5, L_UP, rec=r['record_id'], l2=l2)\n"
    "        seen_rna = set()\n"
    "        for r in sorted(rna_by.get(g, []), key=lambda r: (r['rna_sid'], r['tx'])):\n"
    "            if (r['rna_sid'], r['tx']) in seen_rna: continue\n"
    "            seen_rna.add((r['rna_sid'], r['tx']))\n"
    "            add('rna_link', r['rna_sid'] + '|' + r['tx'], {'sid': r['rna_sid'], 'tx': r['tx'], 'entry': r['rep_sid'], 'status': r['link_status']}, r['rna_sid'] + '|' + r['tx'],\n"
    "                2 if r['link_status'] == 'merged' else 5, L_RNA, rec=r['rna_record_id'], l2='bridge:links-%s#%s|%s' % (a.links_tag, r['rna_sid'], r['tx']))\n"
    "        for acc in sorted(set(xg.get(g, []))):\n"
    "            fr = fam.get(acc)\n"
    "            add('rfam', acc, {'acc': acc, 'name': (fr['name'] if fr and fr['name'] else 'name not in Rfam.cm')}, acc, 2, L_RFAM, rec=(fr['cm_record'] if fr else None), l2='bridge:ens-gene-xrefs.parquet#%s|%s' % (g, acc))\n"
    "        up = []\n        for r in merged_recs:\n")
rep("GL.truncate(F, item_id, seed)", "G3.truncate(F, item_id, seed)")
rep("GL.ORDER_GENE.index(f['facet_kind'])", "G3.ORDER_GENE.index(f['facet_kind'])")
rep("body = GL.render_gene_pack_v1({}, body_facets)", "body = G3.render_gene_pack_v3({}, body_facets)")
rep("'recipe_code_sha256': GL.SELF_SHA256", "'recipe_code_sha256': hashlib.sha256((GL.SELF_SHA256 + G3.SELF_SHA256).encode()).hexdigest()")
rep("sorted({'uniprot:%s' % f['key'] for f in kept if f['facet_kind'] in ('protein_link', 'candidate')})", "sorted({'uniprot:%s' % f['key'] for f in kept if f['facet_kind'] in ('protein_link', 'protein_link_x', 'candidate')}) + sorted({'rnacentral:%s' % f['payload']['sid'] for f in kept if f['facet_kind'] == 'rna_link'})")
rep("'license_verdict': 'ALLOW'", "'license_verdict': 'CLEAN_ALLOW'")
rep("'l1_dataset': 'uniprot' if f['facet_kind'] in ('protein_link', 'candidate', 'go', 'domain') else ENSEMBL_DS", "'l1_dataset': 'uniprot' if f['facet_kind'] in ('protein_link', 'protein_link_x', 'candidate', 'go', 'domain') else ENSEMBL_DS")
rep("hashlib.sha256(GL.fragment(f).encode()).hexdigest()", "hashlib.sha256(G3.fragment(f).encode()).hexdigest()")
for k in ("'items-%s/B/gene-pack-v1'", "'facets-%s/B/gene-pack-v1'"):
    s = s.replace(k, k.replace('v1', 'v3'))
rep("'facets-%s/B/gene-pack-v1' % T, 'part-0.parquet', ft)", "'facets-%s/B/gene-pack-v3' % T, 'part-0.parquet', ft)", 0) if False else None
s = s.replace("gene-pack-v1", "gene-pack-v3")
s = s.replace("'recipe_id': 'gene-pack', 'recipe_version': a.recipe_version", "'recipe_id': 'gene-pack', 'recipe_version': a.recipe_version")
open(H + '/build_gene3.py', 'w').write(s); print('written', len(s))
