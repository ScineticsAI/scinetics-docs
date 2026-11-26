#!/usr/bin/env python3
"""T9-17: counted item / byte / token change of the gene/RNA pack by the patch segments.  usage: compress17.py OUT TAG GENE_TAG RESULT.json
Default view = v1 RNA items (bodies) - merged members - v1 items replaced by a v2 item + v2 items ; genes: v3 items replace their v1/v2 items (same item_id); Rfam family items added."""
import duckdb, glob, json, os, sys
out, tag, gtag, res = sys.argv[1:5]
O7 = '/nas/nas6/users/wzc/datasets/training-items-v1/t9-17-nonexistent'
O7 = '/nas/nas6/users/wzc/datasets/training-items-v1/t9-07-gene-rna-20261111'
con = duckdb.connect(); con.execute("PRAGMA threads=16"); con.execute("PRAGMA memory_limit='40GB'")
q = lambda s: con.execute(s).fetchall()
v1 = "read_parquet('%s/items-main/B/rna-pack-v1/*.parquet')" % O7
held = "read_parquet('%s/patch/isolation_hold/rna.parquet')" % O7
held2 = "read_parquet('%s/patch/isolation_hold/rna_broad.parquet')" % O7
v2 = "read_parquet('%s/items-%s/rna-pack-v2/*.parquet')" % (out, tag)
mem = "read_parquet('%s/members-%s/*.parquet')" % (out, tag)
con.execute("create temp table hold as select item_id from %s union select item_id from %s" % (held, held2))
con.execute("create temp table v1b as select item_id, n_bytes, n_chars, seq_len from %s where item_id not in (select item_id from hold)" % v1)
con.execute("create temp table mid as select case when member_src=0 then 'B:rnacentral:'||member_sid else 'B:silva:'||member_sid end item_id, relation, member_len from %s" % mem)
r = {}
r['v1_items_with_body'], r['v1_bytes'], r['v1_seq_chars'] = q("select count(*), sum(n_bytes), sum(seq_len) from v1b")[0]
r['members'], r['members_exact'], r['members_near'] = q("select count(*), sum(relation='exact'), sum(relation='near') from mid")[0]
r['members_found_in_v1'] = q("select count(*) from mid join v1b using(item_id)")[0][0]
r['member_v1_bytes'] = q("select sum(n_bytes) from v1b join mid using(item_id)")[0][0]
r['v2_items'], r['v2_bytes'] = q("select count(*), sum(n_bytes) from %s" % v2)[0]
r['v2_replaced_v1_items'] = q("select count(*) from %s a join v1b b using(item_id)" % v2)[0][0]
r['v2_replaced_v1_bytes'] = q("select sum(b.n_bytes) from %s a join v1b b using(item_id)" % v2)[0][0]
r['rna_items_after'] = r['v1_items_with_body'] - r['members'] + 0
r['rna_bytes_after'] = r['v1_bytes'] - r['member_v1_bytes'] - r['v2_replaced_v1_bytes'] + r['v2_bytes']
r['rna_item_reduction_frac'] = r['members'] / r['v1_items_with_body']
r['rna_byte_reduction_frac'] = 1 - r['rna_bytes_after'] / r['v1_bytes']
r['exact_member_seq_chars'] = q("select sum(member_len) from mid where relation='exact'")[0][0]
r['near_member_seq_chars'] = q("select sum(member_len) from mid where relation='near'")[0][0]
tk = "read_parquet('%s/tokens-%s/*.parquet')" % (out, tag)
n, tt, bb = q("select count(*), sum(n_tokens), sum(i.n_bytes) from %s t join %s i using(item_id)" % (tk, v2))[0]
r['v2_token_sample_n'] = n; r['v2_tokens_per_byte_sample'] = tt / bb if bb else None
r['v2_tokens_estimate'] = r['v2_bytes'] * r['v2_tokens_per_byte_sample'] if bb else None
# genes
g3 = "read_parquet('%s/items-%s/B/gene-pack-v3/part-0.parquet')" % (out, gtag)
if glob.glob('%s/items-%s/B/gene-pack-v3/part-0.parquet' % (out, gtag)):
    gm = "read_parquet('%s/items-main/B/gene-pack-v1/part-0.parquet')" % O7
    gp = "read_parquet('%s/items-patch/B/gene-pack-v1/part-0.parquet')" % O7
    gp = "read_parquet('%s/items-patch/B/gene-pack-v2/part-0.parquet')" % O7 if not glob.glob('%s/items-patch/B/gene-pack-v1/part-0.parquet' % O7) else gp
    con.execute("create temp table gbase as select item_id, content_sha256, n_bytes, n_tokens from %s where item_id not in (select item_id from %s) union all select item_id, content_sha256, n_bytes, n_tokens from %s" % (gm, gp, gp))
    con.execute("create temp table gdrop as select distinct item_id from read_parquet('%s/events-%s/gene-pack.parquet') where result='HIT_EXACT' and channel not like 'seq_sha%%'" % (out, gtag))
    con.execute("delete from gbase where item_id in (select item_id from gdrop)")
    r['gene_base_items'], r['gene_base_bytes'], r['gene_base_tokens'] = q("select count(*), sum(n_bytes), sum(n_tokens) from gbase")[0]
    r['gene_items_dropped_exact_text_hit'] = q("select count(*) from gdrop")[0][0]
    con.execute("create temp table g3k as select * from %s where item_id not in (select item_id from gdrop)" % g3)
    g3 = 'g3k'
    r['gene_v3_items'], r['gene_v3_bytes'], r['gene_v3_tokens'] = q("select count(*), sum(n_bytes), sum(n_tokens) from g3k")[0]
    r['gene_items_changed'], r['gene_changed_bytes_after'], r['gene_changed_bytes_before'] = q("select count(*), sum(a.n_bytes), sum(b.n_bytes) from %s a join gbase b using(item_id) where a.content_sha256 <> b.content_sha256" % g3)[0]
    r['gene_items_new_ids'] = q("select count(*) from %s a where item_id not in (select item_id from gbase)" % g3)[0][0]
rf = '%s/items-%s/rfam-family-v1/rfam.parquet' % (out, gtag)
if os.path.exists(rf):
    r['rfam_items'], r['rfam_bytes'], r['rfam_tokens'] = q("select count(*), sum(n_bytes), sum(n_tokens_text) from read_parquet('%s')" % rf)[0]
json.dump({k: (int(v) if isinstance(v, (int,)) or hasattr(v, '__int__') and not isinstance(v, float) else v) for k, v in r.items()}, open(res, 'w'), indent=1, default=str); print(json.dumps(r, indent=1, default=str))
