#!/usr/bin/env python3
"""T9-17 pass 2 (per bucket): cluster identical and near-identical RNA sequences, link them to Ensembl transcripts by exact sequence hash, render the merged entries
(recipe rna-pack v2), screen them, and write items, member table, link table, ledger rows and stats.
usage: rna_pass2.py OUT [--tag T] [--buckets lo-hi]   (sharded by RESOURCE_SHARD_INDEX/COUNT over buckets; a Pool inside)
Clustering rule (deterministic, greedy, CD-HIT style):
  records of one bucket are keyed by (first 32 normalised nt, RNA type class); order = length desc, source (RNAcentral first), accession;
  a record is an EXACT member if its normalised sequence hash equals that of an earlier representative of the key;
  else NEAR member of the first of at most REP_CAP earlier representatives r of the key with len(rec) >= LEN_FRAC*len(r) and Hamming(rec, r[:len(rec)]) <= floor(SUB_FRAC*len(rec));
  else it becomes a new representative.  Held records (isolation hold of T9-07) take no part.  Equal sequences of different RNA type class are not merged (counted).
Split of a merged entry = the strictest split among its members (test > dev > train).  A merged entry replaces the v1 item of its representative (same item_id, recipe version 2)."""
import os, sys
if os.environ.get('PYTHONHASHSEED') != '0':
    os.environ['PYTHONHASHSEED'] = '0'
    os.execv(sys.executable, [sys.executable, '-s'] + sys.argv)
import argparse, collections, glob, hashlib, json, multiprocessing as mp, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data')
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
import c17, rnalib17 as RL
import genelib as GL
import build_rna as BR
pa.set_cpu_count(1)
TOK = BR.TOK
SRC_LABEL = {0: 'RNAcentral', 1: 'SILVA SSU', 2: 'SILVA LSU'}
NS = {0: 'rnacentral', 1: 'silva', 2: 'silva'}
SPLIT_RANK = {'train': 0, 'dev': 1, 'test': 2}
ITEM_TYPES = dict(BR.ITEM_TYPES); ITEM_TYPES.update({'n_members': pa.int64(), 'n_exact': pa.int64(), 'n_near': pa.int64(), 'n_links': pa.int64(), 'link_status': pa.string(), 'n_rfam': pa.int64()})
MEM_SCHEMA = pa.schema([('rep_sid', pa.string()), ('member_sid', pa.string()), ('member_record_id', pa.string()), ('member_ordinal', pa.int32()), ('member_src', pa.int8()),
                        ('relation', pa.string()), ('member_len', pa.int32()), ('rep_len', pa.int32()), ('n_sub', pa.int32()), ('sub_pos', pa.list_(pa.int32())), ('sub_base', pa.string()),
                        ('member_sha256', pa.string()), ('orig_if_differs', pa.string()), ('member_tclass', pa.string()), ('member_hdr_rest', pa.string())])
LINK_SCHEMA = pa.schema([('rna_sid', pa.string()), ('rna_record_id', pa.string()), ('rep_sid', pa.string()), ('tx', pa.string()), ('gene', pa.string()), ('symbol', pa.string()),
                         ('gene_biotype', pa.string()), ('tx_kind', pa.string()), ('link_rule', pa.string()), ('n_genes_for_sequence', pa.int32()), ('link_status', pa.string()), ('seq_sha256', pa.string())])
LED_SCHEMA = pa.schema([('record_id', pa.string()), ('ordinal', pa.int32()), ('src', pa.int8()), ('state', pa.string()), ('reason', pa.string()), ('rep_sid', pa.string())])
EV_SCHEMA = BR.EV_SCHEMA
G = {}


def init(cfg):
    G['cfg'] = cfg
    from tokenizers import Tokenizer
    from ops.pool_mvp_v1 import screen_v1 as S
    G['tok'] = Tokenizer.from_file(TOK)
    G['sc'] = S.Screener('/nas/nas3/users/wzc/datasets/three-pools-v1/screen-v1')
    reg = json.load(open(c17.OUT07 + '/protected/nuc_sha256.json')); G['ds'] = reg['deepstarr_valtest']; G['bg'] = reg['beacon_gue']
    held = set()
    for f in ('rna', 'rna_broad'):
        t = pq.read_table('%s/patch/isolation_hold/%s.parquet' % (c17.OUT07, f))
        held |= {'%s:%012d' % (k, o) for k, o in zip(t['l1_key'].to_pylist(), t['l1_ordinal'].to_pylist())}
    G['held'] = held
    tx = collections.defaultdict(list)
    for r in pq.read_table(c17.BR + '/ens-tx-seq.parquet').to_pylist():
        tx[r['seq_sha256']].append(r)
    G['tx'] = tx
    G['rfam_of_gene'] = {r['gene']: r['xref_acc'] for r in pq.read_table(c17.BR + '/ens-gene-xrefs.parquet').to_pylist() if r['xref_db'] == 'rfam'}
    G['rfam_name'] = {r['acc']: r['name'] for r in pq.read_table(c17.BR + '/rfam-families.parquet').to_pylist()}
    G['reg'] = json.load(open(cfg['registry']))['by_source']


def hamming_subs(m, r):
    """positions (0-based) and member bases where member m (uint8 array) differs from the prefix of r."""
    n = len(m)
    d = np.nonzero(m != r[:n])[0]
    return d


def process_bucket(b):
    cfg = G['cfg']; out = cfg['out']; T = cfg['tag']
    fin = '%s/items-%s/rna-pack-v2/b%03d.parquet' % (out, T, b)
    if os.path.exists(fin): return {'bucket': b, 'skipped': True}
    t0 = time.time()
    fs = sorted(glob.glob('%s/side/rna_bucket/g*/b%03d.parquet' % (out, b)))
    t = pa.concat_tables([pq.read_table(f) for f in fs])
    R = t.to_pydict(); n = t.num_rows
    st = collections.Counter(); sh_by_key = {}; reps_by_key = collections.defaultdict(list)
    order = [i for i in range(n) if R['status'][i] == 'ok' and R['record_id'][i] not in G['held']]
    order = sorted(order, key=lambda i: (-R['length'][i], R['src'][i], R['sid'][i]))
    rep_of = {}; rel = {}; nsub = {}; subs = {}
    arr = {}
    def A(i):
        a = arr.get(i)
        if a is None:
            a = np.frombuffer(c17.norm(R['seq'][i]).encode(), np.uint8); arr[i] = a
        return a
    sha_key = {}           # (head, tclass, sha) -> rep index
    sha_any = {}           # sha -> set of tclass seen (to count equal sequences of different type)
    cap_hit = 0
    for i in order:
        key = (R['head'][i], R['tclass'][i]); sk = key + (R['sha'][i],)
        sha_any.setdefault(R['sha'][i], set()).add(R['tclass'][i])
        r0 = sha_key.get(sk)
        if r0 is not None:
            rep_of[i] = r0; rel[i] = 'exact'; nsub[i] = 0; continue
        m = R['length'][i]; found = None
        cand = reps_by_key[key]
        for r in cand[:RL.REP_CAP]:
            if m < RL.LEN_FRAC * R['length'][r]: continue
            d = hamming_subs(A(i), A(r))
            if len(d) <= int(RL.SUB_FRAC * m):
                found = r; subs[i] = d; nsub[i] = len(d); break
        if found is not None:
            rep_of[i] = found; rel[i] = 'near'; continue
        if len(cand) >= RL.REP_CAP: cap_hit += 1
        cand.append(i); sha_key[sk] = i; rep_of[i] = i; rel[i] = 'rep'
    st['records'] = n; st['ok_records'] = len(order); st['held'] = sum(1 for i in range(n) if R['record_id'][i] in G['held'])
    st['excluded_header_or_empty'] = sum(1 for i in range(n) if R['status'][i] != 'ok')
    st['same_sequence_different_type'] = sum(1 for s, v in sha_any.items() if len(v) > 1)
    st['rep_cap_hit'] = cap_hit; st['rep_cap'] = RL.REP_CAP
    # clusters
    members_of = collections.defaultdict(list)
    for i in order:
        if rel[i] != 'rep': members_of[rep_of[i]].append(i)
    link_of_sha = G['tx']
    cols = {k: [] for k in ITEM_TYPES}; mem = {k: [] for k in MEM_SCHEMA.names}; lnk = {k: [] for k in LINK_SCHEMA.names}; led = {k: [] for k in LED_SCHEMA.names}
    ev = {k: [] for k in EV_SCHEMA.names}; toks = ([], [])
    keyl1 = None
    sc, tok = G['sc'], G['tok']
    for i in range(n):
        if R['record_id'][i] in G['held']:
            led['record_id'].append(R['record_id'][i]); led['ordinal'].append(R['ordinal'][i]); led['src'].append(R['src'][i]); led['state'].append('held'); led['reason'].append('isolation_hold'); led['rep_sid'].append(None)
        elif R['status'][i] != 'ok':
            led['record_id'].append(R['record_id'][i]); led['ordinal'].append(R['ordinal'][i]); led['src'].append(R['src'][i]); led['state'].append('excluded'); led['reason'].append(R['status'][i]); led['rep_sid'].append(None)
    reg = G['reg']
    for r in sorted((i for i in order if rel[i] == 'rep'), key=lambda i: (R['src'][i], R['sid'][i])):
        ms = sorted(members_of.get(r, []), key=lambda i: (-R['length'][i], R['src'][i], R['sid'][i]))
        # exact-sequence links of the representative and of its members
        shas = [R['sha'][r]] + [R['sha'][i] for i in ms if R['sha'][i] != R['sha'][r]]
        txs = {}
        for h in dict.fromkeys(shas):
            for x in link_of_sha.get(h, []):
                txs[x['tx']] = x
        txl = sorted(txs.values(), key=lambda x: (x['gene'], x['tx']))
        genes = sorted({x['gene'] for x in txl})
        lstat = None if not txl else ('merged' if len(genes) == 1 else 'candidate_multi_locus')
        if not ms and not txl:
            led['record_id'].append(R['record_id'][r]); led['ordinal'].append(R['ordinal'][r]); led['src'].append(R['src'][r]); led['state'].append('single_v1_item')
            led['reason'].append(None); led['rep_sid'].append(R['sid'][r]); st['single_v1_item'] += 1
            continue
        # render
        s = R['seq'][r]; src = R['src'][r]; ns = NS[src]
        rec = {'ns': ns, 'accession': R['sid'][r] if src == 0 else R['sid'][r].split(':', 1)[1], 'header_rest': R['hdr_rest'][r], 'length': len(s), 'sequence': s,
               'subunit': 'SSU ' if src == 1 else 'LSU '}
        mrows = [{'sid': R['sid'][i], 'src_label': SRC_LABEL[R['src'][i]], 'length': R['length'][i], 'n_sub': nsub[i], 'relation': rel[i], 'rep_len': R['length'][r], 'tax': (R['hdr_rest'][i] if R['src'][i] > 0 else None)} for i in ms]
        shown_links = [{'tx': x['tx'], 'gene': x['gene'], 'symbol': x['symbol'], 'gene_biotype': x['gene_biotype']} for x in txl[:RL.LINK_CAP]]
        fam = sorted({G['rfam_of_gene'][g] for g in genes if g in G['rfam_of_gene']})
        famr = [(a, G['rfam_name'].get(a) or 'name not in Rfam.cm') for a in fam]
        body = RL.render_rna_merge_v2(rec, mrows, shown_links, len(txl), lstat, famr)
        b_ = body.encode('utf-8'); ch = hashlib.sha256(b_).hexdigest()
        av = R['sid'][r]; item_id = 'B:%s:%s' % (ns, av)
        sp = max((GL.split_of(NS[R['src'][i]], R['sid'][i]) for i in [r] + ms), key=lambda x: SPLIT_RANK[x])
        lic_src = {'rnacentral' if R['src'][i] == 0 else 'silva' for i in [r] + ms}
        if txl: lic_src.add('ensembl')
        if fam: lic_src.add('rfam')
        lic = sorted(reg[x]['tag'] + ':' + x for x in lic_src)
        lstrict = 'INTERNAL_RESEARCH_USER_APPROVED' if any(reg[x]['tag'] == 'INTERNAL_RESEARCH_USER_APPROVED' for x in lic_src) else 'CLEAN_ALLOW'
        key = R['record_id'][r].split(':')[0]
        nex = sum(1 for i in ms if rel[i] == 'exact')
        row = {'item_id': item_id, 'logical_id': item_id, 'item_type': 'B', 'anchor_ns': ns, 'anchor_value': av, 'chunk_idx': None, 'n_chunks': None,
               'provenance': 'rendered', 'recipe_id': 'rna-pack', 'recipe_version': 2, 'recipe_code_sha256': RL.SELF_SHA256, 'content_sha256': ch,
               'n_chars': len(body), 'n_bytes': len(b_), 'n_tokens_text': None,
               'facets_total_by_kind': json.dumps({'annot': 1, 'member': len(ms), 'ens_link': len(txl), 'rfam': len(fam), 'seq': 1}, sort_keys=True),
               'facets_kept_by_kind': json.dumps({'annot': 1, 'member': min(len(ms), RL.MEMBER_LIST_CAP), 'ens_link': len(shown_links), 'rfam': len(fam), 'seq': 1}, sort_keys=True),
               'facets_truncated': len(ms) > RL.MEMBER_LIST_CAP or len(txl) > RL.LINK_CAP, 'withheld_protected': 0, 'withheld_license': 0,
               'evidence_best': 2, 'evidence_worst': 2 if (lstat != 'candidate_multi_locus') else 5, 'license_id': lstrict, 'license_ids': lic, 'split': sp,
               'exposure_group': 'ent:%s:%s' % (ns, av), 'parent_ids': ['%s:%s' % (ns, av)] + ['%s:%s' % (NS[R['src'][i]], R['sid'][i]) for i in ms[:RL.MEMBER_LIST_CAP]],
               'build_id': cfg['build_id'], 'build_seed': cfg['seed'], 'l1_dataset': 'nas4-supplemental', 'l1_key': key, 'l1_ordinal': R['ordinal'][r], 'reviewed': False,
               'license_verdict': lstrict, 'license_mode': 'registry:t917_user_decision_20261112', 'n_facets': 2 + min(len(ms), RL.MEMBER_LIST_CAP) + len(shown_links) + len(fam),
               'seq_len': len(s), 'seq_shown': min(len(s), GL.RNA_MAX), 'n_members': len(ms), 'n_exact': nex, 'n_near': len(ms) - nex, 'n_links': len(txl), 'link_status': lstat, 'n_rfam': len(fam)}
        for k in cols: cols[k].append(row[k])
        st['v2_items'] += 1; st['v2_bytes'] += len(b_); st['v2_members'] += len(ms); st['v2_exact'] += nex; st['v2_near'] += len(ms) - nex
        if txl: st['v2_items_with_link'] += 1
        if txl and not ms: st['v2_link_only_items'] += 1
        if ms: st['v2_merged_items'] += 1
        if lstat == 'candidate_multi_locus': st['v2_candidate_multi_locus'] += 1
        # ledger rows
        led['record_id'].append(R['record_id'][r]); led['ordinal'].append(R['ordinal'][r]); led['src'].append(src); led['state'].append('rep_v2_item'); led['reason'].append(None); led['rep_sid'].append(av)
        for i, m_ in zip(ms, mrows):
            led['record_id'].append(R['record_id'][i]); led['ordinal'].append(R['ordinal'][i]); led['src'].append(R['src'][i]); led['state'].append('member_' + rel[i]); led['reason'].append(None); led['rep_sid'].append(av)
            d = subs.get(i, np.zeros(0, np.int64)); nrm = c17.norm(R['seq'][i])
            mem['rep_sid'].append(av); mem['member_sid'].append(R['sid'][i]); mem['member_record_id'].append(R['record_id'][i]); mem['member_ordinal'].append(R['ordinal'][i])
            mem['member_src'].append(R['src'][i]); mem['relation'].append(rel[i]); mem['member_len'].append(R['length'][i]); mem['rep_len'].append(R['length'][r]); mem['n_sub'].append(len(d))
            mem['sub_pos'].append([int(x) for x in d]); mem['sub_base'].append(''.join(nrm[int(x)] for x in d)); mem['member_sha256'].append(R['sha'][i])
            mem['orig_if_differs'].append(None if R['seq'][i] == nrm else R['seq'][i]); mem['member_tclass'].append(R['tclass'][i]); mem['member_hdr_rest'].append(R['hdr_rest'][i])
            # lossless check: member = (rep normalised prefix with the listed substitutions)
            rr = c17.norm(R['seq'][r])[:R['length'][i]]
            rb = list(rr)
            for x in d: rb[int(x)] = nrm[int(x)]
            if ''.join(rb) != nrm: st['reconstruct_fail'] += 1
            st['reconstruct_checked'] += 1
        for x in txl:
            for i in [r] + ms:
                if R['sha'][i] == x['seq_sha256']:
                    lnk['rna_sid'].append(R['sid'][i]); lnk['rna_record_id'].append(R['record_id'][i]); lnk['rep_sid'].append(av); lnk['tx'].append(x['tx']); lnk['gene'].append(x['gene'])
                    lnk['symbol'].append(x['symbol']); lnk['gene_biotype'].append(x['gene_biotype']); lnk['tx_kind'].append(x['kind']); lnk['link_rule'].append('exact_sequence_sha256_v1')
                    lnk['n_genes_for_sequence'].append(len({y['gene'] for y in link_of_sha[x['seq_sha256']]})); lnk['link_status'].append('merged' if len({y['gene'] for y in link_of_sha[x['seq_sha256']]}) == 1 else 'candidate_multi_locus')
                    lnk['seq_sha256'].append(x['seq_sha256'])
        # protected screens over the body, all splits
        full = R['sha'][r]; shn = hashlib.sha256(c17.norm(s[:GL.RNA_MAX]).encode()).hexdigest()
        for hx in {full, shn}:
            for nm, rg in (('deepstarr_valtest', G['ds']), ('beacon_gue', G['bg'])):
                if hx in rg:
                    ev['item_id'].append(item_id); ev['split'].append(sp); ev['channel'].append('seq_sha:' + nm); ev['result'].append('HIT_EXACT'); ev['evidence'].append(str(rg[hx])); st['hit:seq_sha:' + nm] += 1
        for chn, res, evd in sc.screen_body(body):
            st['%s:%s' % (chn, res)] += 1
            if res != 'PASS_SCOPED':
                ev['item_id'].append(item_id); ev['split'].append(sp); ev['channel'].append(chn); ev['result'].append(res); ev['evidence'].append(evd or '')
        if int(ch[:8], 16) % 1000 == 0:
            toks[0].append(item_id); toks[1].append(len(tok.encode(body).ids))
    # records that are representatives of nothing and members of nothing were handled above (single_v1_item); everything else must have a ledger row
    st['ledger_rows'] = len(led['record_id'])
    st['v1_items_removed_members'] = st['v2_members']
    st['sum_records_check'] = st['ledger_rows'] - n          # must be 0
    # stats on all clusters including singletons
    sizes = collections.Counter()
    for r in (i for i in order if rel[i] == 'rep'): sizes[1 + len(members_of.get(r, []))] += 1
    st['cluster_size_hist'] = {str(k): v for k, v in sorted(sizes.items())}
    st['n_clusters_all'] = sum(sizes.values())
    st['max_cluster'] = max(sizes) if sizes else 0
    st['seq_chars_ok'] = int(sum(R['length'][i] for i in order))
    st['seq_chars_reps'] = int(sum(R['length'][i] for i in order if rel[i] == 'rep'))
    tbl = pa.table({k: pa.array(v, type=ITEM_TYPES[k]) for k, v in cols.items()})
    if tbl.num_rows: tbl = tbl.take(pc.sort_indices(tbl['item_id']))
    outs = [('members-%s' % T, pa.table({k: pa.array(v, type=MEM_SCHEMA.field(k).type) for k, v in mem.items()})),
            ('links-%s' % T, pa.table({k: pa.array(v, type=LINK_SCHEMA.field(k).type) for k, v in lnk.items()})),
            ('ledger-%s' % T, pa.table({k: pa.array(v, type=LED_SCHEMA.field(k).type) for k, v in led.items()})),
            ('events-%s' % T, pa.table({k: pa.array(v, type=EV_SCHEMA.field(k).type) for k, v in ev.items()})),
            ('tokens-%s' % T, pa.table({'item_id': pa.array(toks[0], pa.string()), 'n_tokens': pa.array(toks[1], pa.int64())})),
            ('items-%s/rna-pack-v2' % T, tbl)]
    for sub, tb in outs:
        d = '%s/%s' % (out, sub); os.makedirs(d, exist_ok=True)
        pq.write_table(tb, '%s/b%03d.parquet.tmp' % (d, b), compression='zstd')
    sd = '%s/stats-%s' % (out, T); os.makedirs(sd, exist_ok=True)
    st = dict(st); st.update({'bucket': b, 'seconds': round(time.time() - t0, 1)})
    json.dump(st, open('%s/b%03d.json.tmp' % (sd, b), 'w'))
    for sub, tb in outs: os.replace('%s/%s/b%03d.parquet.tmp' % (out, sub, b), '%s/%s/b%03d.parquet' % (out, sub, b))
    os.replace('%s/b%03d.json.tmp' % (sd, b), '%s/b%03d.json' % (sd, b))
    return st


def work(b):
    try: return process_bucket(b)
    except Exception: return {'bucket': b, 'error': traceback.format_exc()}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--tag', default='main'); ap.add_argument('--buckets', default='0-255')
    ap.add_argument('--registry', default=HERE + '/../item-license-registry.t917.json'); ap.add_argument('--build-id', default='t9-17-gene-rna-merge-20261112'); ap.add_argument('--procs', type=int, default=0); ap.add_argument('--only', default='', help='comma list of buckets (overrides --buckets)'); ap.add_argument('--parity', type=int, default=-1, help='only buckets with b%%2==parity (to split a run over two tasks)')
    a = ap.parse_args()
    sh, ns = int(os.environ.get('RESOURCE_SHARD_INDEX', 0)), int(os.environ.get('RESOURCE_SHARD_COUNT', 1))
    W = a.procs or int(float(os.environ.get('RESOURCE_CPU_CORES', 8)))
    lo, hi = [int(x) for x in a.buckets.split('-')]
    mine = [b for b in range(lo, hi + 1) if (b - lo) % ns == sh and (a.parity < 0 or b % 2 == a.parity)]
    if a.only: mine = [int(x) for x in a.only.split(',')]
    cfg = {'out': a.out, 'tag': a.tag, 'seed': c17.SEED, 'registry': os.path.abspath(a.registry), 'build_id': a.build_id}
    print('buckets', len(mine), 'procs', W, flush=True)
    t0 = time.time(); err = 0
    with mp.Pool(W, initializer=init, initargs=(cfg,)) as pool:
        for r in pool.imap_unordered(work, mine):
            if 'error' in r: err += 1; print('ERROR', r['bucket'], r['error'][-800:], flush=True)
            else: print('bucket', r['bucket'], 'skipped' if r.get('skipped') else '%d rec %.0fs v2 %d' % (r['records'], r['seconds'], r.get('v2_items', 0)), flush=True)
    print('finished', len(mine), 'errors', err, round(time.time() - t0), flush=True); sys.exit(1 if err else 0)

if __name__ == '__main__':
    main()
