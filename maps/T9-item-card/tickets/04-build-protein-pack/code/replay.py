#!/usr/bin/env python3
"""T9-04 replay: rebuild item bodies from L1 through the unified reader (ops/l1_v3/reader.py), independent of the
bulk part reader in build_part.py, and compare with the built item table.
usage: replay.py ITEMS_DIR N SEED OUT_JSON [dataset-substring]
Samples N item_ids (seeded sha256 order) from the item table, rebuilds each twice, compares bytes/hash/n_bytes.
"""
import glob, hashlib, json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data/ops'); sys.path.insert(0, '/nas/nas8/users/wzc/code/scinetics-data')
import pyarrow.parquet as pq
import protpack as PP
from l1_v3 import reader


def rebuild(rid, dataset, seed, build_item_id=None, override=None, nosec=False):
    row = reader.read_record(rid, dataset=dataset, columns=None)
    feats = reader.children(rid, 'features', columns=['key', 'location', 'qualifiers']).to_pylist() if True else []
    xr = reader.children(rid, 'xrefs', columns=['database', 'id', 'rest']).to_pylist()
    ln = reader.children(rid, 'lines', columns=['tag', 'text']).to_pylist()
    ln = [(r['tag'], r['text']) for r in ln]
    cc = PP.cc_blocks([t for tag, t in ln if tag == 'CC'])
    refs = PP.refs_from_lines([(tag, t) for tag, t in ln if tag in ('RN', 'RX', 'RT')])
    r = {k: row.get(k) for k in ('accession', 'entry_name', 'description', 'organism', 'taxid', 'sequence', 'length', 'src_status', 'src_gene_names', 'src_keywords')}
    F = PP.make_facets(r, [(f['key'], f['location'], f['qualifiers']) for f in feats], cc, refs,
                       [(x['database'], x['id'], x['rest']) for x in xr], dataset, override)
    item_id = 'B:uniprot:' + r['accession']
    if nosec:
        F[0]['state'] = 'withheld_protected'
    kept, total, keptn = PP.truncate(F, item_id, seed)
    if nosec:
        import render_v2
        body = render_v2.render({'anchor_value': r['accession']}, kept)
    else:
        body = PP.render({'anchor_value': r['accession']}, kept)
    return item_id, body, total, keptn


def main(items_dir, n, seed, out, sub='', seg='prot-pack-v1'):
    files = sorted(glob.glob(items_dir + '/items/B/%s/*%s*.parquet' % (seg, sub)))
    rng = random.Random(seed)
    picks = []
    # one pass over a seeded subset of parts: choose parts, then rows
    parts = rng.sample(files, min(len(files), max(1, n // 20)))
    for f in parts:
        t = pq.read_table(f, columns=['item_id', 'content_sha256', 'n_bytes', 'l1_dataset', 'l1_key', 'l1_ordinal', 'build_seed'])
        rows = t.to_pylist()
        for r in rng.sample(rows, min(len(rows), max(1, n // len(parts)))):
            picks.append(r)
    picks = picks[:n]
    bad, ok = [], 0
    for r in picks:
        rid = '%s:%012d' % (r['l1_key'], r['l1_ordinal'])
        a = rebuild(rid, r['l1_dataset'], r['build_seed'], nosec=(seg != 'prot-pack-v1'))
        b = rebuild(rid, r['l1_dataset'], r['build_seed'], nosec=(seg != 'prot-pack-v1'))
        ba, bb = a[1].encode(), b[1].encode()
        good = (ba == bb and hashlib.sha256(ba).hexdigest() == r['content_sha256'] and len(ba) == r['n_bytes'] and a[0] == r['item_id'])
        if good:
            ok += 1
        else:
            bad.append({'item_id': r['item_id'], 'twice_equal': ba == bb, 'hash_ok': hashlib.sha256(ba).hexdigest() == r['content_sha256']})
    res = {'sampled': len(picks), 'seed': seed, 'parts_sampled': len(parts), 'byte_exact': ok, 'mismatch': len(bad), 'bad': bad[:20]}
    json.dump(res, open(out, 'w'), indent=1)
    print(json.dumps(res))


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else '', sys.argv[6] if len(sys.argv) > 6 else 'prot-pack-v1')
