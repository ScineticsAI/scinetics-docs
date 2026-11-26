#!/usr/bin/env python3
"""T9-04: bodies of (a) the renderer file that built the pack (reconstructed: current file minus line 62, sha256 verified = 26c12b7d...),
(b) the current 02-item-spec/render_items.py (sha 4fa24058...), (c) recipe 2 (render_v2.py) must be byte-identical on items with seq.
Also recipe 2 without seq: only the Sequence header + line are missing. usage: recipe_equiv.py OUT_JSON"""
import glob, hashlib, importlib.util, json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pyarrow.parquet as pq
import build_part as bp
import protpack as PP
import render_v2 as R2

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('prev', HERE / 'render_items_prev_26c12b7d.py'); prev = importlib.util.module_from_spec(spec); spec.loader.exec_module(prev)
prev_sha = hashlib.sha256((HERE / 'render_items_prev_26c12b7d.py').read_bytes()).hexdigest()
cur_sha = PP.RECIPE_CODE_SHA256
bp.G['cfg'] = {}
def facets_of(kept):
    return [{'facet_idx': i, 'facet_kind': f['facet_kind'], 'state': 'rendered', 'render_key': f['render_key'], 'payload': f['payload']} for i, f in enumerate(kept)]
rng = random.Random(20261111)
parts = []
for ds, unit, part in bp.list_parts(['uniprot-swiss-prot', 'uniprot-trembl']):
    parts.append((ds, unit, part))
sel = [p for p in parts if p[0] == 'uniprot-swiss-prot'][:3] + rng.sample([p for p in parts if p[0] == 'uniprot-trembl'], 7)
n = same_prev = same_v2 = noseq_ok = noseq_n = 0
for ds, unit, part in sel:
    rec = pq.read_table(unit + '/records/' + part, columns=['record_id', 'ordinal', 'accession', 'entry_name', 'description', 'organism', 'taxid', 'sequence', 'length', 'src_status', 'src_gene_names', 'src_keywords'])
    ids = rec['record_id'].to_pylist(); lo = (0, min(ids)); hi = (0, max(ids))
    feats = bp.group(bp.read_children(unit, 'features', lo, hi, ['record_id', 'key', 'location', 'qualifiers']), ['key', 'location', 'qualifiers'])
    xrefs = bp.group(bp.read_children(unit, 'xrefs', lo, hi, ['record_id', 'database', 'id', 'rest']), ['database', 'id', 'rest'])
    lines = bp.group(bp.read_children(unit, 'lines', lo, hi, ['record_id', 'tag', 'text'], ['CC', 'RN', 'RX', 'RT']), ['tag', 'text'])
    py = rec.to_pydict()
    for i in range(rec.num_rows):
        r = {k: py[k][i] for k in py}
        if not r['sequence']:
            continue
        ln = lines.get(r['record_id'], [])
        F = PP.make_facets(r, feats.get(r['record_id'], []), PP.cc_blocks([t for tag, t in ln if tag == 'CC']),
                           PP.refs_from_lines([(tag, t) for tag, t in ln if tag in ('RN', 'RX', 'RT')]), xrefs.get(r['record_id'], []), ds)
        kept, _, _ = PP.truncate(F, 'B:uniprot:' + r['accession'], 20261111)
        it = {'anchor_value': r['accession']}
        a = PP.RI.render_prot_pack_v1(it, facets_of(kept)); b = prev.render_prot_pack_v1(it, facets_of(kept)); c = R2.render(it, kept)
        n += 1; same_prev += (a == b); same_v2 += (a == c)
        k2 = [f for f in kept if f['facet_kind'] != 'seq']
        d = R2.render(it, k2); noseq_n += 1
        exp = [l for l in a.split('\n') if not (l.startswith('Sequence (') or l.startswith('<|prot_aa_start|>'))]
        noseq_ok += (d.split('\n') == exp)
res = dict(sample_items=n, parts=[p[2] + '@' + p[0] for p in sel], prev_renderer_sha256=prev_sha, current_renderer_sha256=cur_sha,
           identical_prev_vs_current=same_prev, identical_v1_vs_recipe2_with_seq=same_v2, recipe2_without_seq_equals_v1_minus_sequence_lines=noseq_ok, noseq_n=noseq_n)
json.dump(res, open(sys.argv[1], 'w'), indent=1); print(json.dumps(res))
