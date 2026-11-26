#!/usr/bin/env python3
"""T9-07 broader BEACON/GUE exact screen.  usage: broad_screen.py --out OUT --json RESULT
The screen-v1 registry (151,224 hashes) holds the `TEST QUERY` input of each case only.  Here the registry is every nucleotide string of >= 20 nt anywhere in
the 82 BEACON/GUE case files (hash of the whitespace-free, upper-case, U->T string), united with the DeepSTARR val/test hashes.  All 46,816,118 RNAcentral /
SILVA L1 records (full sequence and the displayed 16,384-nt prefix) are hashed; hits not yet in patch/isolation_hold/rna.parquet are written to
patch/isolation_hold/rna_broad.parquet (same columns; conservative exact-hit rule).  Also hashes all Ensembl cDNA/ncRNA sequences (full, first 8000)."""
import glob, hashlib, json, multiprocessing as mp, os, re, sys, time
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
SCI = '/nas/nas7/AI4AI/benchmarks/scientific-v1/prepared'
B1 = '/nas/nas3/users/wzc/datasets/nas4-supplemental/l1/20261101/'
U = {'rnacentral': B1 + 'input-9648aba423ff66ac', 'silva-ssu': B1 + 'input-599cc951defbabc8', 'silva-lsu': B1 + 'input-21414b5e6a35aa65'}
FA = {'cdna': B1 + 'input-4e1da794434cd9b1', 'ncrna': B1 + 'input-7d9b89c805173172'}
NUC = re.compile(r'[ACGTUNacgtun]{20,}')
norm = lambda s: re.sub(r'\s+', '', s).upper().replace('U', 'T')
H = lambda s: hashlib.sha256(s.encode()).hexdigest()
G = {}


def walk(x):
    if isinstance(x, str):
        yield from NUC.findall(x)
    elif isinstance(x, dict):
        for v in x.values():
            yield from walk(v)
    elif isinstance(x, list):
        for v in x:
            yield from walk(v)


def init(reg):
    G['reg'] = reg


def scan(job):
    tag, fp = job
    t = pq.read_table(fp, columns=['record_id', 'ordinal', 'payload'])
    ids = t.column('record_id').to_pylist(); ords = t.column('ordinal').to_pylist(); seq = pc.struct_field(t.column('payload'), 'sequence').to_pylist()
    hits = []
    for i, s in enumerate(seq):
        if not s:
            continue
        for q in {norm(s), norm(s[:16384]), norm(s[:8000])}:
            h = H(q)
            if h in G['reg']:
                hits.append((tag, int(ords[i]), ids[i].split(':')[0], G['reg'][h])); break
    return tag, len(seq), hits


def main():
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--json', required=True); a = ap.parse_args()
    t0 = time.time()
    bg = {}; nfiles = 0
    for f in sorted(glob.glob(SCI + '/BEACON/**/*.jsonl', recursive=True) + glob.glob(SCI + '/GUE/**/*.jsonl', recursive=True)):
        nfiles += 1
        for line in open(f):
            try:
                j = json.loads(line)
            except Exception:
                continue
            for s in walk(j):
                bg.setdefault(H(norm(s)), os.path.relpath(f, SCI))
    old = json.load(open(a.out + '/protected/nuc_sha256.json'))
    reg = dict(bg); reg.update({k: v for k, v in old['beacon_gue'].items()}); reg.update(old['deepstarr_valtest'])
    json.dump({'beacon_gue_all_strings': bg}, open(a.out + '/protected/nuc_sha256_broad.json.tmp', 'w')); os.replace(a.out + '/protected/nuc_sha256_broad.json.tmp', a.out + '/protected/nuc_sha256_broad.json')
    W = int(float(os.environ.get('RESOURCE_CPU_CORES', 8)))
    jobs = [(tag, f) for tag, u in U.items() for f in sorted(glob.glob(u + '/records/part-*.parquet'))]
    hits = []; n = 0
    with mp.Pool(W, initializer=init, initargs=(reg,)) as pool:
        for tag, nr, h in pool.imap_unordered(scan, jobs):
            n += nr; hits += h
    # Ensembl sequences
    fa = {}
    for kind, u in FA.items():
        for fp in sorted(glob.glob(u + '/records/part-*.parquet')):
            t = pq.read_table(fp, columns=['record_id', 'payload'])
            for rid, s in zip(t.column('record_id').to_pylist(), pc.struct_field(t.column('payload'), 'sequence').to_pylist()):
                if s and (H(norm(s)) in reg or H(norm(s[:8000])) in reg):
                    fa[rid] = 1
    keymap = {'rnacentral': '9648aba423ff66ac', 'silva-ssu': '599cc951defbabc8', 'silva-lsu': '21414b5e6a35aa65'}
    ns = {'rnacentral': 'rnacentral', 'silva-ssu': 'silva', 'silva-lsu': 'silva'}
    old_hold = pq.read_table(a.out + '/patch/isolation_hold/rna.parquet', columns=['item_id', 'l1_key', 'l1_ordinal']).to_pylist()
    held = {(r['l1_key'][:16], r['l1_ordinal']) for r in old_hold}
    new = [h for h in hits if (keymap[h[0]], h[1]) not in held]
    # item rows for the new hits
    need = {(h[2][:16], h[1]): h for h in new}
    rows = []
    for f in sorted(glob.glob(a.out + '/items-main/B/rna-pack-v1/*.parquet')):
        t = pq.read_table(f, columns=['item_id', 'l1_key', 'l1_ordinal', 'split']).to_pylist()
        for r in t:
            k = (r['l1_key'][:16], r['l1_ordinal'])
            if k in need:
                rows.append({'item_id': r['item_id'], 'l1_key': r['l1_key'], 'l1_ordinal': r['l1_ordinal'], 'split': r['split'], 'reason': 'isolation_hold',
                             'channel': 'seq_sha:beacon_gue_all_strings', 'protected_id': need[k][3]})
    assert len(rows) == len(new), (len(rows), len(new))
    if rows:
        pq.write_table(pa.Table.from_pylist(rows), a.out + '/patch/isolation_hold/rna_broad.parquet')
    res = {'case_files': nfiles, 'registry_all_strings': len(bg), 'registry_union_with_screen_v1_and_deepstarr': len(reg), 'records_scanned': n, 'exact_hits_total': len(hits),
           'already_held': len(hits) - len(new), 'new_hits': len(new), 'new_by_split': {s: sum(1 for r in rows if r['split'] == s) for s in ('train', 'dev', 'test')},
           'new_items': [(r['item_id'], r['split'], r['protected_id']) for r in rows], 'ensembl_cdna_ncrna_sequences_hit': len(fa), 'seconds': round(time.time() - t0, 1)}
    json.dump(res, open(a.json, 'w'), indent=1); print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
