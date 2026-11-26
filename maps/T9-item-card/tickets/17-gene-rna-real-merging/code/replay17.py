#!/usr/bin/env python3
"""T9-17 replay of merged RNA entries from L1: for a deterministic sample (seed) of v2 items, read the representative and all listed member records straight from the L1 parts
(not from the pass-1 spill), re-check the clustering rule, rebuild every member sequence from the representative and the substitution lists, re-render the body and compare sha256 / n_bytes with the table.
usage: replay17.py OUT N SEED RESULT.json [--tamper]   (--tamper flips one nucleotide of each representative: every sample must then fail = negative control)"""
import os, sys
if os.environ.get('PYTHONHASHSEED') != '0':
    os.environ['PYTHONHASHSEED'] = '0'; os.execv(sys.executable, [sys.executable, '-s'] + sys.argv)
import collections, glob, hashlib, json, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
import c17, rnalib17 as RL
import genelib as GL
UNITS = {'9648aba423ff66ac49c4b9b8dc1782f536d077776f1740c25ea26c61631ef7f7': c17.B1 + 'input-9648aba423ff66ac', '599cc951defbabc8': c17.B1 + 'input-599cc951defbabc8', '21414b5e6a35aa65': c17.B1 + 'input-21414b5e6a35aa65'}
UNITS = {k[:16]: v for k, v in UNITS.items()}
NSL = {'9648aba423ff66ac': 'rnacentral', '599cc951defbabc8': 'silva', '21414b5e6a35aa65': 'silva'}
SRC = {'9648aba423ff66ac': 0, '599cc951defbabc8': 1, '21414b5e6a35aa65': 2}
LABEL = {0: 'RNAcentral', 1: 'SILVA SSU', 2: 'SILVA LSU'}
RNAC = __import__('re').compile(r'^(URS\w+) (.*)$')
cache = {}
TAG = os.environ.get('C17_TAG', 'f')

_pf = {}; _rg = {}
def rec(record_id):
    """one L1 record by record_id: part found by cumulative row counts, then only the row group holding the ordinal is read."""
    key16, ordn = record_id.split(':')[0][:16], int(record_id.split(':')[-1])
    ps = cache.get(key16)
    if ps is None:
        ps = cache[key16] = sorted(glob.glob(UNITS[key16] + '/records/part-*.parquet'))
        cache[(key16, 'idx')] = [pq.ParquetFile(p).metadata.num_rows for p in ps]
    idx = cache[(key16, 'idx')]; s = 0
    for p, n in zip(ps, idx):
        if ordn < s + n:
            f = _pf.get(p)
            if f is None: f = _pf[p] = pq.ParquetFile(p)
            j = ordn - s; g0 = 0
            for g in range(f.metadata.num_row_groups):
                m = f.metadata.row_group(g).num_rows
                if j < g0 + m: break
                g0 += m
            t = _rg.get((p, g))
            if t is None:
                if len(_rg) > 48: _rg.clear()
                t = _rg[(p, g)] = f.read_row_group(g, columns=['record_id', 'ordinal', 'payload'])
            assert t['record_id'][j - g0].as_py() == record_id, (record_id, t['record_id'][j - g0].as_py())
            return t['payload'][j - g0].as_py(), key16
        s += n
    raise KeyError(record_id)

def main():
    out, N, seed, res = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; tamper = '--tamper' in sys.argv
    items = pa.concat_tables([pq.read_table(f) for f in sorted(glob.glob(out + '/items-' + TAG + '/rna-pack-v2/b*.parquet'))])
    mem = collections.defaultdict(list)
    for f in sorted(glob.glob(out + '/members-' + TAG + '/b*.parquet')):
        t = pq.read_table(f)
        for r in t.to_pylist(): mem[r['rep_sid']].append(r)
    lnk = collections.defaultdict(list)
    for f in sorted(glob.glob(out + '/links-' + TAG + '/b*.parquet')):
        for r in pq.read_table(f).to_pylist(): lnk[r['rep_sid']].append(r)
    rfam_name = {r['acc']: r['name'] for r in pq.read_table(c17.BR + '/rfam-families.parquet').to_pylist()}
    rfam_of_gene = {r['gene']: r['xref_acc'] for r in pq.read_table(c17.BR + '/ens-gene-xrefs.parquet').to_pylist() if r['xref_db'] == 'rfam'}
    rows = items.to_pylist(); rnd = random.Random(seed)
    merged = [r for r in rows if r['n_members'] > 0]; linkonly = [r for r in rows if r['n_members'] == 0]
    samp = rnd.sample(merged, min(N, len(merged))) + rnd.sample(linkonly, min(N // 4, len(linkonly)))
    samp.sort(key=lambda r: (r['l1_key'], r['l1_ordinal']))
    ok = 0; bad = []; chk = collections.Counter()
    for r in samp:
        rid = '%s:%012d' % (r['l1_key'], r['l1_ordinal'])
        p, k16 = rec(rid)
        s = p['sequence']
        if tamper: s = ('A' if s[0] != 'A' else 'C') + s[1:]
        src = SRC[k16]; sid = p['source_record_id'] if src == 0 else ('SSU:' if src == 1 else 'LSU:') + p['source_record_id']
        rest = (RNAC.match(p['sequence_header']).group(2) if src == 0 else p['sequence_header'][len(p['source_record_id']):].strip())
        mrows = []; good = True
        rn = c17.norm(s)
        for m in sorted(mem.get(sid, []), key=lambda m: (-m['member_len'], m['member_src'], m['member_sid'])):
            q, _ = rec(m['member_record_id']); mn = c17.norm(q['sequence'])
            rb = list(rn[:m['member_len']])
            for pos, b in zip(m['sub_pos'], m['sub_base']): rb[pos] = b
            if ''.join(rb) != mn: good = False; chk['reconstruct_fail'] += 1
            ham = sum(1 for a, b in zip(mn, rn) if a != b)
            if m['relation'] == 'exact' and mn != rn: good = False; chk['exact_not_equal'] += 1
            if m['relation'] == 'near' and (ham > int(RL.SUB_FRAC * len(mn)) or len(mn) < RL.LEN_FRAC * len(rn) or mn[:RL.HEAD_K] != rn[:RL.HEAD_K]): good = False; chk['near_rule_fail'] += 1
            if m['relation'] == 'near' and ham != m['n_sub']: good = False; chk['nsub_mismatch'] += 1
            chk['members_checked'] += 1
            mrows.append({'sid': m['member_sid'], 'src_label': LABEL[m['member_src']], 'length': m['member_len'], 'n_sub': m['n_sub'], 'relation': m['relation'], 'rep_len': m['rep_len'], 'tax': (m['member_hdr_rest'] if m['member_src'] > 0 else None)})
        ls = sorted({(l['tx'], l['gene'], l['symbol'], l['gene_biotype']) for l in lnk.get(sid, [])}, key=lambda x: (x[1], x[0]))
        genes = sorted({x[1] for x in ls}); lstat = None if not ls else ('merged' if len(genes) == 1 else 'candidate_multi_locus')
        shown = [{'tx': a, 'gene': g, 'symbol': s_, 'gene_biotype': b} for a, g, s_, b in ls[:RL.LINK_CAP]]
        fam = sorted({rfam_of_gene[g] for g in genes if g in rfam_of_gene}); famr = [(a, rfam_name.get(a) or 'name not in Rfam.cm') for a in fam]
        body = RL.render_rna_merge_v2({'ns': NSL[k16], 'accession': p['source_record_id'], 'header_rest': rest, 'length': len(s), 'sequence': s, 'subunit': 'SSU ' if src == 1 else 'LSU '}, mrows, shown, len(ls), lstat, famr)
        b = body.encode()
        same = hashlib.sha256(b).hexdigest() == r['content_sha256'] and len(b) == r['n_bytes']
        if good and same: ok += 1
        else: bad.append({'item_id': r['item_id'], 'sha_equal': same, 'rule_ok': good})
        chk['items'] += 1
    o = {'tamper': tamper, 'sampled': len(samp), 'merged_items_in_table': len(merged), 'link_only_items_in_table': len(linkonly), 'seed': seed, 'passed': ok, 'failed': len(bad), 'checks': dict(chk), 'failures_first10': bad[:10]}
    json.dump(o, open(res, 'w'), indent=1); print(json.dumps(o, indent=1))

if __name__ == '__main__':
    main()
