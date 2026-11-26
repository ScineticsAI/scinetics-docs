#!/usr/bin/env python3
"""T9-07 shared library: recipes gene-pack v1 (Ensembl gene entity pack) and rna-pack v1 (RNAcentral / SILVA sequence entity).

Pure functions (no clock, no randomness, no file reads except the licence registry loader).  The renderers take facet dicts
({facet_kind, render_key, facet_idx, payload, state}) exactly like the reference renderer of T9-02, so the builder (bulk side tables) and the
replay (reader.py path) share only the rendering and the truncation rule, not the data readers.

Spec deviations are listed in the ticket: new anchor namespaces `rnacentral`, `silva`; recipe `rna-pack` v1; gene-pack v1 section formats.
"""
import hashlib, json, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SELF_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()

SEED = 20261111
RELEASE, ASSEMBLY = '116', 'GRCh38.p14'
SEQ_MAX = 8000                 # content-store DNA rule: first 8000 bp in gene orientation (also used for the transcript RNA block)
RNA_MAX = 16384                # rna-pack: displayed nucleotides (A-doc chunk length), longer sequences are shown truncated and say so
BUDGET = 24576                 # spec 'Scale control' rule 3 (characters of the non-sequence fragments)
CAPS_GENE = {'annot': 1, 'transcript': 64, 'protein_link': 16, 'go': 64, 'domain': 32, 'candidate': 16, 'tseq': 1, 'gseq': 1}
ORDER_GENE = list(CAPS_GENE)
LINE_KINDS = {'transcript', 'protein_link', 'go', 'domain', 'candidate'}
DNA_B, DNA_E = '<|dna_seq_start|>', '<|dna_seq_end|>'
RNA_B, RNA_E = '<|rna_seq_start|>', '<|rna_seq_end|>'
GO_EXPERIMENTAL = {'EXP', 'IDA', 'IPI', 'IMP', 'IGI', 'IEP', 'HTP', 'HDA', 'HMP', 'HGI', 'HEP'}
NOTABLE_TAGS = ('CCDS', 'Ensembl_canonical', 'MANE_Select')
COMP = str.maketrans('ACGTRYKMBDHVNacgtrykmbdhvn', 'TGCAYRMKVHDBNtgcayrmkvhdbn')


def sha(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()


def split_of(ns, value):
    b = int(sha('item-split|%s:%s' % (ns, value))[:8], 16) % 10000
    return 'test' if b < 50 else ('dev' if b < 100 else 'train')


def ws(s):
    return re.sub(r'\s+', ' ', s or '').strip()


# ----------------------------------------------------------------------------------------------- licence registry
NCSAND = re.compile(r'(?<![A-Za-z])(NC|SA|ND)(?![A-Za-z])|(?i:non-?commercial|share-?alike|no-?deriv)')


def load_registry(path):
    """item-layer licence registry (this ticket's own file). -> {source_id: (license_id, class, strictness)}.
    Policy: recorded terms naming NC / SA / ND load as HOLD (strictness 9); everything registered otherwise is ALLOW; unregistered = HOLD."""
    reg = json.load(open(path))
    out = {}
    for e in reg['entries']:
        terms = e['recorded_terms'] if not e['recorded_terms'].startswith('unknown') else ''
        hold = bool(NCSAND.search(terms))
        out[e['source_id']] = (e['license_id'], 'HOLD' if hold else 'ALLOW', 9 if hold else int(e['strictness']))
    return out


UNREGISTERED = ('UNREGISTERED', 'HOLD', 9)


# ----------------------------------------------------------------------------------------------- sequence helpers
def revcomp(s):
    return s.translate(COMP)[::-1]


def gene_dna_window(start, end, strand):
    """1-based closed window of the first SEQ_MAX bp in gene orientation -> (lo, hi, shown_bp)."""
    span = end - start + 1
    if strand == '-':
        lo = max(start, end - SEQ_MAX + 1)
        return lo, end, end - lo + 1
    hi = min(end, start + SEQ_MAX - 1)
    return start, hi, hi - start + 1


# ----------------------------------------------------------------------------------------------- gene-pack facets
def transcript_line(p):
    bits = [p['tx_id_ver']]
    if p.get('name'):
        bits[0] += ' ' + p['name']
    out = [bits[0], p.get('biotype') or 'unknown biotype']
    if p.get('n_exon'):
        out.append('%d exon%s' % (p['n_exon'], '' if p['n_exon'] == 1 else 's'))
    if p.get('spliced_len'):
        out.append('spliced length %d nt' % p['spliced_len'])
    if p.get('cds_len'):
        out.append('CDS %d nt' % p['cds_len'])
    if p.get('protein'):
        out.append('protein ' + p['protein'])
    if p.get('utr5'):
        out.append("5' UTR %d nt" % p['utr5'])
    if p.get('utr3'):
        out.append("3' UTR %d nt" % p['utr3'])
    if p.get('tags'):
        out.append('tags: ' + ', '.join(p['tags']))
    return '- ' + '; '.join(out)


def fragment(f):
    """text of a facet's row(s); '' for blocks rendered by the template.  Used for the character budget and fragment hashes."""
    p, k = f['payload'], f['facet_kind']
    if k == 'transcript':
        return transcript_line(p)
    if k in ('protein_link', 'candidate'):
        return '- %s (%s; %s): %s' % (p['accession'], p['entry_name'], 'Reviewed' if p['reviewed'] else 'Unreviewed', p['name'])
    if k == 'go':
        return '- %s %s (%s; %s)' % (p['id'], p['term'], p['aspect'], p['code'])
    if k == 'domain':
        return '- %s %s %s' % (p['db'], p['id'], p['name'])
    if k == 'annot':
        return json.dumps(p, sort_keys=True, ensure_ascii=False)
    if k == 'tseq':
        return RNA_B + p['sequence'] + RNA_E
    if k == 'gseq':
        return DNA_B + p['sequence'] + DNA_E
    return ''


def truncate(facets, item_id, seed):
    """Spec rule: cap per kind by (evidence asc, sha256(seed|item|kind|key)), then the character budget over line facets in render order.
    facets: dicts with facet_kind, key, ev, payload.  Returns (kept, total_by_kind, kept_by_kind)."""
    by = {}
    for f in facets:
        by.setdefault(f['facet_kind'], []).append(f)
    out, total, kept, used = [], {}, {}, 0
    for kind in ORDER_GENE:
        cand = by.get(kind, [])
        if not cand:
            continue
        total[kind] = len(cand)
        cand = sorted(cand, key=lambda f: (f['ev'], sha('%s|%s|%s|%s' % (seed, item_id, kind, f['key']))))[:CAPS_GENE[kind]]
        if kind in LINE_KINDS:
            keep = []
            for f in cand:
                n = len(fragment(f)) + 1
                if used + n <= BUDGET:
                    used += n
                    keep.append(f)
        else:
            keep = cand
        kept[kind] = len(keep)
        out += keep
    return out, total, kept


def render_gene_pack_v1(item, facets):
    """item: {} (unused), facets: list of {facet_kind, render_key, facet_idx, payload, state}."""
    rk = {k: i for i, k in enumerate(ORDER_GENE)}
    fs = sorted([f for f in facets if f['state'] == 'rendered'], key=lambda f: (rk[f['facet_kind']], f['render_key'], f['facet_idx']))
    by = {}
    for f in fs:
        by.setdefault(f['facet_kind'], []).append(f)
    a = by['annot'][0]['payload']
    L = ['Ensembl release %s (%s) gene annotation' % (RELEASE, ASSEMBLY)]
    head = 'Gene: %s (%s); biotype: %s; %s; source: %s' % (a['gene_id_ver'], a['symbol'] or 'no symbol', a['biotype'], a['location'], a['source'])
    L.append(head)
    g = by.get('gseq', [None])[0]
    span = 'Gene span: %d bp' % a['span'] if a['span'] else 'Gene span: unknown'
    if g:
        span += '; sequence shown: %d bp' % g['payload']['shown']
        if g['payload']['shown'] < a['span']:
            span += ' (truncated to the first %d bp in gene orientation)' % SEQ_MAX
    elif a.get('no_dna'):
        span += '; genomic sequence not in the primary assembly'
    L.append(span)
    if a.get('description'):
        L.append('Description: ' + a['description'])
    if by.get('transcript'):
        L.append('Transcripts (%d in the gene, %d listed):' % (a['n_tx_total'], len(by['transcript'])))
        L += [fragment(f) for f in by['transcript']]
    if by.get('protein_link'):
        L.append('UniProt entries linked by Ensembl gene ID:')
        L += [fragment(f) for f in by['protein_link']]
    if by.get('go'):
        L.append('Gene Ontology (from the linked UniProt entries):')
        L += [fragment(f) for f in by['go']]
    if by.get('domain'):
        L.append('Domains and families (from the linked UniProt entries):')
        L += [fragment(f) for f in by['domain']]
    if by.get('candidate'):
        L.append('Candidate UniProt cross-references (the entry names more than one gene; database cross-reference, not merged):')
        L += [fragment(f) for f in by['candidate']]
    t = by.get('tseq', [None])[0]
    if t:
        p = t['payload']
        note = '%s%s; %d nt' % (p['tx_id_ver'], ', canonical' if p['canonical'] else '', p['length'])
        if p['shown'] < p['length']:
            note += ', first %d shown' % p['shown']
        L.append('Transcript sequence (%s):' % note)
        L.append(RNA_B + p['sequence'] + RNA_E)
    if g:
        L.append('Genomic sequence (chromosome %s, %d..%d, gene orientation):' % (g['payload']['chrom'], g['payload']['lo'], g['payload']['hi']))
        L.append(DNA_B + g['payload']['sequence'] + DNA_E)
    return '\n'.join(L) + '\n'


# ----------------------------------------------------------------------------------------------- rna-pack
def render_rna_pack_v1(rec):
    """rec: {'ns': 'rnacentral'|'silva', 'accession', 'header_rest', 'length', 'sequence', 'subunit'}; the sequence is shown up to RNA_MAX nt."""
    s = rec['sequence']
    shown = s[:RNA_MAX]
    if rec['ns'] == 'rnacentral':
        L = ['RNA: ' + rec['accession'], 'Source: RNAcentral 27.0 active sequences', 'Description: ' + rec['header_rest']]
    else:
        L = ['rRNA reference sequence: ' + rec['accession'], 'Source: SILVA 138.1 %sRef NR99' % rec['subunit'], 'Taxonomy: ' + rec['header_rest']]
    n = 'Length: %d nt' % rec['length']
    if len(shown) < len(s):
        n += ' (first %d nt shown)' % RNA_MAX
    L.append(n)
    L.append(RNA_B + shown + RNA_E)
    return '\n'.join(L) + '\n'


RNAC_HDR = re.compile(r'^(URS\w+) (.*)$')
