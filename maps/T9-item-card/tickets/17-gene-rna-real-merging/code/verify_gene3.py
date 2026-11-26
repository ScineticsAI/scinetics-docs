#!/usr/bin/env python3
"""T9-17: checks of gene-pack v3.  usage: verify_gene3.py OUT RESULT.json
(1) genes whose v3 body is byte-identical to the base (T9-07 main/patch) body: count (the renderer adds nothing where no new facet exists);
(2) every protein_link_x facet row: the UniProt record's xref rows (scan side files) name the same HGNC / GeneID as the Ensembl header of the gene (raw record text);
(3) 150 random rfam facets: the Ensembl fasta record (L1) header carries Acc:<RF id>;
(4) facet counts by kind."""
import os, sys, json, re, random, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import duckdb, pyarrow.parquet as pq
import c17
out, res = sys.argv[1:3]; GT = os.environ.get('C17_GTAG', 'gf')
O7 = c17.OUT07
con = duckdb.connect(); q = lambda s: con.execute(s).fetchall()
R = {}
gm = "read_parquet('%s/items-main/B/gene-pack-v1/part-0.parquet')" % O7; gp = "read_parquet('%s/items-patch/B/gene-pack-v1/part-0.parquet')" % O7
g3 = "read_parquet('%s/items-%s/B/gene-pack-v3/part-0.parquet')" % (out, GT)
con.execute("create temp table base as select item_id, content_sha256 from %s where item_id not in (select item_id from %s) union all select item_id, content_sha256 from %s" % (gm, gp, gp))
R['v3_items'] = q("select count(*) from %s" % g3)[0][0]
R['identical_to_base'] = q("select count(*) from %s a join base b using(item_id) where a.content_sha256 = b.content_sha256" % g3)[0][0]
R['changed_vs_base'] = R['v3_items'] - R['identical_to_base']
ft = "read_parquet('%s/facets-%s/B/gene-pack-v3/part-0.parquet')" % (out, GT)
R['facet_rows_by_kind'] = dict(q("select facet_kind, count(*) from %s where facet_kind in ('protein_link_x','rna_link','rfam') group by 1" % ft))
gx = collections.defaultdict(dict)
for r in pq.read_table(c17.BR + '/ens-gene-xrefs.parquet').to_pylist(): gx[r['gene']][r['xref_db']] = r['xref_acc']
rows = q("select item_id, l1_record_id, facet_key from %s where facet_kind='protein_link_x'" % ft)
recs = {r[1] for r in rows}; ids = collections.defaultdict(set)
import glob
for f in sorted(glob.glob(out + '/side/uniprot_x2/*.parquet')):
    t = pq.read_table(f, columns=['record_id', 'database', 'id']).to_pylist()
    for r in t:
        if r['record_id'] in recs and r['database'] in ('HGNC', 'GeneID'): ids[r['record_id']].add((r['database'], r['id']))
ok = bad = 0; ex = []
for item, rid, acc in rows:
    g = item.split(':')[-1]; x = gx.get(g, {}); s_ = ids.get(rid, set())
    good = (x.get('hgnc') and ('HGNC', x['hgnc']) in s_) or (x.get('ncbi_gene') and ('GeneID', x['ncbi_gene']) in s_)
    if good: ok += 1
    else: bad += 1; ex.append((item, rid))
R['protein_link_x_rows'] = len(rows); R['protein_link_x_record_names_same_id'] = ok; R['protein_link_x_failures'] = bad; R['protein_link_x_failure_examples'] = ex[:5]
R['protein_link_x_check_basis'] = 'xref rows of the scan side files (uniprot_x2, a filter of L1 xrefs files), joined again here; not the bridge code'
# rfam facets against the L1 fasta header
tx = pq.read_table(c17.BR + '/ens-tx-seq.parquet').to_pylist(); first = {}
for r in tx: first.setdefault(r['gene'], r)
import replay17
replay17.UNITS['4e1da794434cd9b1'] = c17.B1 + 'input-4e1da794434cd9b1'; replay17.UNITS['7d9b89c805173172'] = c17.B1 + 'input-7d9b89c805173172'
rf = q("select item_id, facet_key from %s where facet_kind='rfam'" % ft); random.Random(5).shuffle(rf); rf = sorted(rf[:150], key=lambda r: first[r[0].split(':')[-1]]['record_id'])
ok = 0
for item, acc in rf:
    p, _ = replay17.rec(first[item.split(':')[-1]]['record_id'])
    ok += (('Acc:' + acc + ']') in (p['sequence_header'] or ''))
R['rfam_facets_sampled'] = len(rf); R['rfam_header_carries_id'] = ok
json.dump(R, open(res, 'w'), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
