#!/usr/bin/env python3
"""T9-04: write manifest.json (last) and checks.json into the build dir. usage: manifest.py BUILD RESULTS PROCS"""
import glob, hashlib, json, multiprocessing as mp, os, sys, time
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
build, res, procs = sys.argv[1], sys.argv[2], int(sys.argv[3])

def one(f):
    h = hashlib.sha256()
    with open(f, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 24), b''):
            h.update(b)
    return os.path.relpath(f, build), os.path.getsize(f), pq.ParquetFile(f).metadata.num_rows, h.hexdigest()

fs = sorted(glob.glob(build + '/items/**/*.parquet', recursive=True) + glob.glob(build + '/facets/**/*.parquet', recursive=True) + glob.glob(build + '/coverage/*.parquet') + glob.glob(build + '/coverage-patch/*.parquet') + glob.glob(build + '/coverage-final/*.parquet'))
t0 = time.time()
with mp.get_context('fork').Pool(procs) as p:
    rows = p.map(one, fs, chunksize=8)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import protpack as PP
man = dict(build_id='prot-pack-s20261111', seed=20261111, recipes=[dict(id='prot-pack', version=2, segment='items/B/prot-pack-v2-nosec', render_code='code/render_v2.py', render_code_sha256=hashlib.sha256(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'render_v2.py'), 'rb').read()).hexdigest(), note='recipe 1 with the seq facet optional; 43,536 items whose sequence is in the protected registry; seq_withheld=true'),
           dict(note='recipe_code_sha256 26c12b7d... recorded in recipe-1 items is the hash of 02-item-spec/render_items.py as it was at build time (reconstructed = current file minus line 62, sha256 verified); the file was edited later (assert len(sequence)==length added) and now hashes 4fa24058...; bodies identical on 215,040 items, see results/recipe_equivalence.json', prev_sha256='26c12b7d780074dde169d4d50402edfd24f35ba07ac9f9cb0e767a8db574b1c4', current_sha256='4fa240582ebe511b0349cd1303f6bbb02b1ee78361f94d3a89d975fb9556edd7')],
           recipe=dict(id='prot-pack', version=1, render_code=str(PP.REF), render_code_sha256=PP.RECIPE_CODE_SHA256,
           facet_code='code/protpack.py', facet_code_sha256=hashlib.sha256(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'protpack.py'), 'rb').read()).hexdigest(),
           builder='code/build_part.py (the line-check/prot_hit logging added after the main build is additive and off by default)'),
           inputs=dict(l1_catalog='/nas/nas3/users/wzc/datasets/_catalog/l1-v3/units.parquet', l1_units='uniprot-swiss-prot (1 unit), uniprot-trembl (11 units)',
                       protected_registry=build + '/protected', tokenizer='/nas/nas8/users/wzc/models/Qwen3.5-27B-h100-replica-20261023/tokenizer.json',
                       tokenizer_sha256='5f9e4d4901a92b997e463c1f46055088b6cca5ca61a6522d1b9f64c4bb81cb42'),
           files=[dict(path=a, bytes=b, rows=c, sha256=d) for a, b, c, d in rows], seconds=round(time.time() - t0, 1),
           note='coverage-final/ledger.parquet is the complete ledger (supersedes coverage/ for the 43,536 core_withheld ranges); items are per-part sorted by item_id, not globally sorted; facets: Swiss-Prot all + hash 1/200 of TrEMBL; checks in results/checks.json')
json.dump(man, open(build + '/manifest.json.tmp', 'w'), indent=1)
chk = {'checks_round1': json.load(open(res + '/checks.json')), 'checks_round2': json.load(open(res + '/checks2.json')), 'checks_round3': json.load(open(res + '/checks3.json')), 'recipe_equivalence': json.load(open(res + '/recipe_equivalence.json'))}
json.dump(chk, open(build + '/checks.json', 'w'), indent=1)
os.replace(build + '/manifest.json.tmp', build + '/manifest.json')
print(len(rows), 'files', round(time.time() - t0, 1), 's')
