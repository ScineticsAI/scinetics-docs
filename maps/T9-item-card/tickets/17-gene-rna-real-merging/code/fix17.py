#!/usr/bin/env python3
"""T9-17 review fixes: numbers from files only (no reader, no catalog).  usage: fix17.py OUT RESULT.json"""
import json, sys, glob, collections
import duckdb
out, res = sys.argv[1:3]
O7 = '/nas/nas6/users/wzc/datasets/training-items-v1/t9-07-gene-rna-20261111'
BR = '/nas/nas6/users/wzc/datasets/_l2_bridges/20261112-t917-gene-rna-merge'
con = duckdb.connect(); con.execute("PRAGMA threads=8; PRAGMA memory_limit='60GB'"); q = lambda s: con.execute(s).fetchall()
R = {}
v1 = "read_parquet('%s/items-main/B/rna-pack-v1/*.parquet')" % O7
v2 = "read_parquet('%s/items-f/rna-pack-v2/*.parquet')" % out; mem = "read_parquet('%s/members-f/*.parquet')" % out
hold = "(select item_id from read_parquet('%s/patch/isolation_hold/rna.parquet') union select item_id from read_parquet('%s/patch/isolation_hold/rna_broad.parquet'))" % (O7, O7)
con.execute("create temp table mid as select case when member_src=0 then 'B:rnacentral:'||member_sid else 'B:silva:'||member_sid end item_id, relation, rep_sid from %s" % mem)
con.execute("create temp table v1b as select item_id, n_bytes, n_chars, seq_len, seq_shown from %s where item_id not in %s" % (v1, hold))
R['v1_items'], R['v1_chars'], R['v1_bytes'], R['v1_seq_chars'] = q("select count(*), sum(n_chars), sum(n_bytes), sum(seq_len) from v1b")[0]
# complete / truncated own-body sequences
R['v2_entries_seq_truncated_in_body'] = q("select count(*) from %s where seq_len > seq_shown" % v2)[0][0]
R['v1_unchanged_items_seq_truncated_in_body'] = q("select count(*) from v1b where seq_len > seq_shown and item_id not in (select item_id from mid) and item_id not in (select 'B:'||anchor_ns||':'||anchor_value from %s)" % v2)[0][0]
R['entries_total'] = q("select count(*) from %s" % v2)[0][0]
R['exact_members_whose_rep_body_is_truncated'] = q("select count(*) from mid m join %s r on r.anchor_value = m.rep_sid where m.relation='exact' and r.seq_len > r.seq_shown" % v2)[0][0]
# characters after (final): v1 chars of unchanged items + v2 chars
R['v2_chars'], R['v2_bytes'] = q("select sum(n_chars), sum(n_bytes) from %s" % v2)[0]
R['v1_chars_removed_members'] = q("select sum(n_chars) from v1b where item_id in (select item_id from mid)")[0][0]
R['v1_chars_replaced_reps'] = q("select sum(b.n_chars) from v1b b join %s a using(item_id)" % v2)[0][0]
R['rna_chars_after'] = R['v1_chars'] - R['v1_chars_removed_members'] - R['v1_chars_replaced_reps'] + R['v2_chars']
R['rna_chars_after_over_L1_sequence_chars'] = R['rna_chars_after'] / R['v1_seq_chars']; R['v1_chars_over_L1_sequence_chars'] = R['v1_chars'] / R['v1_seq_chars']
# genes: unique-id rule vs DR, ambiguous rule
x = "read_parquet('%s/gene-to-uniprot-xref.parquet')" % BR
R['bridge_by_status_and_dr'] = [list(r) for r in q("select merge_status, record_dr_ensembl_genes is not null has_dr, coalesce(cast(agrees_with_dr_ensembl as varchar),'none') a, count(*) from %s group by 1,2,3 order by 1,2,3" % x)]
R['new_merged_pairs'] = q("select count(*) from %s where merge_status='merged' and not in_t907_bridge" % x)[0][0]
fa = "read_parquet('%s/facets-gf/B/gene-pack-v3/part-0.parquet')" % out; f1 = "read_parquet('%s/facets-main/B/gene-pack-v1/part-0.parquet')" % O7; fp = "read_parquet('%s/facets-patch/B/gene-pack-v1/part-0.parquet')" % O7
R['genes_with_protein_link_in_v3_facets'] = q("select count(distinct item_id) from %s where facet_kind='protein_link'" % fa)[0][0]
R['genes_with_protein_link_x_in_v3_facets'] = q("select count(distinct item_id) from %s where facet_kind='protein_link_x'" % fa)[0][0]
R['genes_with_either'] = q("select count(distinct item_id) from %s where facet_kind in ('protein_link','protein_link_x')" % fa)[0][0]
R['genes_with_both'] = R['genes_with_protein_link_in_v3_facets'] + R['genes_with_protein_link_x_in_v3_facets'] - R['genes_with_either']
R['t907_bridge_genes_with_merged_row'] = q("select count(distinct ensg) from read_parquet('/nas/nas6/users/wzc/datasets/_l2_bridges/20261111-t907-gene-rna/ensg-to-uniprot.parquet') where merge_status='merged'")[0][0]
R['t907_bridge_merged_genes_without_ensembl_116_item'] = R['t907_bridge_genes_with_merged_row'] - R['genes_with_protein_link_in_v3_facets']
R['candidate_rows_v3'] = q("select count(*) from %s where facet_kind='candidate'" % fa)[0][0]
R['candidate_rows_t907_main'] = q("select count(*) from %s where facet_kind='candidate'" % f1)[0][0]
R['genes_total'] = 86346
ch = "read_parquet('%s/patch/gene_v3_changed.parquet')" % out
con.execute("create temp table newk as select distinct item_id from %s where facet_kind in ('rna_link','rfam','protein_link_x')" % fa)
R['changed_genes'] = q("select count(*) from %s" % ch)[0][0]
R['changed_genes_with_new_kind'] = q("select count(*) from %s where item_id in (select item_id from newk)" % ch)[0][0]
R['changed_genes_only_candidate_or_derived_rows'] = R['changed_genes'] - R['changed_genes_with_new_kind']
# rfam bytes final
R['rfam_bytes_f'], R['rfam_items_f'], R['rfam_tokens_f'] = q("select sum(n_bytes), count(*), sum(n_tokens_text) from read_parquet('%s/items-f/rfam-family-v1/rfam.parquet')" % out)[0]
c = json.load(open('/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/17-gene-rna-real-merging/results/compress_final_f_gf.json'))
R['rna_bytes_after'] = c['rna_bytes_after']; R['gene_v3_bytes'] = c['gene_v3_bytes']
R['total_bytes_after'] = c['rna_bytes_after'] + c['gene_v3_bytes'] + R['rfam_bytes_f']; R['total_bytes_before'] = c['v1_bytes'] + c['gene_base_bytes']
R['total_bytes_reduction_frac'] = 1 - R['total_bytes_after'] / R['total_bytes_before']
R['bytes_difference_explained'] = 'earlier hand total used rfam %d (tag main, 0 nt bug) in the sum of parts; final rfam-family f has %d' % (1385709, R['rfam_bytes_f'])
# tokens vs L1 characters
tok_rna = (c['rna_bytes_after'] - c['v2_bytes']) * 0.4973 + c['v2_tokens_estimate']
R['rna_tokens_estimate_after'] = tok_rna; R['tokens_per_L1_sequence_char_after_estimate'] = tok_rna / R['v1_seq_chars']
R['tokens_per_L1_sequence_char_v1_estimate'] = c['v1_bytes'] * 0.4973 / R['v1_seq_chars']
json.dump(R, open(res, 'w'), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
