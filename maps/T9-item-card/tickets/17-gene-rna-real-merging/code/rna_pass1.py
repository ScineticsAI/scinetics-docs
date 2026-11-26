#!/usr/bin/env python3
"""T9-17 pass 1: read every RNAcentral 27.0 and SILVA 138.1 L1 record, normalise the sequence (upper case, U->T), hash it, and spill the record into one of
NB buckets by the hash of its first 32 normalised nt (so that all records that can be near-identical in the 'same start, ungapped' sense land in one bucket).
usage: rna_pass1.py OUT [--limit-groups K]   (sharded by RESOURCE_SHARD_INDEX / COUNT over part groups; a Pool inside the node)
Output OUT/side/rna_bucket/g<group>/b<bucket>.parquet and OUT/side/rna_bucket/g<group>.done (stats).  A group whose .done exists is skipped.
Columns: record_id, ordinal, src (0 rnacentral, 1 silva-ssu, 2 silva-lsu), sid, tclass, hdr_rest, length, sha, head, status ('ok' or the v1 exclusion reason), seq (original)."""
import glob, hashlib, json, multiprocessing as mp, os, re, sys, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
import c17
NB = 256
GROUP = 2
SOURCES = [(0, 'rnacentral', c17.B1 + 'input-9648aba423ff66ac'), (1, 'silva-ssu', c17.B1 + 'input-599cc951defbabc8'), (2, 'silva-lsu', c17.B1 + 'input-21414b5e6a35aa65')]
RNAC_HDR = re.compile(r'^(URS\w+) (.*)$')
TYPE_RE = re.compile(r'^(.*) from (\d+) species?$')
SCHEMA = pa.schema([('record_id', pa.string()), ('ordinal', pa.int32()), ('src', pa.int8()), ('sid', pa.string()), ('tclass', pa.string()), ('hdr_rest', pa.string()),
                    ('length', pa.int32()), ('sha', pa.string()), ('head', pa.string()), ('status', pa.string()), ('seq', pa.string())])


def parts():
    out = []
    for src, tag, U in SOURCES:
        for p in sorted(glob.glob(U + '/records/part-*.parquet')):
            out.append((src, tag, p))
    return out


def groups():
    P = parts(); return [P[i:i + GROUP] for i in range(0, len(P), GROUP)]


def do_part(src, tag, p):
    t = pq.read_table(p, columns=['record_id', 'ordinal', 'payload'])
    rids = t.column('record_id').to_pylist(); ords = [int(x) for x in t.column('ordinal').to_pylist()]
    P = t.column('payload')
    hdr = pc.struct_field(P, 'sequence_header').to_pylist(); seq = pc.struct_field(P, 'sequence').to_pylist(); sid = pc.struct_field(P, 'source_record_id').to_pylist()
    rows = {k: [] for k in SCHEMA.names}; buck = []
    for i in range(len(rids)):
        s, h, acc = seq[i] or '', hdr[i] or '', sid[i]
        status = 'ok'; rest = ''; tclass = ''
        if not s:
            status = 'missing_core:empty_sequence'
        elif src == 0:
            m = RNAC_HDR.match(h)
            if not m or m.group(1) != acc: status = 'missing_core:header'
            else:
                rest = m.group(2); mt = TYPE_RE.match(rest); tclass = mt.group(1) if mt else rest
        else:
            if not h.startswith(acc): status = 'missing_core:header'
            else: rest = h[len(acc):].strip(); tclass = 'rRNA'
        sidv = acc if src == 0 else ('SSU:' if src == 1 else 'LSU:') + acc
        n = c17.norm(s)
        head = n[:32]
        rows['record_id'].append(rids[i]); rows['ordinal'].append(ords[i]); rows['src'].append(src); rows['sid'].append(sidv); rows['tclass'].append(tclass)
        rows['hdr_rest'].append(rest); rows['length'].append(len(s)); rows['sha'].append(hashlib.sha256(n.encode()).hexdigest()); rows['head'].append(head)
        rows['status'].append(status); rows['seq'].append(s)
        buck.append(int(hashlib.sha256(head.encode()).hexdigest()[:6], 16) % NB)
    return pa.table(rows, schema=SCHEMA), np.array(buck, np.int16)


def do_group(a):
    out, gi, grp = a
    gdir = '%s/side/rna_bucket/g%04d' % (out, gi)
    if os.path.exists(gdir + '.done'): return gi, None
    t0 = time.time(); tabs = []; bks = []
    for src, tag, p in grp:
        t, b = do_part(src, tag, p); tabs.append(t); bks.append(b)
    t = pa.concat_tables(tabs); b = np.concatenate(bks)
    os.makedirs(gdir, exist_ok=True)
    for k in range(NB):
        idx = np.nonzero(b == k)[0]
        c17.atomic_write(t.take(pa.array(idx)), '%s/b%03d.parquet' % (gdir, k))
    st = {'group': gi, 'records': t.num_rows, 'status_counts': {s: int(c) for s, c in zip(*np.unique(np.array(t['status'].to_pylist()), return_counts=True))},
          'seq_chars': int(pc.sum(t['length']).as_py()), 'seconds': round(time.time() - t0, 1), 'parts': [os.path.basename(x[2]) + '@' + x[1] for x in grp]}
    json.dump(st, open(gdir + '.done.tmp', 'w')); os.replace(gdir + '.done.tmp', gdir + '.done')
    return gi, st


def work(a):
    try: return do_group(a)
    except Exception: return a[1], {'error': traceback.format_exc()}


def main():
    out = sys.argv[1]
    lim = int(sys.argv[sys.argv.index('--limit-groups') + 1]) if '--limit-groups' in sys.argv else 0
    sh, ns = int(os.environ.get('RESOURCE_SHARD_INDEX', 0)), int(os.environ.get('RESOURCE_SHARD_COUNT', 1))
    W = int(float(os.environ.get('RESOURCE_CPU_CORES', 8)))
    G = groups()
    if lim: G = G[:lim]
    mine = [(out, i, g) for i, g in enumerate(G) if i % ns == sh]
    print('groups total', len(G), 'mine', len(mine), 'procs', W, flush=True)
    t0 = time.time(); err = 0
    with mp.Pool(W) as pool:
        for gi, st in pool.imap_unordered(work, mine):
            if st and 'error' in st: err += 1; print('ERROR', gi, st['error'][-500:], flush=True)
            else: print('group', gi, 'skipped' if st is None else '%d rec %.0fs' % (st['records'], st['seconds']), flush=True)
    print('finished', len(mine), 'errors', err, round(time.time() - t0), flush=True); sys.exit(1 if err else 0)

if __name__ == '__main__':
    main()
