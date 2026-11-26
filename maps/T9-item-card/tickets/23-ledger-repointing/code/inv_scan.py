"""T9-23 step 1: read-only inventory of path-bearing columns/fields in T9 packs.  threads=1, node-3, footers + samples.
usage: python -I inv_scan.py <out.json>
shortcut: sample = up to 8 evenly spaced files x first 4000 rows per group (>= 10000 rows when the group has them); counts of
files/rows come from ALL footers; a column present only in unsampled files is missed (schema variants are counted)."""
import os, re, sys, json, glob, random, collections
import pyarrow as pa, pyarrow.parquet as pq
pa.set_cpu_count(1); pa.set_io_thread_count(1)
R6 = '/nas/nas6/users/wzc/datasets/training-items-v1/'
R3 = '/nas/nas3/users/wzc/datasets/training-items-v1/'
PACKS = {
 'A-text a-20261111-r1': R6 + 'a-20261111-r1', 'A-rep a-20261111-r1-rep': R6 + 'a-20261111-r1-rep',
 'prot-pack': R3 + 'prot-pack-s20261111', 't9-05-cpd': R3 + 't9-05-cpd-20261111',
 't9-07': R6 + 't9-07-gene-rna-20261111', 'struct-pack': R6 + 'struct-pack-s20261111',
 't9-09-zinc20': R6 + 't9-09-zinc20-20261111', 't9-09-pmc-oa': R6 + 't9-09-pmc-oa-20261111',
 't9-10': R6 + 't9-10-prot-facets-20261111', 't9-11': R6 + 't9-11-small-20261111',
 't9-12': R6 + 't9-12-cell-agg-20261112', 't9-14': R6 + 't9-14-stitch-facets-20261112',
 't9-15': R6 + 't9-15-cpd-facets-20261112', 't9-16': R6 + 't9-16-facets-20261112',
 't9-17': R6 + 't9-17-gene-rna-merge-20261112', 't9-19': R6 + 't9-19-relmeas-20261112',
 't9-20': R6 + 't9-20-qm-facets-20261112', 't9-22': R6 + 't9-22-defn-text-20261112'}
KEYRE = re.compile(r'(^|_)(l1_key|l1_ordinal|ordinal|unit_id|record_id|rid|key|id_tag|dataset|source_refs|l1|member|v3_unit|v2_unit|v2_output)(_|$)')
HIT = lambda s: len(s) < 1000 and not any(c in s for c in ' \n\t') and (s.startswith('/nas') or 'l1/' in s or 'input-' in s or '_catalog' in s)
PRE = re.compile(r'^(/[^/]+){1,6}')

def norm(rel):
    return re.sub(r'\d+', 'N', re.sub(r'[0-9a-f]{8,}', 'H', rel))

def prefix(p):
    parts = p.split('/')
    out = []
    for c in parts[:8]:
        if c.startswith('input-') or c == 'records' or re.fullmatch(r'[0-9a-f]{8,}', c) or c.startswith('part-'):
            break
        out.append(c)
    return '/'.join(out)

def walk(o, path, out):
    if isinstance(o, str):
        if HIT(o): out.append((path, o))
    elif isinstance(o, dict):
        for k, v in o.items(): walk(v, path + '.' + str(k), out)
    elif isinstance(o, (list, tuple)):
        for v in o[:50]: walk(v, path + '[]', out)

def files_of(root):
    res = []
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in ('.trash', '__pycache__', '_tmp')]
        for f in fn:
            if f.endswith('.parquet') or f.endswith('.json'):
                res.append(os.path.join(dp, f))
    return res

def main(out):
    result = []
    for pack, root in PACKS.items():
        groups = collections.defaultdict(list)
        for f in files_of(root):
            rel = os.path.relpath(f, root)
            groups[norm(rel)].append(f)
        for pat, fs in sorted(groups.items()):
            fs.sort()
            if pat.endswith('.parquet'):
                rows = 0; sigs = collections.Counter(); bad = 0
                for f in fs:
                    try:
                        pf = pq.ParquetFile(f); rows += pf.metadata.num_rows
                        sigs[tuple(pf.schema_arrow.names)] += 1
                    except Exception: bad += 1
                if not sigs:
                    result.append(dict(pack=pack, pattern=pat, kind='parquet', files=len(fs), rows=0, unreadable=bad)); continue
                names = list(sigs.most_common(1)[0][0])
                idx = sorted(set(int(i * (len(fs) - 1) / max(1, min(8, len(fs)) - 1)) for i in range(min(8, len(fs))))) if len(fs) > 1 else [0]
                hits = collections.defaultdict(list); nsamp = 0; types = {}
                for i in idx:
                    try:
                        pf = pq.ParquetFile(fs[i])
                        types.update({fld.name: str(fld.type) for fld in pf.schema_arrow})
                        cols = [c for c in pf.schema_arrow.names if 'text' not in c.lower() and c not in ('body', 'tokens', 'content', 'doc')]
                        for b in pf.iter_batches(batch_size=4000, columns=cols):
                            d = b.to_pylist(); nsamp += len(d)
                            for r in d:
                                for c, v in r.items():
                                    if v is None: continue
                                    h = []
                                    walk(v, c, h)
                                    for fp, s in h: hits[fp].append(s)
                            break
                    except Exception as e:
                        pass
                    if nsamp >= 20000: break
                cinfo = []
                for fp, vals in hits.items():
                    c = collections.Counter(prefix(v) for v in vals)
                    dv = sorted(set(vals)); random.Random(0).shuffle(dv); dv = dv[:200]
                    def unit(v):
                        v = v.split('/records/')[0]; return v
                    ex = sum(os.path.exists(v) for v in dv if v.startswith('/'))
                    exu = sum(os.path.exists(unit(v)) for v in dv if v.startswith('/'))
                    nabs = sum(v.startswith('/') for v in dv)
                    cinfo.append(dict(field=fp, hits=len(vals), prefixes=c.most_common(5), n_exist_checked=nabs, exist_raw=ex, exist_unit=exu, example=vals[0][:200]))
                keycols = [n for n in names if KEYRE.search(n)]
                result.append(dict(pack=pack, pattern=pat, kind='parquet', files=len(fs), rows=rows, unreadable=bad, schemas=len(sigs),
                                   cols=names, types={k: types.get(k) for k in names[:40]}, keycols=keycols, sampled_rows=nsamp, path_fields=cinfo, example_file=fs[0]))
            else:
                hits = collections.defaultdict(list); seen = 0; n_with = collections.Counter()
                step = max(1, len(fs) // 60)
                for f in fs[::step]:
                    try:
                        if os.path.getsize(f) > 20_000_000: continue
                        o = json.load(open(f)); seen += 1
                        h = []; walk(o, '', h)
                        for fp, s in h:
                            hits[fp].append(s)
                        for fp in set(x[0] for x in h): n_with[fp] += 1
                    except Exception: pass
                cinfo = []
                for fp, vals in hits.items():
                    c = collections.Counter(prefix(v) for v in vals)
                    dv = sorted(set(vals)); random.Random(0).shuffle(dv); dv = dv[:200]
                    ex = sum(os.path.exists(v) for v in dv if v.startswith('/')); nabs = sum(v.startswith('/') for v in dv)
                    exu = sum(os.path.exists(v.split('/records/')[0]) for v in dv if v.startswith('/'))
                    cinfo.append(dict(field=fp, hits=len(vals), files_with=n_with[fp], prefixes=c.most_common(5), n_exist_checked=nabs, exist_raw=ex, exist_unit=exu, example=vals[0][:200]))
                result.append(dict(pack=pack, pattern=pat, kind='json', files=len(fs), files_sampled=seen, path_fields=cinfo, example_file=fs[0]))
        print(pack, len(groups), flush=True)
    json.dump(result, open(out, 'w'), indent=1, default=str)

main(sys.argv[1])
