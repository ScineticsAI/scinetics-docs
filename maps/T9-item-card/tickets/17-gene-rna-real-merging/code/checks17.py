#!/usr/bin/env python3
"""T9-17 invariant and isolation checks over the RNA merge tables.  usage: checks17.py OUT TAG RESULT.json"""
import os, sys, json, glob, collections, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import duckdb, pyarrow.parquet as pq
import c17, rnalib17 as RL
import genelib as GL
out, tag, res = sys.argv[1:4]
con = duckdb.connect(); con.execute("PRAGMA threads=16"); con.execute("PRAGMA memory_limit='40GB'")
q = lambda s: con.execute(s).fetchall()
v2 = "read_parquet('%s/items-%s/rna-pack-v2/*.parquet')" % (out, tag); mem = "read_parquet('%s/members-%s/*.parquet')" % (out, tag)
led = "read_parquet('%s/ledger-%s/*.parquet')" % (out, tag); lnk = "read_parquet('%s/links-%s/*.parquet')" % (out, tag); ev = "read_parquet('%s/events-%s/*.parquet')" % (out, tag)
R = {}
R['v2_items'] = q("select count(*) from %s" % v2)[0][0]
R['v2_distinct_item_ids'] = q("select count(distinct item_id) from %s" % v2)[0][0]
R['members_rows'] = q("select count(*) from %s" % mem)[0][0]
R['members_distinct_record_ids'] = q("select count(distinct member_record_id) from %s" % mem)[0][0]
R['member_is_also_rep'] = q("select count(*) from %s m join %s v on v.item_id = case when m.member_src=0 then 'B:rnacentral:'||m.member_sid else 'B:silva:'||m.member_sid end" % (mem, v2))[0][0]
R['members_whose_rep_has_no_item'] = q("select count(*) from %s m where rep_sid not in (select anchor_value from %s)" % (mem, v2))[0][0]
R['n_members_column_equals_member_rows'] = q("select count(*) from %s v left join (select rep_sid, count(*) c from %s group by 1) m on m.rep_sid=v.anchor_value where coalesce(m.c,0) <> v.n_members" % (v2, mem))[0][0]
R['ledger_rows'] = q("select count(*) from %s" % led)[0][0]; R['ledger_distinct_record_ids'] = q("select count(distinct record_id) from %s" % led)[0][0]
R['ledger_by_state'] = dict(q("select state, count(*) from %s group by 1" % led))
R['ledger_member_states_equal_member_rows'] = q("select count(*) from %s where state like 'member_%%'" % led)[0][0] == R['members_rows']
R['recipe_code_sha_equals_file'] = q("select count(*) from %s where recipe_code_sha256 <> '%s'" % (v2, RL.SELF_SHA256))[0][0] == 0
R['bad_split_values'] = q("select count(*) from %s where split not in ('train','dev','test')" % v2)[0][0]
# split rule: strictest member
rank = {'train': 0, 'dev': 1, 'test': 2}
bad = 0; n = 0
rows = q("select v.anchor_ns, v.anchor_value, v.split, list(distinct m.member_src), list(distinct m.member_sid) from %s v join %s m on m.rep_sid = v.anchor_value group by 1,2,3 using sample 200000" % (v2, mem)) if False else []
sample = con.execute("select v.anchor_ns, v.anchor_value, v.split from %s v where n_members > 0 using sample 50000 rows (system, 7)" % v2).fetchall() if False else []
vs = {r[1]: (r[0], r[2]) for r in con.execute("select anchor_ns, anchor_value, split from %s where n_members>0 and hash(anchor_value) %% 40 = 0" % v2).fetchall()}
ms = collections.defaultdict(list)
for rep, sid, src in con.execute("select rep_sid, member_sid, member_src from %s where hash(rep_sid) %% 40 = 0" % mem).fetchall(): ms[rep].append(('rnacentral' if src == 0 else 'silva', sid))
for rep, (ns, sp) in vs.items():
    if rep not in ms: continue
    n += 1
    sps = [GL.split_of(ns, rep)] + [GL.split_of(a, b) for a, b in ms[rep]]
    if max(sps, key=lambda x: rank[x]) != sp: bad += 1
R['split_rule_checked_entries'] = n; R['split_rule_mismatch'] = bad
# isolation
reg = json.load(open(c17.OUT07 + '/protected/nuc_sha256.json')); R['protected_registry_sizes'] = {k: len(v) for k, v in reg.items()}
broad = json.load(open(c17.OUT07 + '/protected/nuc_sha256_broad.json')) if os.path.exists(c17.OUT07 + '/protected/nuc_sha256_broad.json') else {}
allreg = set(reg['deepstarr_valtest']) | set(reg['beacon_gue'])
for k, v in broad.items():
    if isinstance(v, (dict, list)): allreg |= set(v)
R['union_registry_size'] = len(allreg)
import pyarrow as pa
con.register('reg', pa.table({'h': pa.array(sorted(allreg))}))
R['members_with_sha_in_registry'] = q("select count(*) from %s where member_sha256 in (select h from reg)" % mem)[0][0]
R['reps_with_sha_in_registry_from_spill'] = q("select count(*) from read_parquet('%s/side/rna_bucket/g*/b*.parquet') s where s.sha in (select h from reg) and s.record_id in (select l1_key||':'||lpad(cast(l1_ordinal as varchar),12,'0') from %s)" % (out, v2))[0][0]
R['all_records_with_sha_in_registry_in_spill'] = q("select count(*) from read_parquet('%s/side/rna_bucket/g*/b*.parquet') s where s.sha in (select h from reg)" % out)[0][0]
R['events_exact_hits'] = dict(q("select channel, count(*) from %s where result = 'HIT_EXACT' group by 1" % ev))
R['events_by_result'] = dict(q("select result, count(*) from %s group by 1" % ev))
# positive control: held records of T9-07 hash into the registry (non-empty protected set), tampered copies do not
held = pq.read_table(c17.OUT07 + '/patch/isolation_hold/rna.parquet').to_pylist()[:25]
from replay17 import rec
pos = neg = 0
for h in held:
    p, _ = rec('%s:%012d' % (h['l1_key'], h['l1_ordinal'])); s = c17.norm(p['sequence'])
    full = hashlib.sha256(s.encode()).hexdigest(); shn = hashlib.sha256(c17.norm(p['sequence'][:GL.RNA_MAX]).encode()).hexdigest()
    pos += (full in allreg or shn in allreg)
    t = ('A' if s[0] != 'A' else 'C') + s[1:]
    neg += (hashlib.sha256(t.encode()).hexdigest() in allreg)
R['positive_control_held_records_hit'] = '%d/%d' % (pos, len(held)); R['negative_control_one_letter_mutants_hit'] = '%d/%d' % (neg, len(held))
R['held_records_in_ledger_as_held'] = R['ledger_by_state'].get('held')
json.dump(R, open(res, 'w'), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
