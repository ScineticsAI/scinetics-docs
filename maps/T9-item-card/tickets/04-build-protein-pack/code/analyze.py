#!/usr/bin/env python3
"""T9-04 post-build analysis (DuckDB over the item tables). Writes <ticket>/results/*.json and the bridge reinforcement
table uniref50-rep-to-item (new additive directory). Every number comes from a count/sum over the built tables.
usage: analyze.py BUILD_DIR BRIDGE_NEW_DIR RESULTS_DIR THREADS MEM_GB
"""
import json, os, sys, time
import duckdb

def main(build, bridge, res, threads, mem):
    os.makedirs(res, exist_ok=True)
    con = duckdb.connect()
    con.execute("PRAGMA threads=%d; PRAGMA memory_limit='%dGB'; PRAGMA temp_directory='%s/.duck-tmp-an'" % (threads, mem, build))
    I = "read_parquet(['%s/items/B/prot-pack-v1/*.parquet', '%s/items/B/prot-pack-v2-nosec/*.parquet'], union_by_name=true)" % (build, build)
    R = "read_parquet('%s/uniref50-clusters/*.parquet')" % bridge
    out = {}
    t0 = time.time()
    out['items_by_dataset'] = con.execute("""SELECT l1_dataset, count(*) items, count(DISTINCT anchor_value) distinct_acc, sum(n_bytes) bytes, sum(n_chars) chars,
        count(n_tokens_text) tok_items, sum(n_tokens_text) tok_sum, sum(facets_truncated::int) truncated, sum(withheld_protected) wp, sum(withheld_license) wl
        FROM %s GROUP BY 1 ORDER BY 1""" % I).fetchall()
    out['seq_withheld_items'] = con.execute("SELECT l1_dataset, count(*) FILTER (WHERE seq_withheld), count(*) FROM %s GROUP BY 1" % I).fetchall()
    out['split'] = con.execute("SELECT split, count(*) FROM %s GROUP BY 1 ORDER BY 1" % I).fetchall()
    out['distinct_accessions_total'] = con.execute("SELECT count(DISTINCT anchor_value) FROM %s" % I).fetchone()[0]
    out['license_ids'] = con.execute("SELECT license_id, count(*) FROM %s GROUP BY 1" % I).fetchall()
    out['evidence'] = con.execute("SELECT evidence_best, evidence_worst, count(*) FROM %s GROUP BY 1,2 ORDER BY 1,2" % I).fetchall()
    out['body_size_quantiles'] = con.execute("SELECT quantile_cont(n_chars,[0.5,0.9,0.99,0.999]), max(n_chars), avg(n_chars) FROM %s" % I).fetchall()
    out['truncation_by_kind_hubs'] = con.execute("""SELECT count(*) FILTER (WHERE facets_truncated) truncated_items, count(*) total FROM %s""" % I).fetchall()
    # per-kind: how many items hit the cap
    kinds = ['location', 'feature', 'go', 'domain', 'literature', 'crossref', 'structure', 'reaction']
    caps = dict(location=8, feature=64, go=64, domain=32, literature=20, crossref=48, structure=16, reaction=16)
    q = []
    for k in kinds:
        q.append("count(*) FILTER (WHERE CAST(json_extract(facets_total_by_kind,'$.%s') AS INT) > %d) AS cut_%s" % (k, caps[k], k))
        q.append("count(*) FILTER (WHERE json_extract(facets_total_by_kind,'$.%s') IS NOT NULL) AS has_%s" % (k, k))
    out['kind_cut'] = dict(zip([c.split(' AS ')[1] for c in q], con.execute("SELECT %s FROM %s" % (', '.join(q), I)).fetchone()))
    print('items summary', round(time.time() - t0, 1), flush=True)
    # ---- UniRef50 join (exact string match on accession) ----
    con.execute("CREATE TEMP TABLE reps AS SELECT uniref_id, rep_accession, n_members, rep_length, l1_record_id FROM %s" % R)
    con.execute("CREATE TEMP TABLE it AS SELECT anchor_value acc, l1_dataset ds, n_bytes, n_chars, n_tokens_text tok, item_id FROM %s" % I)
    out['uniref50'] = dict(zip(['clusters', 'sum_n_members'], con.execute("SELECT count(*), sum(n_members) FROM reps").fetchone()))
    j = con.execute("""SELECT count(*) clusters_with_item, sum(n_members) members_in_those_clusters, sum(n_bytes) bytes, sum(n_chars) chars,
        count(tok) tok_items, sum(tok) tok_sum, count(DISTINCT acc) distinct_acc
        FROM reps JOIN it ON reps.rep_accession = it.acc""").fetchone()
    out['reps_with_item'] = dict(zip(['clusters_with_item', 'members_in_those_clusters', 'bytes', 'chars', 'tok_items', 'tok_sum', 'distinct_acc'], j))
    out['reps_with_item_by_dataset'] = con.execute("""SELECT ds, count(*), sum(n_bytes), sum(n_chars), count(tok), sum(tok)
        FROM reps JOIN it ON reps.rep_accession = it.acc GROUP BY 1 ORDER BY 1""").fetchall()
    out['reps_without_item'] = con.execute("""SELECT CASE WHEN rep_accession LIKE 'UPI%%' THEN 'UNIPARC_ONLY_ID' ELSE 'ACCESSION_NOT_IN_BUILT_ITEMS' END cls, count(*), sum(n_members)
        FROM reps WHERE NOT EXISTS (SELECT 1 FROM it WHERE it.acc = reps.rep_accession) GROUP BY 1""").fetchall()
    out['cluster_size_hist'] = con.execute("""SELECT CASE WHEN n_members=1 THEN '1' WHEN n_members<=5 THEN '2-5' WHEN n_members<=50 THEN '6-50'
        WHEN n_members<=500 THEN '51-500' ELSE '>500' END b, count(*), sum(n_members) FROM reps GROUP BY 1 ORDER BY 1""").fetchall()
    # token means from samples (same sampling rule both sides)
    out['tokens_sample'] = con.execute("""SELECT count(tok), avg(tok), stddev_samp(tok) FROM it WHERE ds='uniprot-trembl' AND tok IS NOT NULL""").fetchall()
    out['tokens_sample_reps_trembl'] = con.execute("""SELECT count(tok), avg(tok), stddev_samp(tok) FROM reps JOIN it ON reps.rep_accession=it.acc WHERE ds='uniprot-trembl' AND tok IS NOT NULL""").fetchall()
    print('uniref join', round(time.time() - t0, 1), flush=True)
    # ---- bridge reinforcement table ----
    d = bridge + '/uniref50-rep-to-item-v2'
    os.makedirs(d, exist_ok=True)
    fin = d + '/uniref50-rep-to-item.parquet'
    if not os.path.exists(fin):
        con.execute("""COPY (SELECT r.uniref_id, r.rep_accession, r.n_members, r.rep_length, r.l1_record_id AS uniref_l1_record_id,
              i.item_id, CASE WHEN i.item_id IS NOT NULL THEN 'PRIMARY_ACCESSION_ITEM'
                              WHEN r.rep_accession LIKE 'UPI%%' THEN 'UNIPARC_ONLY_ID' ELSE 'ACCESSION_NOT_IN_BUILT_ITEMS' END AS match_class
              FROM reps r LEFT JOIN it i ON r.rep_accession = i.acc ORDER BY r.uniref_id) TO '%s.tmp' (FORMAT parquet, COMPRESSION zstd)""" % fin)
        os.replace(fin + '.tmp', fin)
    out['bridge_rows'] = con.execute("SELECT match_class, count(*) FROM read_parquet('%s') GROUP BY 1" % fin).fetchall()
    json.dump(out, open(res + '/analysis_with_patch.json', 'w'), indent=1, default=str)
    print(json.dumps(out, default=str)[:3000], flush=True)
    print('seconds', round(time.time() - t0, 1))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]))
