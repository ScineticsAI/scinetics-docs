#!/usr/bin/env python3
"""T9-04: how many built items would receive bridged facets from each released bridge source (anchor-merge-counts x items).
Sources are not in the license registry -> state withheld_license (no content rendered). usage: bridge_merge_report.py BUILD BRIDGE RESULTS"""
import json, sys
import duckdb
build, bridge, res = sys.argv[1:4]
con = duckdb.connect(); con.execute("PRAGMA threads=32; PRAGMA memory_limit='100GB'; PRAGMA temp_directory='%s/.duck-tmp-bm'" % build)
con.execute("CREATE TEMP TABLE it AS SELECT anchor_value acc, l1_dataset ds FROM read_parquet('%s/items/B/prot-pack-v1/*.parquet')" % build)
caps = dict(interaction=32, reaction=16, ligand=32, go=64, domain=32, cluster_member=16)
kind = {'ixn_intact': 'interaction', 'ixn_biogrid': 'interaction', 'ixn_reactome_biopax': 'reaction', 'ixn_reactome_graph': 'reaction',
        'ixn_reactome_sbml': 'reaction', 'chem_plinder': 'ligand', 'prot_biolip3': 'ligand', 'prot_go': 'go', 'prot_interpro': 'domain',
        'prot_pfam': 'domain', 'prot_uniref50': 'cluster_member'}
out = {}
for r, k in kind.items():
    f = '%s/anchor-merge-counts/%s.parquet' % (bridge, r)
    row = con.execute("""SELECT it.ds, count(*) items_with_rows, sum(n_rows) n_bridge_rows, sum(least(n_rows, %d)) rows_after_cap, max(n_rows)
        FROM it JOIN read_parquet('%s') b ON b.anchor_accession = it.acc GROUP BY 1 ORDER BY 1""" % (caps[k], f)).fetchall()
    tot = con.execute("SELECT count(*), sum(n_rows) FROM read_parquet('%s')" % f).fetchone()
    out[r] = dict(kind=k, anchors_in_bridge=tot[0], rows_in_bridge=tot[1], by_dataset=row)
items_any = con.execute("""SELECT it.ds, count(DISTINCT it.acc) FROM it JOIN (%s) u ON u.a = it.acc GROUP BY 1""" % ' UNION ALL '.join(
    "SELECT anchor_accession a FROM read_parquet('%s/anchor-merge-counts/%s.parquet')" % (bridge, r) for r in kind if r != 'prot_uniref50')).fetchall()
out['items_with_any_bridged_facet_excluding_uniref'] = items_any
json.dump(out, open(res + '/bridge_merge.json', 'w'), indent=1, default=str)
print(json.dumps(out, default=str)[:2500])
