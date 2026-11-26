"""T9-17 renderers (pure functions): recipe rna-pack v2 (merged RNA entry), recipe rfam-family v1, and the extra sections of gene-pack v3.
Reuses T9-07 genelib constants (RNA_MAX, RNA_B/E).  No clock, no randomness, no file reads."""
import hashlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, HERE + '/../../07-build-gene-rna-pack/code')
import genelib as GL
SELF_SHA256 = hashlib.sha256(open(__file__, 'rb').read()).hexdigest()
MEMBER_LIST_CAP = 64      # members named in the body of a merged entry (the member table holds all)
LINK_CAP = 16             # Ensembl transcripts named in the body
FAM_CAP = 64
SUB_FRAC = 0.01           # near-identical: at most 1% substitutions over the shorter sequence
LEN_FRAC = 0.9            # and the shorter sequence is at least 90% of the representative's length
HEAD_K = 32               # first 32 normalised nt must be identical (so the alignment is ungapped, equal-offset)
REP_CAP = int(os.environ.get('C17_REP_CAP', '2048'))   # runs: tag main = 32, cap256 = 256, cap2048 = 2048 (final)               # a record is compared with at most this many representatives of its (head, type) key


def member_line(m):
    """m: {sid, src_label, length, n_sub, relation, rep_len}"""
    if m['relation'] == 'exact':
        rel = 'identical sequence'
    else:
        rel = '%d substitution%s in %d nt' % (m['n_sub'], '' if m['n_sub'] == 1 else 's', m['length'])
        if m['rep_len'] != m['length']:
            rel += ', %d nt shorter at the 3\' end' % (m['rep_len'] - m['length'])
    line = '- %s (%s; %d nt; %s)' % (m['sid'], m['src_label'], m['length'], rel)
    if m.get('tax'):
        line += ' taxonomy: ' + m['tax']        # SILVA members: the taxonomy string is the record's own content, so it is kept in the entry
    return line


def link_line(l):
    return '- %s, gene %s%s (%s)' % (l['tx'], l['gene'], ' ' + l['symbol'] if l['symbol'] else '', l['gene_biotype'])


def render_rna_merge_v2(rec, members, links, n_links_total, link_status, rfam):
    """rec: representative {ns, accession, header_rest, length, sequence, subunit};
    members: all other members sorted (length desc, src, sid), dicts for member_line plus relation;
    links: Ensembl transcripts with this exact sequence (list, already capped), n_links_total; link_status 'merged' | 'candidate_multi_locus' | None;
    rfam: list of (acc, name) of the Rfam families of the linked Ensembl genes (explicit Ensembl description identifier)."""
    s = rec['sequence']; shown = s[:GL.RNA_MAX]
    if rec['ns'] == 'rnacentral':
        L = ['RNA: ' + rec['accession'], 'Source: RNAcentral 27.0 active sequences', 'Description: ' + rec['header_rest']]
    else:
        L = ['rRNA reference sequence: ' + rec['accession'], 'Source: SILVA 138.1 %sRef NR99' % rec['subunit'], 'Taxonomy: ' + rec['header_rest']]
    n = 'Length: %d nt' % rec['length']
    if len(shown) < len(s):
        n += ' (first %d nt shown)' % GL.RNA_MAX
    L.append(n)
    if members:
        ne = sum(1 for m in members if m['relation'] == 'exact'); nn = len(members) - ne
        L.append('Merged records: %d further sequence record%s in this entry (%d identical to this sequence, %d with at most %d%% substitutions over the shorter sequence; same RNA type)'
                 % (len(members), '' if len(members) == 1 else 's', ne, nn, int(SUB_FRAC * 100)))
        lst = members[:MEMBER_LIST_CAP]
        L.append('Merged records (%d of %d listed):' % (len(lst), len(members)))
        L += [member_line(m) for m in lst]
    if links:
        if link_status == 'merged':
            L.append('Ensembl 116 transcripts with exactly this sequence (%d, %d listed):' % (n_links_total, len(links)))
        else:
            L.append('Ensembl 116 transcripts with exactly this sequence; they belong to more than one gene (candidate cross-references, not merged) (%d, %d listed):' % (n_links_total, len(links)))
        L += [link_line(l) for l in links]
        if rfam:
            L.append('Rfam families named by the Ensembl description of those genes:')
            L += ['- %s %s' % (a, nm) for a, nm in rfam]
    L.append(GL.RNA_B + shown + GL.RNA_E)
    return '\n'.join(L) + '\n'


def render_rfam_family_v1(f, genes, n_genes, rna, n_rna):
    """f: family dict {acc, name, desc, clen, ga, tc, nc, n_regions, n_seqs, bit_min, bit_max, bit_mean, n_truncated};
    genes: [(ensg, symbol, biotype)] capped; rna: [(sid, type, length)] capped."""
    L = ['Rfam family: %s (%s)' % (f['acc'], f['name']), 'Source: Rfam 15.1', 'Description: ' + (f['desc'] or 'none')]
    bits = []
    if f.get('clen'): bits.append('covariance model length %d nt' % f['clen'])
    for k, lab in (('ga', 'gathering'), ('tc', 'trusted'), ('nc', 'noise')):
        if f.get(k): bits.append('%s cutoff %s bits' % (lab, f[k]))
    if bits: L.append('Model: ' + '; '.join(bits))
    L.append('Regions in Rfam.full_region: %d regions on %d sequences; bit score %s to %s (mean %.1f); %d truncated' % (f['n_regions'], f['n_seqs'], f['bit_min'], f['bit_max'], f['bit_mean'], f['n_truncated']))
    if genes:
        L.append('Ensembl 116 genes whose description names this family (%d, %d listed):' % (n_genes, len(genes)))
        L += ['- %s %s (%s)' % (g, s or 'no symbol', b) for g, s, b in genes]
    if rna:
        L.append('RNAcentral sequences identical to a transcript of those genes (%d, %d listed):' % (n_rna, len(rna)))
        L += ['- %s (%s; %d nt)' % (a, t, n) for a, t, n in rna]
    return '\n'.join(L) + '\n'
