#!/usr/bin/env python3
"""T9-17: independent checks of the RNAcentral-Ensembl exact-sequence links.  usage: verify_links.py OUT TAG RESULT.json
(1) recall: every Ensembl transcript whose normalised sequence hash occurs among the pass-1 spill hashes (all 46.8M records) is in the link table (except hits only to held records);
(2) precision: 400 random link rows are re-read from L1 (Ensembl fasta record and RNAcentral/SILVA record) and the normalised sequences compared as strings."""
import os, sys, json, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import duckdb, pyarrow.parquet as pq
import c17
from replay17 import rec
out, tag, res = sys.argv[1:4]
con = duckdb.connect(); con.execute("PRAGMA threads=16"); con.execute("PRAGMA memory_limit='40GB'")
q = lambda s: con.execute(s).fetchall()
con.execute("create temp table tx as select tx, gene, seq_sha256 sha, record_id from read_parquet('%s/ens-tx-seq.parquet')" % c17.BR)
sp = "read_parquet('%s/side/rna_bucket/g*/b*.parquet')" % out
con.execute("create temp table hits as select distinct t.tx, s.record_id rna_rid from tx t join (select sha, record_id from %s) s on s.sha = t.sha" % sp)
con.execute("create temp table lk as select distinct tx, rna_record_id from read_parquet('%s/links-%s/*.parquet')" % (out, tag))
R = {'ens_transcripts': q("select count(*) from tx")[0][0], 'ens_tx_with_hash_hit_in_spill': q("select count(distinct tx) from hits")[0][0], 'ens_tx_in_link_table': q("select count(distinct tx) from lk")[0][0],
     'hit_pairs_spill': q("select count(*) from hits")[0][0], 'link_pairs': q("select count(*) from lk")[0][0]}
held = set()
for f in ('rna', 'rna_broad'):
    t = pq.read_table('%s/patch/isolation_hold/%s.parquet' % (c17.OUT07, f))
    held |= {'%s:%012d' % (k, o) for k, o in zip(t['l1_key'].to_pylist(), t['l1_ordinal'].to_pylist())}
con.register('heldt', __import__('pyarrow').table({'r': sorted(held)}))
R['hit_pairs_not_in_links_total'] = q("select count(*) from hits h anti join lk l on l.tx=h.tx and l.rna_record_id=h.rna_rid")[0][0]
R['hit_pairs_not_in_links_and_not_held'] = q("select count(*) from hits h anti join lk l on l.tx=h.tx and l.rna_record_id=h.rna_rid where h.rna_rid not in (select r from heldt)")[0][0]
R['link_pairs_not_in_spill_hits'] = q("select count(*) from lk l anti join hits h on l.tx=h.tx and l.rna_record_id=h.rna_rid")[0][0]
rows = q("select tx.record_id, l.rna_record_id, tx.tx from lk l join tx using(tx) using sample 400 rows (reservoir, 17)")
import replay17
replay17.UNITS['4e1da794434cd9b1'] = c17.B1 + 'input-4e1da794434cd9b1'; replay17.UNITS['7d9b89c805173172'] = c17.B1 + 'input-7d9b89c805173172'
ok = 0; bad = []
rows.sort()
for a_, b_, t_ in rows:
    pe, _ = replay17.rec(a_); pr, _ = replay17.rec(b_)
    if c17.norm(pe['sequence']) == c17.norm(pr['sequence']) and pe['source_record_id'].split('.')[0] == t_.split('.')[0]: ok += 1
    else: bad.append((a_, b_))
R['precision_rows_sampled'] = len(rows); R['precision_sequences_equal'] = ok; R['precision_failures'] = bad[:5]
json.dump(R, open(res, 'w'), indent=1); print(json.dumps(R, indent=1))
