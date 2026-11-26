"""T9-17 shared constants and helpers (no clock, no randomness)."""
import hashlib, os, re
OUT07 = '/nas/nas6/users/wzc/datasets/training-items-v1/t9-07-gene-rna-20261111'
OUT = '/nas/nas6/users/wzc/datasets/training-items-v1/t9-17-gene-rna-merge-20261112'
BR = os.environ.get('C17_BR', '/nas/nas6/users/wzc/datasets/_l2_bridges/20261112-t917-gene-rna-merge')   # override only for smoke tests
B1 = '/nas/nas3/users/wzc/datasets/nas4-supplemental/l1/20261101/'
RFAM_REG = '/nas/nas6/users/wzc/datasets/nas4-supplemental/l1/20261103-night/input-fde8455eccc2c202d0f4'
RFAM_CM = '/nas/nas6/users/wzc/datasets/nas4-supplemental/l1/20261103-night/input-b518f8aaf042101bb6fa'
UNITS_V3 = '/nas/nas3/users/wzc/datasets/_catalog/l1-v3/units.parquet'
SEED = 20261112
norm = lambda s: re.sub(r'\s+', '', s).upper().replace('U', 'T')
sha256 = lambda b: hashlib.sha256(b).hexdigest()

# explicit identifier patterns in Ensembl fasta descriptions ("... [Source:<db>;Acc:<id>]")
SRC_RE = re.compile(r'\[Source:([^;\]]+);Acc:([^\]]+)\]')


def parse_desc_xref(desc):
    """-> (db_key, accession) or (None, None).  db_key in hgnc | ncbi_gene | rfam | mirbase | other:<name>."""
    m = SRC_RE.search(desc or '')
    if not m:
        return None, None
    s, a = m.group(1).strip(), m.group(2).strip()
    k = {'HGNC Symbol': 'hgnc', 'NCBI gene (formerly Entrezgene)': 'ncbi_gene', 'RFAM': 'rfam', 'miRBase': 'mirbase'}.get(s, 'other:' + s)
    return k, a


def atomic_write(table, path, **kw):
    import pyarrow.parquet as pq
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.tmp.%d' % os.getpid()
    pq.write_table(table, tmp, compression='zstd', **kw)
    os.replace(tmp, path)
