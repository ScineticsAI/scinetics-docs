#!/usr/bin/env python3
"""T9-04: protected-sequence registries for the protein pack.
A: screen-v1 seq_sha256.json keys (BEACON/GUE benchmark sequences) -> list of hex digests.
B: ProteinGym (source-541cbb704438) record sequences (any payload field named *sequence*), as the rendered sequence line
   '<|prot_aa_start|>SEQ<|prot_aa_end|>': sorted uint64 prefixes (seqB_prefix.npy) + full digests (seqB_full.json: hex list).
Reads L1 v2 outputs read-only. Re-run safe: outputs written to temp then renamed.
usage: protected_registry.py OUT_DIR PROCS
"""
import glob, hashlib, json, multiprocessing as mp, os, sys, time, collections
import numpy as np, pyarrow.parquet as pq

CAT = '/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/source-541cbb704438.parquet'
SCREEN = '/nas/nas3/users/wzc/datasets/three-pools-v1/screen-v1/protected/seq_sha256.json'
B0, B1 = '<|prot_aa_start|>', '<|prot_aa_end|>'


def scan(out_dir):
    seen_cols = collections.Counter()
    hs = set()
    nrec = 0
    nseq = 0
    for f in sorted(glob.glob(out_dir + '/**/records/*.parquet', recursive=True)):
        try:
            pf = pq.ParquetFile(f)
            t = pf.schema_arrow.field('payload').type
        except Exception:
            continue
        names = [t.field(i).name for i in range(t.num_fields)] if hasattr(t, 'num_fields') else []
        cols = ['payload.' + n for n in names if 'sequence' in n.lower()]
        for n in cols:
            seen_cols[n] += 1
        if not cols:
            continue
        tab = pq.read_table(f, columns=cols)
        for c in tab.columns:
            for s in c.to_pylist():
                if isinstance(s, str) and len(s) >= 20 and s.replace('-', '').replace('*', '').isalpha():
                    hs.add(hashlib.sha256((B0 + s + B1).encode()).digest()); nseq += 1
        nrec += tab.num_rows
    return hs, nrec, dict(seen_cols), nseq


def main(out, procs):
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    a = json.load(open(SCREEN))
    json.dump(sorted(a), open(out + '/seqA_sha256.json.tmp', 'w')); os.replace(out + '/seqA_sha256.json.tmp', out + '/seqA_sha256.json')
    outs = sorted({r['output'].split('/members/')[0].split('/packed/')[0] for r in pq.read_table(CAT, columns=['output']).to_pylist()})
    # members/ and packed/ sit under the input dir; scan the input dir once
    with mp.get_context('fork').Pool(procs) as pool:
        res = pool.map(scan, outs, chunksize=1)
    allh = set()
    nrec = 0
    cols = collections.Counter()
    nseq_total = 0
    for hs, n, c, ns in res:
        allh |= hs; nrec += n; cols.update(c); nseq_total += ns
    arr = sorted(allh)
    pref = np.array([int.from_bytes(h[:8], 'big') for h in arr], dtype=np.uint64)
    pref.sort()
    np.save(out + '/seqB_prefix.tmp.npy', pref); os.replace(out + '/seqB_prefix.tmp.npy', out + '/seqB_prefix.npy')
    json.dump([h.hex() for h in arr], open(out + '/seqB_full.json.tmp', 'w')); os.replace(out + '/seqB_full.json.tmp', out + '/seqB_full.json')
    json.dump(sorted(h.hex() for h in arr), open(out + '/seqB_full_hits_index.json.tmp', 'w'))
    os.replace(out + '/seqB_full_hits_index.json.tmp', out + '/seqB_full_hits_index.json')
    info = {'registry_A_keys': len(a), 'inputs_scanned': len(outs), 'records_with_sequence_field': nrec, 'sequence_strings_hashed': nseq_total,
            'distinct_rendered_seq_lines': len(arr), 'distinct_prefix64': int(len(np.unique(pref))), 'sequence_fields': dict(cols),
            'seconds': round(time.time() - t0, 1)}
    json.dump(info, open(out + '/registry_info.json', 'w'), indent=1)
    print(json.dumps(info))


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]))
