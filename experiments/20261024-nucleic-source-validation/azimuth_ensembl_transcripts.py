#!/usr/bin/env python3
"""Join explicitly declared Azimuth Excel transcript IDs to Ensembl 116 GTF."""
import argparse
import collections
import gzip
import hashlib
import json
import pathlib
import re
import time

AZ = pathlib.Path('/nas/nas7/AI4AI/experiments/data/20261023_all_source_g0_g1/azimuth-native-v2')
GTF = pathlib.Path('/nas/nas7/AI4AI/experiments/data/20261022_parallel_production/nucleic/f4301b154031bee9')
HUMAN = re.compile(r'ENST[0-9]+(?:\.[0-9]+)?\Z')
MOUSE = re.compile(r'ENSMUST[0-9]+(?:\.[0-9]+)?\Z')
GENE_NAME = re.compile(r'(?:^|;\s*)gene_name "([^"]+)"')


def sha_file(path):
    digest = hashlib.sha256()
    with path.open('rb') as handle:
        for chunk in iter(lambda: handle.read(4 * 1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def dump_line(sink, digest, item):
    line = json.dumps(item, ensure_ascii=False, sort_keys=True, separators=(',', ':')) + '\n'
    sink.write(line)
    digest.update(line.encode())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', required=True)
    parser.add_argument('--v2-human-limit', type=int, default=0)
    args = parser.parse_args()
    started = time.time()
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    receipt = json.loads((AZ / 'receipt.json').read_text())
    gtf_receipt = json.loads((GTF / 'receipt.json').read_text())
    sources = ['V1_data.xlsx', 'V2_data.xlsx']
    counts = collections.Counter()
    rows = []
    deferred_rows = []
    identities = set()
    for filename in sources:
        spec = receipt['sources'][filename]
        source_path = pathlib.Path(spec['path'])
        if sha_file(source_path) != spec['source_sha256']:
            raise RuntimeError(f'Azimuth original SHA changed: {filename}')
        g1_path = pathlib.Path(spec['output'])
        if sha_file(g1_path) != spec['output_sha256']:
            raise RuntimeError(f'Azimuth G1 SHA changed: {filename}')
        with gzip.open(g1_path, 'rt') as handle:
            for line in handle:
                row = json.loads(line)
                counts[f'{filename}_g1_rows'] += 1
                cols = {re.match(r'[A-Z]+', address).group(): value for address, value in row['cells']}
                column = 'E' if filename.startswith('V1') else 'D'
                transcript = cols.get(column, '')
                source_key = f'{spec["source_sha256"]}:{row["sheet_member"]}:{row["row"]}'
                if source_key in identities:
                    raise RuntimeError('Duplicate Excel source locator')
                identities.add(source_key)
                item = {'source_file': filename, 'source_sha256': spec['source_sha256'],
                        'sheet_member': row['sheet_member'], 'row': row['row'],
                        'source_record_id': 'source-record:' + source_key,
                        'g1_row_sha256': hashlib.sha256(line.encode()).hexdigest(),
                        'transcript_literal': transcript, 'guide_30mer': cols.get('C' if filename.startswith('V1') else 'B'),
                        'target_label': cols.get('B' if filename.startswith('V1') else 'E')}
                if HUMAN.fullmatch(transcript):
                    counts['human_enst_rows_all'] += 1
                    if filename.startswith('V2') and args.v2_human_limit and counts['v2_human_rows_selected'] >= args.v2_human_limit:
                        counts['v2_human_rows_skipped_by_pilot_limit'] += 1
                    else:
                        if filename.startswith('V2'):
                            counts['v2_human_rows_selected'] += 1
                        item['stable_transcript_id'] = transcript.split('.')[0]
                        rows.append(item)
                elif MOUSE.fullmatch(transcript):
                    counts['mouse_ensmust_deferred'] += 1
                    deferred_rows.append({**item, 'reason': 'mouse_transcript_not_in_human_ensembl_source'})
                else:
                    counts['non_transcript_or_header_rows'] += 1
                    deferred_rows.append({**item, 'reason': 'no_human_or_mouse_transcript_id_in_declared_column'})
        if counts[f'{filename}_g1_rows'] != spec['counts']['accepted']:
            raise RuntimeError(f'Azimuth G1 denominator mismatch: {filename}')
    wanted = {r['stable_transcript_id'] for r in rows}
    guide_keys = collections.Counter((r['guide_30mer'], r['stable_transcript_id']) for r in rows)
    counts['distinct_guide_30mer_transcript_pairs'] = len(guide_keys)
    counts['pairs_with_multiple_excel_rows'] = sum(n > 1 for n in guide_keys.values())
    counts['rows_in_repeated_guide_transcript_pairs'] = sum(n for n in guide_keys.values() if n > 1)
    index = collections.defaultdict(list)
    gene_rows = 0
    for part in gtf_receipt['parts']:
        with gzip.open(GTF / part['name'], 'rt') as handle:
            for line in handle:
                g = json.loads(line)
                gene_rows += 1
                if g.get('status') != 'source_parsed' or g.get('feature_type') != 'transcript':
                    continue
                refs = {x['role']: x['source_id'] for x in g.get('references', [])}
                transcript_id = refs.get('transcript_id')
                if transcript_id not in wanted:
                    continue
                gene_name = GENE_NAME.search(g['raw_attributes'])
                index[transcript_id].append({'gtf_source_record_id': g['source_record_id'],
                                             'gtf_raw_record_sha256': g['raw_record_sha256'],
                                             'gtf_source_snapshot_sha256': g['source_snapshot_sha256'],
                                             'gene_id': refs.get('gene_id'),
                                             'gene_name': gene_name.group(1) if gene_name else None,
                                             'chromosome': g['chromosome'], 'start': g['start'], 'end': g['end'],
                                             'strand': g['strand']})
    if gene_rows != gtf_receipt['records']:
        raise RuntimeError('Ensembl G1 denominator mismatch')
    edge_sha = hashlib.sha256()
    unresolved_sha = hashlib.sha256()
    deferred_sha = hashlib.sha256()
    with gzip.open(out / 'deferred.jsonl.gz', 'wt', compresslevel=3) as deferred:
        for item in deferred_rows:
            dump_line(deferred, deferred_sha, item)
    with gzip.open(out / 'edges.jsonl.gz', 'wt', compresslevel=3) as edges, gzip.open(out / 'unresolved.jsonl.gz', 'wt', compresslevel=3) as unresolved:
        for row in rows:
            targets = index.get(row['stable_transcript_id'], [])
            if not targets:
                counts['human_rows_unmatched_current_ensembl'] += 1
                dump_line(unresolved, unresolved_sha, {**row, 'reason': 'transcript_id_absent_from_ensembl_116_gtf'})
                continue
            counts['human_rows_matched'] += 1
            if len(targets) > 1:
                counts['human_rows_multi_gtf_target'] += 1
            for target in targets:
                relation = {'relation': 'declared_transcript_reference_candidate',
                            'azimuth': row, 'ensembl': target,
                            'ensembl_release': 116, 'species': 'Homo sapiens', 'assembly': 'GRCh38'}
                if row['target_label'] and target['gene_name']:
                    relation['target_label_exact_gene_name'] = row['target_label'] == target['gene_name']
                    if not relation['target_label_exact_gene_name']:
                        counts['candidate_edges_label_difference'] += 1
                else:
                    relation['target_label_exact_gene_name'] = None
                dump_line(edges, edge_sha, relation)
                counts['candidate_edges'] += 1
    summary = {'schema': 'azimuth-ensembl-explicit-transcript-v1',
               'v2_human_limit': args.v2_human_limit, 'azimuth_receipt_sha256': sha_file(AZ / 'receipt.json'),
               'gtf_receipt_sha256': sha_file(GTF / 'receipt.json'),
               'gtf_g1_rows': gene_rows, 'gtf_expected_rows': gtf_receipt['records'],
               'unique_selected_transcript_ids': len(wanted), 'counts': dict(counts),
               'edges_uncompressed_sha256': edge_sha.hexdigest(),
               'unresolved_uncompressed_sha256': unresolved_sha.hexdigest(),
               'deferred_uncompressed_sha256': deferred_sha.hexdigest(),
               'elapsed_seconds': round(time.time()-started, 2),
               'boundary': 'Explicit Azimuth ENST literal to same stable Ensembl GTF transcript_id only. Mouse ENSMUST deferred; labels are not fallback keys or target-gene truth.'}
    (out / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True) + '\n')
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
