#!/usr/bin/env python3
"""T9-07 independent exact-sequence screen of the FINAL RNA/SILVA set.  usage: final_screen.py --out OUT --json RESULT
Re-reads the sequence column of every L1 unit directly (not the builder's events), hashes norm(shown) and norm(full) like the registry, and counts
exact registry hits (DeepSTARR val/test, BEACON/GUE) over ALL records; then removes the records held by patch/isolation_hold/rna.parquet.
Expected: hits_total == held records, residual == 0.  Positive control: DeepSTARR sequences read through reader.py hash into the registry; a one-letter mutation does not."""
import glob, hashlib, json, multiprocessing as mp, os, re, sys, time
sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data/ops'); sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data')
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
B1 = '/nas/nas3/users/wzc/datasets/nas4-supplemental/l1/20261101/'
UNITS = {'rnacentral': B1 + 'input-9648aba423ff66ac', 'silva-ssu': B1 + 'input-599cc951defbabc8', 'silva-lsu': B1 + 'input-21414b5e6a35aa65'}
RNA_MAX = 16384
norm = lambda s: re.sub(r'\s+', '', s).upper().replace('U', 'T')
G = {}


def init(out):
    r = json.load(open(out + '/protected/nuc_sha256.json'))
    G['reg'] = {**r['deepstarr_valtest'], **r['beacon_gue']}


def job(a):
    tag, fp = a
    t = pq.read_table(fp, columns=['ordinal', 'payload'])
    seq = pc.struct_field(t.column('payload'), 'sequence').to_pylist(); ords = t.column('ordinal').to_pylist()
    hits = []
    for o, s in zip(ords, seq):
        if not s:
            continue
        hs = {hashlib.sha256(norm(s).encode()).hexdigest(), hashlib.sha256(norm(s[:RNA_MAX]).encode()).hexdigest()}
        for h in hs:
            if h in G['reg']:
                hits.append((int(o), G['reg'][h])); break
    return tag, os.path.basename(fp), len(seq), hits


def main():
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--json', required=True); a = ap.parse_args()
    t0 = time.time()
    W = int(float(os.environ.get('RESOURCE_CPU_CORES', 8)))
    jobs = [(tag, f) for tag, U in UNITS.items() for f in sorted(glob.glob(U + '/records/part-*.parquet'))]
    held = pq.read_table(a.out + '/patch/isolation_hold/rna.parquet', columns=['item_id', 'l1_key', 'l1_ordinal']).to_pylist()
    held_set = {(r['item_id'].split(':')[1], r['l1_key'][:16], r['l1_ordinal']) for r in held}
    keymap = {'rnacentral': '9648aba423ff66ac', 'silva-ssu': '599cc951defbabc8', 'silva-lsu': '21414b5e6a35aa65'}
    total = 0; hits_all = []; n = 0
    with mp.Pool(W, initializer=init, initargs=(a.out,)) as pool:
        for tag, name, nrec, hits in pool.imap_unordered(job, jobs):
            n += nrec
            for o, lab in hits:
                hits_all.append((tag, o, lab))
    ns = {'rnacentral': 'rnacentral', 'silva-ssu': 'silva', 'silva-lsu': 'silva'}
    resid = [h for h in hits_all if (ns[h[0]], keymap[h[0]], h[1]) not in held_set]
    held_missing = [x for x in held_set if not any((ns[h[0]], keymap[h[0]], h[1]) == x for h in hits_all)] if len(held_set) < 5000 else None
    # positive control
    from l1_v3 import reader
    r = json.load(open(a.out + '/protected/nuc_sha256.json'))
    ctrl = {'n': 0, 'hit': 0, 'mutated_hit': 0}
    for rid_sample in sorted(r['deepstarr_valtest'].values())[:30]:
        pass
    import pyarrow.parquet as pq2
    cat = pq2.read_table('/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/nas4-supplemental.parquet', columns=['key', 'source_uri', 'output']).to_pylist()
    ds_units = [c for c in cat if c['source_uri'].endswith('Sequences_Test.fa')]
    f0 = sorted(glob.glob(ds_units[0]['output'] + '/records/part-*.parquet'))[0]
    ids = [x for x in pq.read_table(f0, columns=['record_id']).column(0).to_pylist() if x.startswith(ds_units[0]['key'])][:25]
    reg = {**r['deepstarr_valtest']}
    for rid in ids:
        s = reader.read_record(rid, dataset='nas4-supplemental', columns=['payload'])['payload']['sequence']
        ctrl['n'] += 1; ctrl['hit'] += hashlib.sha256(norm(s).encode()).hexdigest() in reg
        m = ('A' if s[0] != 'A' else 'C') + s[1:]
        ctrl['mutated_hit'] += hashlib.sha256(norm(m).encode()).hexdigest() in reg
    res = {'records_scanned': n, 'registry': {'deepstarr_valtest': len(r['deepstarr_valtest']), 'beacon_gue': len(r['beacon_gue'])}, 'exact_hits_all_records': len(hits_all),
           'held_by_patch': len(held_set), 'residual_exact_hits_not_held': len(resid), 'residual_examples': resid[:5], 'held_without_a_hit_in_this_scan': held_missing if held_missing is None else len(held_missing),
           'hits_by_label_prefix': {}, 'positive_control_deepstarr_via_reader': ctrl, 'seconds': round(time.time() - t0, 1)}
    for tag, o, lab in hits_all:
        k = lab.split('#')[0].split(':')[0]
        res['hits_by_label_prefix'][k] = res['hits_by_label_prefix'].get(k, 0) + 1
    json.dump(res, open(a.json, 'w'), indent=1); print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
