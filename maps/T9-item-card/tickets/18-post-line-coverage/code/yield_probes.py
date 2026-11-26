#!/data/chai_env/bin/python
"""T9-18 yield probes for the groups no line has built. Light, single-threaded, read-only (node-3 shell host).
Each probe writes results/probes/<name>.json with n, seconds and the numbers it rests on.
Run: /data/chai_env/bin/python -I yield_probes.py [probe ...]   (no argument = all)
Catalogs: v2 catalog /nas/nas8/users/wzc/datasets/_catalog/l1-20261101/ (inventory basis) and the explicit v3 draft
/nas/nas3/users/wzc/datasets/_catalog-v3-draft/units.parquet (as T9-16). The default catalog is never read.
The pubchemqc dataset is never opened here (credentials record)."""
import pyarrow.parquet as pq, pyarrow.compute as pc, glob, os, sys, json, time, re, collections, ast

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'results', 'probes')
os.makedirs(OUT, exist_ok=True)
V2 = '/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/'
V3 = '/nas/nas3/users/wzc/datasets/_catalog-v3-draft/units.parquet'
STRUCT = '/nas/nas6/users/wzc/datasets/training-items-v1/struct-pack-s20261111/items/B/struct-pack-v1/'


def cat(g, cols=('source_uri', 'output', 'records')):
    return pq.ParquetFile(V2 + g + '.parquet').read(columns=list(cols)).to_pylist()


def spaced(lst, n):
    if len(lst) <= n: return list(lst)
    return [lst[int(i * len(lst) / n)] for i in range(n)]


def rec_files(unit):
    return sorted(glob.glob(unit + '/records/*.parquet'))


def save(name, d, t0, **kw):
    d.update(kw); d['seconds'] = round(time.time() - t0, 2)
    json.dump(d, open(os.path.join(OUT, name + '.json'), 'w'), indent=1, default=str)
    print(name, json.dumps(d, default=str)[:600])


def parse(p):
    if isinstance(p, dict): return p
    try: return ast.literal_eval(p)
    except Exception: return None


# ---------------------------------------------------------------- pdbbind index files
def p_pdbbind():
    t0 = time.time()
    rows = cat('pdbbind', ('source_uri', 'output', 'records', 'dedup_class', 'dedup_canonical_output'))
    idx = [r for r in rows if '/index/' in r['source_uri'] or '/readme/' in r['source_uri']]
    per_file, codes_all, codes_pl = {}, set(), set()
    for r in idx:
        name = r['source_uri'].rsplit('/', 1)[-1]
        out = r['output'] if os.path.exists(r['output']) else r.get('dedup_canonical_output')
        if not out or not os.path.exists(out): per_file[name] = dict(records=r['records'], read=False); continue
        n = data = 0; codes = set(); bytes_ = 0
        for f in rec_files(out):
            tb = pq.read_table(f, columns=['payload', 'raw_record']).to_pylist()
            for x in tb:
                p = parse(x['payload']); n += 1
                if p and p.get('line_kind') == 'data':
                    data += 1; bytes_ += len(p.get('text') or '')
                    sid = p.get('source_record_id')
                    if sid and re.fullmatch(r'[0-9][0-9a-z]{3}', sid): codes.add(sid)
        if name == 'INDEX_general_PL.2020': codes_pl = set(codes)
        per_file[name] = dict(records=r['records'], read=True, rows_read=n, data_lines=data, distinct_pdb_codes=len(codes), text_bytes=bytes_)
        codes_all |= codes
    # struct-pack anchors
    anchors = set()
    for f in sorted(glob.glob(STRUCT + '*.parquet')):
        tb = pq.read_table(f, columns=['anchor_value', 'n_bytes']).to_pylist()
        for x in tb:
            if x['n_bytes']: anchors.add(str(x['anchor_value']).lower())
    sample = sorted(anchors)[:3]
    inter = {c for c in codes_pl if c in anchors}
    d = dict(files=per_file, distinct_pdb_codes_all_index_files=len(codes_all), distinct_codes_INDEX_general_PL=len(codes_pl), struct_pack_entries_with_body=len(anchors),
             struct_pack_anchor_sample=sample, INDEX_general_PL_codes_that_are_struct_pack_entries_with_body=len(inter),
             data_text_bytes_total=sum(v.get('text_bytes', 0) for v in per_file.values() if v.get('read')),
             note='index text is read in full (not a sample); data_lines counts lines of the canonical copy of each index file only')
    save('pdbbind_index', d, t0)


# ---------------------------------------------------------------- pubchem-description-text
def p_desc():
    t0 = time.time()
    rows = cat('pubchem-description-text'); N = sum(r['records'] for r in rows)
    pick = spaced(rows, 4); n = tv = raw = linked = 0; ncid = 0
    desc = collections.Counter(); lens = []
    for r in pick:
        for f in rec_files(r['output']):
            for x in pq.read_table(f, columns=['payload', 'raw_record']).to_pylist():
                p = parse(x['payload']); n += 1
                raw += len(x['raw_record'] or '')
                if not p: continue
                tvs = p.get('text_values') or []
                tv += sum(len(s) for s in tvs if isinstance(s, str))
                desc[p.get('description') or ''] += 1
                lc = p.get('linked_cids') or []
                if lc: linked += 1; ncid += len(lc)
                lens.append(len(p.get('description') or '') + sum(len(s) for s in tvs if isinstance(s, str)))
    top = desc.most_common(1)[0]
    d = dict(group_records=N, units_sampled=len(pick), n=n, mean_raw_bytes=raw / n, mean_text_values_chars=tv / n,
             mean_name_plus_description_plus_text_chars=sum(lens) / n, records_with_linked_cid=linked, mean_cids_per_linked_record=ncid / max(linked, 1),
             distinct_descriptions=len(desc), most_common_description_share=top[1] / n, most_common_description=top[0][:160],
             est_text_bytes_group=(sum(lens) / n) * N, basis='sample of every ~108th unit (4 of %d), n=%d records' % (len(rows), n))
    save('pubchem_description_text', d, t0)


# ---------------------------------------------------------------- Reactome record kinds (BioPAX / graph fragments)
def p_reactome():
    t0 = time.time()
    rows = cat('source-d5915ab673d7'); N = sum(r['records'] for r in rows)
    pick = spaced(rows, 8); kinds = collections.Counter(); bytes_ = collections.Counter(); n = 0; uri = collections.Counter()
    for r in pick:
        uri[r['source_uri'].rsplit('/', 1)[-1]] += 1
        for f in rec_files(r['output'])[:1]:
            pf = pq.ParquetFile(f)
            for i in range(min(pf.num_row_groups, 2)):
                for x in pf.read_row_group(i, columns=['record_kind', 'raw_record', 'payload']).to_pylist():
                    n += 1; kinds[x['record_kind']] += 1; bytes_[x['record_kind']] += len(x['raw_record'] or x['payload'] or '')
    by_uri = collections.Counter(); rec_uri = collections.Counter()
    for r in rows: rec_uri[r['source_uri'].rsplit('/', 1)[-1]] += r['records']
    d = dict(group_records=N, records_by_source_file=dict(rec_uri), units_sampled=len(pick), n=n, kinds=dict(kinds),
             mean_bytes_by_kind={k: bytes_[k] / kinds[k] for k in kinds}, sampled_source_files=dict(uri),
             basis='8 of %d units evenly spaced, first 2 row groups of the first part each, n=%d records' % (len(rows), n))
    save('reactome_kinds', d, t0)


# ---------------------------------------------------------------- vocabulary / definition text (InterPro xml, Pfam, GO owl) sizes
def p_vocab():
    t0 = time.time(); res = {}
    for g, pat in (('source-1b5a15586ce7', 'interpro.xml'), ('source-0975d15c28a0', None), ('source-545bc49813eb', 'go.owl')):
        rows = cat(g)
        sel = [r for r in rows if (pat in r['source_uri'] if pat else not r['source_uri'].endswith('Pfam-A.regions.tsv.gz') and 'regions' not in r['source_uri'])]
        N = sum(r['records'] for r in sel); n = raw = 0; absb = 0
        names = collections.Counter(r['source_uri'].rsplit('/', 1)[-1] for r in sel)
        for r in spaced(sel, 3):
            for f in rec_files(r['output'])[:1]:
                pf = pq.ParquetFile(f)
                for i in range(min(pf.num_row_groups, 3)):
                    for x in pf.read_row_group(i, columns=['raw_record', 'payload']).to_pylist():
                        n += 1; rr = x['raw_record'] or b''
                        raw += len(rr)
                        if pat == 'interpro.xml':
                            absb += len((x['payload'] or {}).get('abstract_text') or '')
        res[g] = dict(selector=pat or 'non-regions files', source_files=dict(names.most_common(8)), records=N, sampled_records=n,
                      mean_raw_bytes=raw / max(n, 1), est_bytes=(raw / max(n, 1)) * N, mean_abstract_text_chars=(absb / max(n, 1)) if pat == 'interpro.xml' else None, est_abstract_chars=(absb / max(n, 1)) * N if pat == 'interpro.xml' else None)
    save('vocab_text', dict(groups=res, basis='first 3 row groups of the first part of 3 evenly spaced units per selection'), t0)


# ---------------------------------------------------------------- relation groups: bytes per row
def p_relation():
    t0 = time.time(); res = {}
    for g in ('jglaser-binding-affinity', 'open-alphaseq'):
        rows = cat(g); N = sum(r['records'] for r in rows); n = 0; tot = 0; noseq = 0; with_seq = 0
        for r in spaced(rows, 2):
            for f in rec_files(r['output'])[:1]:
                pf = pq.ParquetFile(f)
                for x in pf.read_row_group(0, columns=['payload']).to_pylist():
                    p = parse(x['payload']);
                    if not p: continue
                    n += 1
                    # a facet line carries the partner SMILES / description and the measured value, not the long sequence
                    keep = {k: v for k, v in p.items() if k not in ('seq', 'mata_sequence', 'matalpha_sequence')}
                    tot += len(json.dumps(keep, default=str))
                    sq = p.get('seq') or p.get('mata_sequence')
                    if sq: with_seq += 1
        res[g] = dict(records=N, sampled_rows=n, mean_row_bytes_without_sequence=tot / max(n, 1), rows_with_sequence=with_seq,
                      est_bytes_without_sequence=(tot / max(n, 1)) * N / 2,
                      note='divided by 2 because the group holds two identical copies (T9-11: copy B equals copy A in every row)')
    # protein-epistasis: data units only
    rows = cat('protein-epistasis'); N = sum(r['records'] for r in rows)
    big = sorted(rows, key=lambda r: -r['records'])[:40]
    n = tot = 0; kinds = collections.Counter()
    for r in spaced(big, 3):
        for f in rec_files(r['output'])[:1]:
            pf = pq.ParquetFile(f)
            for x in pf.read_row_group(0, columns=['payload', 'record_kind']).to_pylist():
                kinds[x['record_kind']] += 1; p = parse(x['payload'])
                if p: n += 1; tot += len(json.dumps({k: v for k, v in p.items() if not (isinstance(v, str) and len(v) > 150)}, default=str))
    res['protein-epistasis'] = dict(records=N, files=len(rows), largest_unit_records=[r['records'] for r in big[:5]], sampled_rows=n, kinds=dict(kinds),
                                    mean_row_bytes_without_long_strings=tot / max(n, 1))
    save('relation_rows', dict(groups=res, basis='first row group of the first part of 2-3 units per group'), t0)


# ---------------------------------------------------------------- pcqm4mv2 atoms per record (v3 unit, explicit draft catalog)
def p_pcq():
    t0 = time.time()
    t = pq.read_table(V3, columns=['dataset', 'v3_unit', 'records'])
    u = t.filter(pc.equal(t['dataset'], 'pcqm4mv2')).to_pylist()[0]
    fs = rec_files(u['v3_unit']); atoms = []; n = 0
    for f in fs:
        pf = pq.ParquetFile(f)
        for i in range(0, pf.num_row_groups, 4):
            col = pf.read_row_group(i, columns=['n_atoms'])['n_atoms'].to_pylist()
            atoms += [int(a) for a in col if a is not None]
    n = len(atoms); mean = sum(atoms) / n
    d = dict(records=u['records'], parts=len(fs), sampled_records=n, mean_atoms=mean,
             heavy_atom_share_from_T9_16=None, basis='every 4th row group of all %d parts, n=%d records (population %d)' % (len(fs), n, u['records']))
    save('pcqm4mv2_atoms', d, t0)


# ---------------------------------------------------------------- file-name evidence for groups excluded by T9-01/T9-09 reason only
def p_names():
    t0 = time.time(); res = {}
    for g in ('bern2', 'rna-ensembles', 'source-2057c99a8d47', 'source-541cbb704438', 'pubchem-monthly-sdf', 'source-995e05b92c35', 'source-88504af8f2ce'):
        rows = cat(g); c = collections.Counter(); r_ = collections.Counter()
        for r in rows:
            u = r['source_uri']; base = u.rsplit('/', 1)[-1]
            k = re.sub(r'\d+', 'N', base)[:60]
            c[k] += 1; r_[k] += r['records']
        res[g] = dict(catalog_rows=len(rows), records=sum(r['records'] for r in rows), top_file_name_patterns=[(k, c[k], r_[k]) for k, _ in r_.most_common(6)])
    save('file_names', dict(groups=res, basis='all rows of the v2 catalog file of each group (file names only, no content read)'), t0)



# ---------------------------------------------------------------- content samples of groups excluded by reason only (first rows of 2 units each)
def p_content():
    t0 = time.time(); res = {}
    want = {'bern2': ['varNrs_g.db', 'PT_Gene.txt', 'varNrs_Xc.db'], 'rna-ensembles': ['DMSMaPseq_replicate', 'allcorrs'], 'source-2057c99a8d47': ['train-'], 'source-541cbb704438': ['NP_']}
    for g, pats in want.items():
        rows = cat(g); out = []
        for pt in pats:
            sel = [r for r in rows if pt in r['source_uri']]
            if not sel: continue
            r = spaced(sel, 2)[-1]
            fs = rec_files(r['output'])
            if not fs: out.append(dict(pattern=pt, unit_missing=True)); continue
            pf = pq.ParquetFile(fs[0]); tb = pf.read_row_group(0).slice(0, 3).to_pylist()
            out.append(dict(pattern=pt, source_file=r['source_uri'].rsplit('/', 1)[-1], unit_records=r['records'], columns=pf.schema_arrow.names[:12],
                            rows=[{k: str(v)[:260] for k, v in x.items() if k in ('record_kind', 'payload')} for x in tb]))
        res[g] = out
    save('content_samples', dict(groups=res, basis='3 first rows of the first row group of one unit per file pattern (n=3 per pattern, a look not a rate)'), t0)

PROBES = dict(pdbbind=p_pdbbind, desc=p_desc, reactome=p_reactome, vocab=p_vocab, relation=p_relation, pcq=p_pcq, names=p_names, content=p_content)
if __name__ == '__main__':
    sel = sys.argv[1:] or list(PROBES)
    for k in sel: PROBES[k]()
