#!/usr/bin/env python3
"""T9-04 bridge reinforcement, stage 1: UniRef50 cluster table from the L1 uniref50 FASTA headers.
The existing bridge (protein/uniref-full-v1) maps representative id -> UniProt accession only and has no member list
(release row function-reaction-03). The L1 header carries the member count (n=) and RepID, so a cluster table with
cluster size is recoverable from L1 without touching L1/L2/old bridge files. Output (new directory, additive):
  <out>/uniref50-clusters/part-*.parquet : uniref_id, rep_accession, rep_entry_name, n_members, taxid, rep_length, l1_record_id
usage: uniref_reps.py OUT_DIR PROCS
"""
import glob, json, multiprocessing as mp, os, re, sys, time
import pyarrow as pa, pyarrow.parquet as pq

UNIT = '/nas/nas5/users/wzc/datasets/uniref50/l1/20261101-v3/input-b2e3371407c99baa'
NRE = re.compile(r' n=(\d+) ')
RRE = re.compile(r' RepID=(\S+)')


def one(args):
    f, out = args
    name = os.path.basename(f)
    fin = out + '/uniref50-clusters/' + name
    if os.path.exists(fin):
        return (name, 0, 0, 0, True)
    t = pq.read_table(f, columns=['record_id', 'accession', 'description', 'length', 'taxid'])
    py = t.to_pydict()
    n = t.num_rows
    nm, rep, ent, tax, ln, rid = [], [], [], [], [], []
    bad = 0
    for i in range(n):
        d = py['description'][i] or ''
        m = NRE.search(d); r = RRE.search(d)
        if not m or not r:
            bad += 1
        nm.append(int(m.group(1)) if m else None)
        ent.append(r.group(1) if r else None)
        a = py['accession'][i]
        rep.append(a[len('UniRef50_'):] if a.startswith('UniRef50_') else a)
    tab = pa.table({'uniref_id': py['accession'], 'rep_accession': rep, 'rep_entry_name': ent, 'n_members': pa.array(nm, pa.int64()),
                    'taxid': py['taxid'], 'rep_length': py['length'], 'l1_record_id': py['record_id']})
    os.makedirs(out + '/uniref50-clusters', exist_ok=True)
    tmp = fin + '.tmp%d' % os.getpid()
    pq.write_table(tab, tmp, compression='zstd')
    os.replace(tmp, fin)
    return (name, n, bad, sum(x for x in nm if x), False)


def main(out, procs):
    fs = sorted(glob.glob(UNIT + '/records/part-*.parquet'))
    t0 = time.time()
    with mp.get_context('fork').Pool(procs) as pool:
        res = pool.map(one, [(f, out) for f in fs], chunksize=1)
    info = {'parts': len(fs), 'records': sum(r[1] for r in res), 'unparsed_headers': sum(r[2] for r in res),
            'sum_n_members': sum(r[3] for r in res), 'skipped_existing_parts': sum(1 for r in res if r[4]),
            'seconds': round(time.time() - t0, 1), 'source_unit': UNIT}
    json.dump(info, open(out + '/uniref50-clusters.stage1.json', 'w'), indent=1)
    print(json.dumps(info))


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]))
