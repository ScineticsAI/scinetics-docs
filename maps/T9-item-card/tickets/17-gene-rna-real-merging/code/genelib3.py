"""T9-17 gene-pack v3: genelib (T9-07, unchanged) plus three facet kinds appended after `candidate` in render order:
protein_link_x (UniProt entries linked by an explicit HGNC / NCBI GeneID cross-reference), rna_link (RNAcentral sequences identical to a transcript of the gene), rfam (Rfam family named by the Ensembl description).
A gene without any of the new facets renders byte-identically to gene-pack v1/v2 (checked by the builder)."""
import hashlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + '/../../07-build-gene-rna-pack/code')
import genelib as GL
SELF_SHA256 = hashlib.sha256(open(__file__, 'rb').read()).hexdigest()
NEW_CAPS = {'protein_link_x': 16, 'rna_link': 16, 'rfam': 4}
ORDER_GENE = ['annot', 'transcript', 'protein_link', 'go', 'domain', 'candidate', 'protein_link_x', 'rna_link', 'rfam', 'tseq', 'gseq']
CAPS_GENE = dict(GL.CAPS_GENE); CAPS_GENE.update(NEW_CAPS)
LINE_KINDS = set(GL.LINE_KINDS) | set(NEW_CAPS)
assert [k for k in ORDER_GENE if k not in NEW_CAPS] == GL.ORDER_GENE


def fragment(f):
    p, k = f['payload'], f['facet_kind']
    if k == 'protein_link_x':
        return '- %s (%s; %s): %s [%s]' % (p['accession'], p['entry_name'], 'Reviewed' if p['reviewed'] else 'Unreviewed', p['name'], p['via'])
    if k == 'rna_link':
        return '- %s (transcript %s%s)' % (p['sid'], p['tx'], '' if p['entry'] == p['sid'] else '; merged into entry ' + p['entry'])
    if k == 'rfam':
        return '- %s %s' % (p['acc'], p['name'])
    return GL.fragment(f)


def truncate(facets, item_id, seed):
    by = {}
    for f in facets: by.setdefault(f['facet_kind'], []).append(f)
    out, total, kept, used = [], {}, {}, 0
    for kind in ORDER_GENE:
        cand = by.get(kind, [])
        if not cand: continue
        total[kind] = len(cand)
        cand = sorted(cand, key=lambda f: (f['ev'], GL.sha('%s|%s|%s|%s' % (seed, item_id, kind, f['key']))))[:CAPS_GENE[kind]]
        if kind in LINE_KINDS:
            keep = []
            for f in cand:
                n = len(fragment(f)) + 1
                if used + n <= GL.BUDGET: used += n; keep.append(f)
        else:
            keep = cand
        kept[kind] = len(keep); out += keep
    return out, total, kept


def render_gene_pack_v3(item, facets):
    """v1 text, with three optional sections inserted after the candidate section (before the sequences)."""
    fs = [f for f in facets if f['state'] == 'rendered']
    base = GL.render_gene_pack_v1(item, [f for f in fs if f['facet_kind'] in GL.CAPS_GENE])
    extra = []
    rk = {k: i for i, k in enumerate(ORDER_GENE)}
    by = {}
    for f in sorted(fs, key=lambda f: (rk[f['facet_kind']], f['render_key'], f['facet_idx'])):
        if f['facet_kind'] in NEW_CAPS: by.setdefault(f['facet_kind'], []).append(f)
    if by.get('protein_link_x'):
        extra.append('UniProt entries linked by an explicit HGNC or NCBI Gene ID cross-reference (same gene identifier in the Ensembl description and the UniProt record):')
        extra += [fragment(f) for f in by['protein_link_x']]
    if by.get('rna_link'):
        extra.append('RNAcentral sequences identical to a transcript of this gene (exact sequence match):')
        extra += [fragment(f) for f in by['rna_link']]
    if by.get('rfam'):
        extra.append('Rfam family named by the Ensembl description of this gene:')
        extra += [fragment(f) for f in by['rfam']]
    if not extra:
        return base
    lines = base.split('\n')
    # insert before the first sequence block header (or at the end when the body has no sequence block)
    pos = len(lines) - 1
    for i, ln in enumerate(lines):
        if ln.startswith('Transcript sequence (') or ln.startswith('Genomic sequence ('):
            pos = i; break
    return '\n'.join(lines[:pos] + extra + lines[pos:])
