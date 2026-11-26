"""T9-23 step 1b: sample id-like string columns (keys, record ids, unit ids, units) of every parquet group -> results/key_samples.parquet.
shortcut: first 4000 rows of up to 6 evenly spaced files per group (<= 24000 rows); distinct values kept.  threads=1."""
import os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pyarrow as pa, pyarrow.parquet as pq
pa.set_cpu_count(1); pa.set_io_thread_count(1)
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'inv_scan.py')).read()
ns = {}
exec(src.split('def main')[0], ns)       # PACKS, norm, files_of, regexes only (no main call)
PACKS, norm, files_of = ns['PACKS'], ns['norm'], ns['files_of']
NAMERE = re.compile(r'(record_id|^l1_key$|^key$|read_key|canonical_key|^rid$|unit_id|^unit$|unit_key|^member$|^dataset$|l1_dataset|src_dataset|^src_record_id$|^uri$|^source_uri$|^output$|^path$|^akey$)')
out = collections.defaultdict(set); meta = {}
for pack, root in PACKS.items():
    groups = collections.defaultdict(list)
    for f in files_of(root):
        if f.endswith('.parquet'): groups[norm(os.path.relpath(f, root))].append(f)
    for pat, fs in groups.items():
        fs.sort()
        try: sch = pq.ParquetFile(fs[0]).schema_arrow
        except Exception: continue
        cols = [fl.name for fl in sch if NAMERE.search(fl.name) and pa.types.is_string(fl.type)]
        if not cols: continue
        idx = sorted(set(int(i * (len(fs) - 1) / max(1, min(6, len(fs)) - 1)) for i in range(min(6, len(fs))))) if len(fs) > 1 else [0]
        for i in idx:
            try:
                pf = pq.ParquetFile(fs[i])
                cc = [c for c in cols if c in pf.schema_arrow.names]
                for b in pf.iter_batches(batch_size=4000, columns=cc):
                    for c in cc:
                        out[(pack, pat, c)].update(v for v in b.column(c).to_pylist() if v is not None)
                    break
            except Exception: pass
    print(pack, flush=True)
rows = [(p, pat, c, v) for (p, pat, c), vs in out.items() for v in vs]
t = pa.table({'pack': [r[0] for r in rows], 'pattern': [r[1] for r in rows], 'col': [r[2] for r in rows], 'val': [r[3] for r in rows]})
pq.write_table(t, sys.argv[1])
print(len(rows), len(out))
