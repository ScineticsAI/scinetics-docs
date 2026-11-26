#!/usr/bin/env python3
"""T9-04 bridge reinforcement, stage 2: per-UniProt-accession merge counts from the released bridge files.
Only rows whose bridge tier is UNIQUE_REFERENCE_CANDIDATE with exactly one anchor are counted as mergeable ('明确标识符匹配');
every other row (ambiguous / multi-anchor / unmatched) is counted per source and kept as a candidate, not merged.
Reads the 20261108-expansion bridge read-only; writes a new additive directory:
  <out>/anchor-merge-counts/<source_rule>.parquet : anchor_accession, n_rows, n_distinct_source_entity
  <out>/anchor-merge-counts.summary.json
usage: bridge_counts.py OUT_DIR THREADS MEM_GB
"""
import json, os, sys, time
import duckdb

B = '/nas/nas6/users/wzc/datasets/_l2_bridges/20261108-expansion'
# (source_rule, file glob, facet kind, anchor regex source column)
SRC = [
    ('ixn_intact', B + '/protein/full-v1/ixn_intact__uniprot.parquet', 'interaction', 'anchor_ids'),
    ('ixn_biogrid', B + '/protein/full-v1/ixn_biogrid__uniprot.parquet', 'interaction', 'anchor_ids'),
    ('ixn_reactome_biopax', B + '/protein/full-v1/ixn_reactome_biopax__uniprot.parquet', 'reaction', 'anchor_ids'),
    ('ixn_reactome_graph', B + '/protein/full-v1/ixn_reactome_graph__uniprot.parquet', 'reaction', 'anchor_ids'),
    ('ixn_reactome_sbml', B + '/protein/full-v1/ixn_reactome_sbml__uniprot.parquet', 'reaction', 'anchor_ids'),
    ('chem_plinder', B + '/protein/full-v1/chem_plinder__uniprot.parquet', 'ligand', 'anchor_ids'),
    ('prot_biolip3', B + '/protein/full-v1/prot_biolip3__uniprot.parquet', 'ligand', 'anchor_ids'),
    ('prot_go', B + '/protein/family-full-v1/prot_go__uniprot_reference.parquet', 'go', 'anchor_candidates'),
    ('prot_interpro', B + '/protein/family-full-v1/prot_interpro__uniprot_reference.parquet', 'domain', 'anchor_candidates'),
    ('prot_pfam', B + '/protein/family-full-v1/prot_pfam__uniprot_reference.parquet', 'domain', 'anchor_candidates'),
    ('prot_uniref50', B + '/protein/uniref-full-v1/prot_uniref50__uniprot_reference.parquet', 'cluster_member', 'anchor_candidates'),
]


def main(out, threads, mem):
    os.makedirs(out + '/anchor-merge-counts', exist_ok=True)
    con = duckdb.connect()
    con.execute("PRAGMA threads=%d; PRAGMA memory_limit='%dGB'; PRAGMA temp_directory='%s/.duck-tmp'" % (threads, mem, out))
    summ = {}
    t00 = time.time()
    for rule, f, kind, col in SRC:
        t0 = time.time()
        fin = '%s/anchor-merge-counts/%s.parquet' % (out, rule)
        con.execute("CREATE OR REPLACE VIEW src AS SELECT * FROM read_parquet('%s')" % f)
        tot, uniq, amb = con.execute("""SELECT count(*), count(*) FILTER (WHERE tier='UNIQUE_REFERENCE_CANDIDATE' AND n_anchor=1),
              count(*) FILTER (WHERE n_anchor>1) FROM src""").fetchone()
        tiers = con.execute("SELECT tier, status, count(*) FROM src GROUP BY 1,2 ORDER BY 3 DESC").fetchall()
        if not os.path.exists(fin):
            cols_ = [r[0] for r in con.execute("DESCRIBE src").fetchall()]
            occ = "sum(source_occurrences)" if 'source_occurrences' in cols_ else "NULL::BIGINT"
            expr = "anchor_ids[1]" if col == 'anchor_ids' else "anchor_candidates[1].anchor_id"
            con.execute("""COPY (SELECT replace(%s, 'uniprot:', '') AS anchor_accession, count(*) AS n_rows,
                 count(DISTINCT source_entity) AS n_distinct_source_entity, %s AS sum_source_occurrences
                 FROM src WHERE tier='UNIQUE_REFERENCE_CANDIDATE' AND n_anchor=1 GROUP BY 1 ORDER BY 1)
                 TO '%s.tmp' (FORMAT parquet, COMPRESSION zstd)""" % (expr, occ, fin))
            os.replace(fin + '.tmp', fin)
        na = con.execute("SELECT count(*), sum(n_rows) FROM read_parquet('%s')" % fin).fetchone()
        summ[rule] = dict(kind=kind, rows=tot, unique_single_anchor_rows=uniq, multi_anchor_rows=amb,
                          tiers=[list(map(str, x)) for x in tiers], anchors=na[0], anchor_rows=int(na[1] or 0),
                          seconds=round(time.time() - t0, 1), file=f)
        print(rule, json.dumps({k: v for k, v in summ[rule].items() if k not in ('tiers', 'file')}), flush=True)
    json.dump(summ, open(out + '/anchor-merge-counts.summary.json', 'w'), indent=1)
    print('total seconds', round(time.time() - t00, 1))


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
