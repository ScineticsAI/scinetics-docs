#!/usr/bin/env python3
"""T9-17 finalisation numbers and patch lists.  usage: finalize17.py OUT RESULT.json   (final RNA tag f; gene tag gf (links-f), rebuild gfrb; cap table over the buckets present in every cap run)
Writes OUT/patch/gene_v3_changed.parquet, OUT/patch/gene_v3_deductions.parquet and the result JSON."""
import glob, json, os, sys, collections
import duckdb
out, res = sys.argv[1:3]
con = duckdb.connect(); con.execute("PRAGMA threads=8; PRAGMA memory_limit='60GB'"); q = lambda s: con.execute(s).fetchall()
R = {}
os.makedirs(out + '/patch', exist_ok=True)
O7 = '/nas/nas6/users/wzc/datasets/training-items-v1/t9-07-gene-rna-20261111'
g3 = "read_parquet('%s/items-gf/B/gene-pack-v3/part-0.parquet')" % out
base = "(select item_id, content_sha256 from read_parquet('%s/items-main/B/gene-pack-v1/part-0.parquet') where item_id not in (select item_id from read_parquet('%s/items-patch/B/gene-pack-v1/part-0.parquet')) union all select item_id, content_sha256 from read_parquet('%s/items-patch/B/gene-pack-v1/part-0.parquet'))" % (O7, O7, O7)
con.execute("copy (select a.item_id, a.content_sha256 sha_v3, b.content_sha256 sha_base from %s a join %s b using(item_id) where a.content_sha256 <> b.content_sha256) to '%s/patch/gene_v3_changed.parquet' (format parquet, compression zstd)" % (g3, base, out))
ev = "read_parquet('%s/events-gf/gene-pack.parquet')" % out
con.execute("copy (select distinct item_id, 'text13_exact_hit_deducted (as in T9-07: gene dropped with its L1 records)' reason, evidence from %s where result='HIT_EXACT') to '%s/patch/gene_v3_deductions.parquet' (format parquet, compression zstd)" % (ev, out))
R['gene_v3_changed_rows'] = q("select count(*) from read_parquet('%s/patch/gene_v3_changed.parquet')" % out)[0][0]
R['gene_v3_deduction_rows'] = q("select count(*) from read_parquet('%s/patch/gene_v3_deductions.parquet')" % out)[0][0]
R['gene_v3_rows_in_table'] = q("select count(*) from %s" % g3)[0][0]
R['gene_v3_withheld_protected_seq_blocks'] = q("select count(*) from read_parquet('%s/facets-gf/B/gene-pack-v3/part-0.parquet') where state='withheld_protected'" % out)[0][0]
# descriptions
mem = "read_parquet('%s/members-f/*.parquet')" % out; sp = "read_parquet('%s/side/rna_bucket/g*/b*.parquet')" % out
con.execute("create temp table rep as select sid rep_sid, hdr_rest rep_hdr, tclass rep_t from %s" % sp)
con.execute("create temp table m as select m.rep_sid, m.member_src, m.relation, m.member_hdr_rest h, r.rep_hdr, m.member_tclass from %s m join rep r using(rep_sid)" % mem)
R['members'] = q("select count(*) from m")[0][0]
R['members_description_differs_from_rep'] = q("select count(*) from m where h <> rep_hdr")[0][0]
R['members_by_src_and_diff'] = [list(x) for x in q("select member_src, h <> rep_hdr, count(*) from m group by 1,2 order by 1,2")]
R['silva_members'] = q("select count(*) from m where member_src>0")[0][0]
R['entries_with_silva_members'] = q("select count(distinct rep_sid) from m where member_src>0")[0][0]
R['silva_records_total'] = 605794
R['silva_records_merged_as_members'] = R['silva_members']
R['silva_taxonomy_lines_in_bodies_upper_bound'] = q("select sum(least(c,64)) from (select rep_sid, count(*) c from m where member_src>0 group by 1)")[0][0]
for tag in ('cap2048', 'f'):
    R['v2_bytes_' + tag] = q("select sum(n_bytes) from read_parquet('%s/items-%s/rna-pack-v2/*.parquet')" % (out, tag))[0][0]
    R['v2_items_' + tag] = q("select count(*) from read_parquet('%s/items-%s/rna-pack-v2/*.parquet')" % (out, tag))[0][0]
R['v2_entries_with_silva_member_bytes_f'] = q("select sum(n_bytes) from read_parquet('%s/items-f/rna-pack-v2/*.parquet') where anchor_value in (select rep_sid from m where member_src>0)" % out)[0][0]
R['v2_entries_with_silva_member_bytes_cap2048'] = q("select sum(n_bytes) from read_parquet('%s/items-cap2048/rna-pack-v2/*.parquet') where anchor_value in (select rep_sid from m where member_src>0)" % out)[0][0]
# cap table over common buckets
tags = {'cap32': 'main', 'cap256': 'cap256', 'cap2048': 'cap2048', 'cap8192': 'cap8192', 'final_f_cap2048': 'f'}
common = None
for t in tags.values():
    bs = {int(os.path.basename(f)[1:4]) for f in glob.glob('%s/stats-%s/b*.json' % (out, t))}
    common = bs if common is None else common & bs
R['cap_table_buckets'] = sorted(common)
R['cap_table'] = {}
for name, t in tags.items():
    c = collections.Counter()
    for b in common:
        d = json.load(open('%s/stats-%s/b%03d.json' % (out, t, b)))
        for k in ('ok_records', 'v2_members', 'n_clusters_all', 'rep_cap_hit', 'v2_exact', 'v2_near'): c[k] += d[k]
    R['cap_table'][name] = dict(c)
tot = collections.Counter()
for f in glob.glob('%s/stats-f/b*.json' % out):
    d = json.load(open(f))
    for k in ('ok_records', 'v2_members', 'n_clusters_all', 'rep_cap_hit', 'v2_items', 'v2_bytes', 'reconstruct_checked', 'reconstruct_fail'): tot[k] += d.get(k, 0)
R['final_totals'] = dict(tot)
json.dump(R, open(res, 'w'), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
