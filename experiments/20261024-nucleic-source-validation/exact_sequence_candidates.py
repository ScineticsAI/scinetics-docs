#!/usr/bin/env python3
"""Resume-safe exact-sequence candidate bridge: RNAcentral to SILVA/Ensembl.

Equality of source sequence hashes is evidence for a shared sequence string,
never an assertion of organism, locus, transcript, or molecular identity.
"""
import argparse
import collections
import concurrent.futures as cf
import datetime as dt
import gzip
import hashlib
import json
import os
import pathlib
import tempfile

BASE = pathlib.Path('/nas/nas7/AI4AI/experiments/data/20261022_parallel_production/nucleic')
TARGET_RUNS = ('599cc951defbabc8', '21414b5e6a35aa65', '3cc121805c1a58bf', '9b5fd9765e0835c0')
RNA_RUN = '9648aba423ff66ac'
TARGETS = None
RNA_SOURCE_SHA = None


def sha_file(path):
    digest = hashlib.sha256()
    with path.open('rb') as inp:
        for block in iter(lambda: inp.read(4 * 1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def load_targets():
    targets = collections.defaultdict(list)
    counts = collections.Counter()
    for run in TARGET_RUNS:
        directory = BASE / run
        receipt = json.loads((directory / 'receipt.json').read_text())
        parts = receipt['parts']
        for spec in parts:
            with gzip.open(directory / spec['name'], 'rb') as src:
                for line in src:
                    item = json.loads(line)
                    if item.get('kind') != 'nucleic_sequence' or item.get('status') != 'source_parsed' or not item.get('sequence_sha256'):
                        continue
                    targets[item['sequence_sha256']].append((run, item['source_record_id'], item['sequence_length']))
                    counts[run] += 1
    return dict(targets), dict(counts)


def process_part(spec):
    source = BASE / RNA_RUN / spec['name']
    output = pathlib.Path(spec['out'])
    receipt_path = output.with_suffix(output.suffix + '.receipt.json')
    if receipt_path.exists():
        old = json.loads(receipt_path.read_text())
        if old.get('state') == 'COMPLETE' and output.exists() and output.stat().st_size == old['output_bytes'] and sha_file(output) == old['output_sha256'] and old['source_part_sha256'] == spec['sha256']:
            return old
    source_sha = sha_file(source)
    if source_sha != spec['sha256']:
        raise ValueError(f'Input SHA changed: {source}')
    output.parent.mkdir(parents=True, exist_ok=True)
    tmp = output.with_name(output.name + '.partial.' + str(os.getpid()))
    rows = matches = review_rows = 0
    by_target = collections.Counter()
    with gzip.open(source, 'rb') as inp, gzip.open(tmp, 'wb', compresslevel=6) as dest:
        for line in inp:
            item = json.loads(line)
            rows += 1
            if item.get('status') != 'source_parsed':
                review_rows += 1
                continue
            seq = item.get('sequence_sha256')
            if seq not in TARGETS:
                continue
            if item.get('source_snapshot_sha256') != RNA_SOURCE_SHA:
                raise ValueError('RNAcentral source snapshot mismatch')
            for run, target_id, length in TARGETS[seq]:
                if item.get('sequence_length') != length:
                    raise ValueError('SHA-match length mismatch')
                relation = dict(subject_source_record_id=item['source_record_id'],
                                object_source_record_id=target_id,
                                evidence='exact_sequence_sha256', sequence_sha256=seq,
                                subject_source='RNAcentral 27.0 active', target_source_run=run,
                                source_part=spec['name'], source_native_id=item.get('native_id'),
                                identity_status='candidate_only_no_taxon_or_locus_merge')
                dest.write((json.dumps(relation, sort_keys=True) + '\n').encode())
                matches += 1
                by_target[run] += 1
    if rows != spec['rows']:
        tmp.unlink(missing_ok=True)
        raise ValueError(f'G1 row-count changed in {source}: {rows} != {spec["rows"]}')
    os.replace(tmp, output)
    rec = dict(state='COMPLETE', source_part=str(source), source_part_sha256=source_sha,
               source_rows=rows, review_rows_excluded=review_rows,
               candidate_edges=matches, by_target=dict(by_target),
               output=str(output), output_bytes=output.stat().st_size,
               output_sha256=sha_file(output), completed_at=dt.datetime.now(dt.timezone.utc).isoformat())
    tmp_receipt = receipt_path.with_name(receipt_path.name + '.partial')
    tmp_receipt.write_text(json.dumps(rec, indent=2, sort_keys=True) + '\n')
    os.replace(tmp_receipt, receipt_path)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--g1-audit', required=True)
    ap.add_argument('--max-parts', type=int, default=0, help='bounded pilot; 0 means all source parts')
    args = ap.parse_args()
    audit = json.loads(pathlib.Path(args.g1_audit).read_text())
    if audit.get('status') != 'PASS':
        raise ValueError('Independent G1 audit must PASS before relation projection')
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    source_receipt = json.loads((BASE / RNA_RUN / 'receipt.json').read_text())
    audit_by_run = {r['run']: r for r in audit['receipts']}
    for run in (*TARGET_RUNS, RNA_RUN):
        if not audit_by_run.get(run, {}).get('output_accounting_match'):
            raise ValueError(f'G1 audit missing run {run}')
    global TARGETS, RNA_SOURCE_SHA
    TARGETS, counts = load_targets()
    RNA_SOURCE_SHA = source_receipt['expected_source_sha256']
    selected = source_receipt['parts'][:args.max_parts] if args.max_parts else source_receipt['parts']
    specs = [dict(spec, out=str(out / 'parts' / spec['name'])) for spec in selected]
    manifest = dict(input_runs=[*TARGET_RUNS, RNA_RUN],
                    input_receipt_sha256_by_run={run: sha_file(BASE / run / 'receipt.json') for run in (*TARGET_RUNS, RNA_RUN)},
                    code_sha256=sha_file(pathlib.Path(__file__)), target_records_by_run=counts,
                    target_unique_sequence_hashes=len(TARGETS), source_parts=len(specs),
                    source_rows=source_receipt['records'], source_snapshot_sha256=RNA_SOURCE_SHA,
                    g1_audit=str(args.g1_audit), exact_match_only=True)
    (out / 'frozen-manifest.json').write_text(json.dumps(manifest, indent=2, sort_keys=True) + '\n')
    edges = rows = reviews = 0
    by_target = collections.Counter()
    with cf.ProcessPoolExecutor(max_workers=args.workers) as pool:
        for rec in pool.map(process_part, specs, chunksize=1):
            edges += rec['candidate_edges']
            rows += rec['source_rows']
            reviews += rec['review_rows_excluded']
            by_target.update(rec['by_target'])
            progress = dict(state='RUNNING', completed_parts=sum(1 for _ in (out / 'parts').glob('*.receipt.json')),
                            total_parts=len(specs), source_rows_done=rows, candidate_edges=edges,
                            observed_at=dt.datetime.now(dt.timezone.utc).isoformat())
            (out / 'progress.json').write_text(json.dumps(progress, sort_keys=True) + '\n')
    expected_rows = sum(spec['rows'] for spec in selected)
    review_ok = args.max_parts or reviews == source_receipt['needs_review']
    summary = dict(state='COMPLETE' if rows == expected_rows and review_ok else 'FAIL',
                   source_rows=rows, expected_source_rows=expected_rows,
                   parts=len(specs), review_rows_excluded=reviews,
                   expected_review_rows=source_receipt['needs_review'] if not args.max_parts else None,
                   candidate_edges=edges, candidate_edges_by_target=dict(by_target),
                   target_records_by_run=counts, target_unique_sequence_hashes=len(TARGETS),
                   completed_at=dt.datetime.now(dt.timezone.utc).isoformat(),
                   boundary='Sequence string equality only; no organism/locus/transcript identity merge or evidence of biological equivalence.')
    (out / 'summary.json').write_text(json.dumps(summary, indent=2, sort_keys=True) + '\n')
    print(json.dumps(summary, sort_keys=True))
    if summary['state'] != 'COMPLETE':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
