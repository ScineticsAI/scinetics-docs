#!/usr/bin/env python3
"""Join EPDnew's explicit Ensembl IDs to Ensembl 116 GTF source features."""
import collections
import datetime as dt
import gzip
import hashlib
import json
import pathlib
import re

EPD = pathlib.Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/nucleic-native-v1/epdnew.jsonl.gz')
EPD_RECEIPT = EPD.with_name('epdnew.receipt.json')
GTF = pathlib.Path('/nas/nas4/xdc/dna&rna_data/xdc-cpt-v1/raw/ensembl-116-human-grch38/gtf/homo_sapiens/Homo_sapiens.GRCh38.116.gtf.gz')
GTF_RECEIPT = pathlib.Path('/nas/nas7/AI4AI/experiments/data/20261022_parallel_production/nucleic/f4301b154031bee9/receipt.json')
OUT = pathlib.Path('/nas/nas1/shared/wzc-nucleic-source-validation-20261024/epd-ensembl-candidate-a1')
RE = re.compile(r'\b(ENSG\d+|ENST\d+)\b')
ATTR = re.compile(r'(gene_id|gene_version|transcript_id|transcript_version) "([^"]+)"')
HG38 = re.compile(r'UCSC; hg38\s+(chr\S+)\s+([+-])\s+(\d+)')


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda: f.read(4 * 1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    epdr = json.loads(EPD_RECEIPT.read_text())
    gtfr = json.loads(GTF_RECEIPT.read_text())
    if sha(EPD) != epdr['output_sha256'] or sha(GTF) != gtfr['expected_source_sha256']:
        raise ValueError('Input SHA mismatch')
    epds = []
    needed = collections.defaultdict(list)
    malformed = 0
    with gzip.open(EPD, 'rt') as f:
        for row, line in enumerate(f):
            item = json.loads(line)
            if not item.get('ok'):
                malformed += 1
                continue
            keys = set()
            hg38 = None
            for field in item.get('fields', []):
                if field.startswith(('Ensembl;', 'EnsemblT;')):
                    keys.update(RE.findall(field))
                match = HG38.search(field)
                if match:
                    hg38 = dict(chromosome=match[1], strand=match[2], tss_1based=int(match[3]))
            epds.append(dict(row=row, id=item['id'], source_offset=item['offset'], source_end_line=item['end_line'],
                             keys=sorted(keys), epd_hg38=hg38))
            for key in keys:
                needed[key].append(len(epds) - 1)
    matches = collections.defaultdict(list)
    gtf_features = 0
    with gzip.open(GTF, 'rt') as f:
        for line_number, line in enumerate(f, 1):
            if line.startswith('#'):
                continue
            cols = line.rstrip('\n').split('\t')
            if len(cols) != 9 or cols[2] not in ('gene', 'transcript'):
                continue
            gtf_features += 1
            attrs = dict(ATTR.findall(cols[8]))
            key = attrs.get('gene_id') if cols[2] == 'gene' else attrs.get('transcript_id')
            if key not in needed:
                continue
            feature = dict(id=key, feature_type=cols[2], chromosome=cols[0], start_1based=int(cols[3]),
                           end_1based=int(cols[4]), strand=cols[6], gene_version=attrs.get('gene_version'),
                           transcript_version=attrs.get('transcript_version'),
                           gtf_line=line_number, raw_line_sha256=hashlib.sha256(line.encode()).hexdigest())
            matches[key].append(feature)
    source_count = len(epds)
    by_kind = collections.Counter()
    outcome = collections.Counter()
    with gzip.open(OUT / 'edges.jsonl.gz', 'wt', compresslevel=6) as edge_out, gzip.open(OUT / 'unmatched.jsonl.gz', 'wt', compresslevel=6) as missing_out:
        for epd in epds:
            if not epd['keys']:
                outcome['without_explicit_ensembl_id'] += 1
                missing_out.write(json.dumps(epd, sort_keys=True) + '\n')
                continue
            hits = 0
            for key in epd['keys']:
                for feature in matches[key]:
                    hits += 1
                    hg38 = epd['epd_hg38']
                    chrom_consistent = None if hg38 is None else hg38['chromosome'].removeprefix('chr') == feature['chromosome'].removeprefix('chr')
                    strand_consistent = None if hg38 is None else hg38['strand'] == feature['strand']
                    edge = dict(relation='epd_explicit_ensembl_accession_candidate', epd_id=epd['id'],
                                epd_source_path=str(epdr['source_path']), epd_source_sha256=epdr['source_sha256'],
                                epd_source_offset=epd['source_offset'], epd_hg38=hg38,
                                ensembl_source_path=str(GTF), ensembl_source_sha256=gtfr['expected_source_sha256'],
                                ensembl_feature=feature, chromosome_consistent=chrom_consistent,
                                strand_consistent=strand_consistent,
                                identity_status='candidate_only')
                    edge_out.write(json.dumps(edge, sort_keys=True) + '\n')
                    by_kind[feature['feature_type']] += 1
                    if chrom_consistent is False:
                        outcome['chromosome_discordant_edges'] += 1
                    if strand_consistent is False:
                        outcome['strand_discordant_edges'] += 1
            if hits == 0:
                outcome['explicit_id_unmatched'] += 1
                missing_out.write(json.dumps(epd, sort_keys=True) + '\n')
            elif hits == 1:
                outcome['one_edge'] += 1
            else:
                outcome['multi_edge'] += 1
    summary = dict(state='COMPLETE', completed_at=dt.datetime.now(dt.timezone.utc).isoformat(),
                   epd_records=source_count, epd_expected_records=epdr['counts']['accepted'],
                   epd_malformed=malformed, gtf_gene_transcript_features=gtf_features,
                   explicit_keys=len(needed), edges=sum(by_kind.values()), edges_by_feature=dict(by_kind),
                   outcomes=dict(outcome), epd_output_sha256=epdr['output_sha256'],
                   gtf_source_sha256=gtfr['expected_source_sha256'],
                   code_sha256=sha(pathlib.Path(__file__)),
                   edge_output_sha256=sha(OUT / 'edges.jsonl.gz'),
                   unmatched_output_sha256=sha(OUT / 'unmatched.jsonl.gz'),
                   boundary='Source-declared accession match only; coordinates reported as diagnostics, no promoter identity or training acceptance.')
    if source_count != epdr['counts']['accepted'] or malformed:
        summary['state'] = 'FAIL'
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2, sort_keys=True) + '\n')
    print(json.dumps(summary, sort_keys=True))
    if summary['state'] != 'COMPLETE':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
