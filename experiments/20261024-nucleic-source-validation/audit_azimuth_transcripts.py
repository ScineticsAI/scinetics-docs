#!/usr/bin/env python3
"""Check Azimuth transcript edges against original Excel XML and GTF G1 rows."""
import argparse
import collections
import gzip
import hashlib
import json
import pathlib
import re
import xml.etree.ElementTree as ET
import zipfile

from azimuth_ensembl_transcripts import AZ, GTF

NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'


def original_excel_cells(path):
    result = {}
    with zipfile.ZipFile(path) as z:
        if z.testzip():
            raise RuntimeError(f'Excel ZIP CRC failed: {path}')
        shared = []
        if 'xl/sharedStrings.xml' in z.namelist():
            root = ET.fromstring(z.read('xl/sharedStrings.xml'))
            for si in root.findall(f'{NS}si'):
                shared.append(''.join(x.text or '' for x in si.iter(f'{NS}t')))
        for member in z.namelist():
            if not re.fullmatch(r'xl/worksheets/sheet\d+\.xml', member):
                continue
            root = ET.fromstring(z.read(member))
            for row in root.iter(f'{NS}row'):
                idx = int(row.attrib['r'])
                cells = {}
                for cell in row.findall(f'{NS}c'):
                    address = cell.attrib.get('r', '')
                    col = re.match(r'[A-Z]+', address)
                    if not col:
                        continue
                    value = cell.find(f'{NS}v')
                    val = value.text if value is not None else None
                    if cell.attrib.get('t') == 's' and val is not None:
                        val = shared[int(val)]
                    inline = cell.find(f'{NS}is')
                    if inline is not None:
                        val = ''.join(x.text or '' for x in inline.iter(f'{NS}t'))
                    if val is not None:
                        cells[col.group()] = val
                result[(member, idx)] = cells
    return result


def audit_output(path, expected_sha):
    digest = hashlib.sha256()
    rows = []
    with gzip.open(path, 'rb') as stream:
        for line in stream:
            digest.update(line)
            rows.append(json.loads(line))
    return rows, digest.hexdigest() == expected_sha


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    out = pathlib.Path(args.out)
    summary = json.loads((out / 'summary.json').read_text())
    receipt = json.loads((AZ / 'receipt.json').read_text())
    issues = collections.Counter()
    expected_source_rows = {}
    originals = {}
    for filename in ('V1_data.xlsx','V2_data.xlsx'):
        spec = receipt['sources'][filename]
        originals[filename] = original_excel_cells(pathlib.Path(spec['path']))
        with gzip.open(spec['output'], 'rb') as stream:
            for line in stream:
                row = json.loads(line)
                key = (filename, row['sheet_member'], row['row'])
                expected_source_rows[key] = (row, hashlib.sha256(line).hexdigest())
        if len([k for k in expected_source_rows if k[0] == filename]) != spec['counts']['accepted']:
            issues['azimuth_g1_count_mismatch'] += 1
    edges, edge_sha_ok = audit_output(out / 'edges.jsonl.gz', summary['edges_uncompressed_sha256'])
    unresolved, unresolved_sha_ok = audit_output(out / 'unresolved.jsonl.gz', summary['unresolved_uncompressed_sha256'])
    if (out / 'deferred.jsonl.gz').exists():
        deferred, deferred_sha_ok = audit_output(out / 'deferred.jsonl.gz', summary['deferred_uncompressed_sha256'])
    else:
        deferred, deferred_sha_ok = [], True
    if not edge_sha_ok:issues['edge_output_sha_mismatch'] += 1
    if not unresolved_sha_ok:issues['unresolved_output_sha_mismatch'] += 1
    if not deferred_sha_ok:issues['deferred_output_sha_mismatch'] += 1
    if len(edges) != summary['counts']['candidate_edges']:issues['edge_count_mismatch'] += 1
    if len(unresolved) != summary['counts'].get('human_rows_unmatched_current_ensembl',0):issues['unresolved_count_mismatch'] += 1
    if deferred and len(deferred) != summary['counts'].get('mouse_ensmust_deferred',0) + summary['counts'].get('non_transcript_or_header_rows',0):issues['deferred_count_mismatch'] += 1
    selected = {r['azimuth']['source_record_id']: r['azimuth'] for r in edges}
    selected.update({r['source_record_id']: r for r in unresolved})
    if len(selected) != summary['counts'].get('human_rows_matched',0) + summary['counts'].get('human_rows_unmatched_current_ensembl',0):
        issues['selected_human_row_count_mismatch'] += 1
    if 'distinct_guide_30mer_transcript_pairs' in summary['counts']:
        guide_pairs = collections.Counter((r['guide_30mer'],r['stable_transcript_id']) for r in selected.values())
        if len(guide_pairs) != summary['counts']['distinct_guide_30mer_transcript_pairs'] or sum(n > 1 for n in guide_pairs.values()) != summary['counts']['pairs_with_multiple_excel_rows'] or sum(n for n in guide_pairs.values() if n > 1) != summary['counts']['rows_in_repeated_guide_transcript_pairs']:
            issues['guide_pair_accounting_mismatch'] += 1
    target_ids = {e['ensembl']['gtf_source_record_id'] for e in edges}
    gtf_receipt = json.loads((GTF / 'receipt.json').read_text())
    targets = {}
    for part in gtf_receipt['parts']:
        with gzip.open(GTF / part['name'], 'rt') as stream:
            for line in stream:
                row = json.loads(line)
                if row['source_record_id'] in target_ids:
                    targets[row['source_record_id']] = row
    seen_pairs = set()
    for record in edges + unresolved + deferred:
        source = record['azimuth'] if 'azimuth' in record else record
        key = (source['source_file'], source['sheet_member'], source['row'])
        got = expected_source_rows.get(key)
        raw = originals[source['source_file']].get(key[1:])
        if not got or raw is None:
            issues['source_row_missing'] += 1
            continue
        row, row_sha = got
        if row_sha != source['g1_row_sha256']:
            issues['source_g1_row_sha_mismatch'] += 1
        transcript_col = 'E' if source['source_file'].startswith('V1') else 'D'
        label_col = 'B' if source['source_file'].startswith('V1') else 'E'
        guide_col = 'C' if source['source_file'].startswith('V1') else 'B'
        if raw.get(transcript_col,'') != source['transcript_literal'] or raw.get(label_col) != source['target_label'] or raw.get(guide_col) != source['guide_30mer']:
            issues['source_original_xml_field_mismatch'] += 1
        if 'azimuth' not in record:
            continue
        target = record['ensembl']
        g = targets.get(target['gtf_source_record_id'])
        if not g:
            issues['gtf_target_missing'] += 1
            continue
        refs = {x['role']: x['source_id'] for x in g.get('references', [])}
        if refs.get('transcript_id') != source['stable_transcript_id'] or g['raw_record_sha256'] != target['gtf_raw_record_sha256'] or g['chromosome'] != target['chromosome'] or g['start'] != target['start'] or g['end'] != target['end']:
            issues['gtf_target_field_mismatch'] += 1
        pair = (source['source_record_id'], target['gtf_source_record_id'])
        if pair in seen_pairs:
            issues['duplicate_pair'] += 1
        seen_pairs.add(pair)
    report = {'schema': 'azimuth-ensembl-explicit-transcript-independent-audit-v1',
              'state': 'PASS' if not issues else 'FAIL',
              'edges': len(edges), 'unresolved': len(unresolved), 'deferred': len(deferred), 'gtf_targets_found': len(targets),
              'source_g1_rows': len(expected_source_rows), 'issues': dict(issues),
              'boundary': 'All output rows checked against Excel source XML values and GTF G1 transcript IDs/coordinates; target-gene function and training rights remain unvalidated.'}
    (out / 'independent-audit.json').write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + '\n')
    print(json.dumps(report, ensure_ascii=False, sort_keys=True))
    if issues:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
