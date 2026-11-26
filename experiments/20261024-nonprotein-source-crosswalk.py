#!/usr/bin/env python3
"""Reconcile the source queue with existing absolute-path ledgers.

This is a metadata join. It does not claim source content or entity validation.
"""

import csv
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

HERE = Path('/nas/nas8/users/wzc/docs')
OUT = Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/source-crosswalk-v1')
LEDGERS = {
    'text': Path('/nas/nas1/shared/wzc-text-identifier-bridge-20261024/path-audit-v3/absolute-source-paths.jsonl'),
    'nucleic': Path('/nas/nas1/shared/wzc-nucleic-source-validation-20261024/attempt01/paths.jsonl'),
    'chem': Path('/nas/nas1/shared/wzc-chem-bridge-20261024/legacy-chemical-15-absolute-paths.jsonl'),
    'w1': Path('/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/absolute-source-paths.jsonl'),
    'biorxiv_partial': Path('/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/biorxiv-abstracts/absolute-source-paths.jsonl'),
    'pmc_oa_partial': Path('/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/pmc-oa/absolute-source-paths.jsonl'),
    'europepmc_probe': Path('/nas/nas1/shared/wzc-text-identifier-bridge-20261024/adjacent-views-v1/europepmc-biorxiv-benchmark-probe/absolute-source-paths.jsonl'),
}
ALIASES = {
    'PMC / Common Pile': ('text', ['PMC Common Pile']),
    'peS2o v3': ('text', ['peS2o S2AG + S2ORC']),
    'bioRxiv / Europe PMC': ('text', ['bioRxiv Europe PMC']),
    'PubChem 描述文本': ('text', ['PubChem Compound Record Description annotations']),
    'USPTO RXN Interleaved': ('text', ['USPTO RXN']),
    'PubChem 全量 2D SDF': ('chem', ['PubChem 2D']),
    'PubChem 3D 单构象': ('chem', ['PubChem 3D', 'PubChem 3D recovered tail']),
    'PubChem 月度 SDF': ('chem', ['PubChem monthly']),
    'PubChem CID 辅助表': ('chem', ['PubChem CID auxiliary', 'PubChem CID-PMID']),
    'PubChemQC JCIM2017 B3LYP': ('chem', ['PubChemQC PG extracted view', 'PubChemQC received archive']),
    'STITCH': ('chem', ['STITCH v5.0']),
    'jglaser/binding_affinity': ('chem', ['jglaser binding_affinity']),
    'CrossDocked2020 v1.3': ('chem', ['CrossDocked types']),
    'caiqingran lig_labels project predictions': ('chem', ['caiqingran lig_labels']),
    'caiqingran complex project structures': ('chem', ['caiqingran complex']),
    'ChEBI 2026-10': ('w1', ['S12_chebi']),
    'COCONUT 2026-10': ('w1', ['S14_coconut']),
    'SPICE 2.0.1': ('w1', ['S20_spice']),
    'MassBank 2026.03': ('w1', ['S22_massbank']),
    'GNPS libraries': ('w1', ['S24_gnps']),
    'AqSolDB official': ('w1', ['S25_aqsoldb']),
    'MoleculeNet DeepChem': ('w1', ['S27_moleculenet']),
    'ChEMBL 37': ('w1', ['S28_chembl']),
    'PubChem BioAssay CSV': ('w1', ['S29_pubchem_bioassay']),
    'ORD': ('w1', ['S30_ord']),
    'Rhea 142': ('w1', ['S37_rhea']),
    'GO ontology': ('w1', ['S07_go']),
    'Reactome pathways': ('w1', ['S36_reactome']),
    'BioGRID MITAB': ('w1', ['S34_biogrid']),
    'IntAct MITAB': ('w1', ['S35_intact']),
    'bioRxiv official API abstracts partial': ('biorxiv_partial', ['*']),
    'PMC OA XML TXT partial': ('pmc_oa_partial', ['*']),
    'bioRxiv Europe PMC benchmark API probe partial': ('europepmc_probe', ['*']),
}
PROTEIN_DEFERRED = {
    'UniRef50', 'UniProt Swiss-Prot', 'UniProt TrEMBL', 'wwPDB mmCIF',
    'AlphaFold Swiss-Prot CIF v4', 'AlphaFold 47 蛋白组',
    'Proteina 官方训练索引', 'AlphaFold 原始归档分片',
    'AlphaFold 恢复原包', 'FoldComp AFDB-v4 D21M',
    'AFDB50 作者 v3 聚类映射', 'BioLiP3', 'PPIRef',
}
PARTIAL_SCOPE = {
    'BindingDB': 'Molecule/source paths only; protein target identity deferred.',
    'Open-AlphaSeq': 'Raw snapshot path only; protein relation deferred.',
    'CrossDocked2020 v1.3': '42 .types source paths only; protein coordinate relation deferred.',
    'caiqingran complex project structures': 'Project-derived complex view; protein side deferred.',
    'SPICE 2.0.1': 'Expected original target absent until verified full recovery.',
    'Expression Atlas human': 'Four H5AD inputs are truncated; paths are present, clean parse fails.',
    'PubChemQC JCIM2017 B3LYP': 'PG extracted view and original tar.xz member identity independently audited; PostgreSQL table records pending.',
    'GO ontology': 'Three ontology files usable independently; three GOA files belong to protein annotation scope.',
    'Reactome pathways': 'Mixed participant types; protein identity and biological relation semantics deferred.',
    'BioGRID MITAB': 'Raw interaction records can be parsed; protein identity deferred.',
    'IntAct MITAB': 'Raw interaction records can be parsed; protein identity deferred.',
    'bioRxiv official API abstracts partial': '307 verified pages plus one unverified/duplicate page; old capture paused.',
    'PMC OA XML TXT partial': 'Only 51,156 done versions; old capture has pending objects.',
    'bioRxiv Europe PMC benchmark API probe partial': 'Bounded diagnostic probe, not a complete literature source.',
}


def count_ledger(kind, path):
    key = 'dataset' if kind == 'nucleic' else 'version_group' if kind == 'w1' else 'source'
    counts = Counter()
    bad = 0
    with path.open() as handle:
        for line in handle:
            item = json.loads(line)
            counts[str(item.get(key, ''))] += 1
            absolute = item.get('absolute_path') or item.get('path')
            if not isinstance(absolute, str) or not absolute.startswith('/'):
                bad += 1
    if bad:
        raise RuntimeError(f'{path}: {bad} nonabsolute/missing paths')
    return key, counts


def main():
    scanned = {name: count_ledger(name, path) for name, path in LEDGERS.items()}
    with (HERE / 'data/v1/g0-g1-source-queue.csv').open() as handle:
        queue = list(csv.DictReader(handle))
    if len(queue) < 67:
        raise RuntimeError(f'source queue unexpectedly shrank: {len(queue)}')
    rows = []
    for source in queue:
        name = source['source']
        if name in PROTEIN_DEFERRED:
            rows.append({'source': name, 'scope': 'protein_deferred', 'path_count': None,
                         'g1_state': source['g1_state']})
            continue
        if name in ALIASES:
            kind, keys = ALIASES[name]
        elif name in scanned['text'][1]:
            kind, keys = 'text', [name]
        elif name in scanned['nucleic'][1]:
            kind, keys = 'nucleic', [name]
        elif name in scanned['chem'][1]:
            kind, keys = 'chem', [name]
        else:
            raise RuntimeError(f'nonprotein queue source has no path ledger: {name}')
        field, counts = scanned[kind]
        if keys == ['*']:
            keys = list(counts)
        unknown = [key for key in keys if key not in counts]
        if unknown:
            raise RuntimeError(f'{name}: missing ledger selectors {unknown}')
        rows.append({'source': name, 'scope': 'partial' if name in PARTIAL_SCOPE else 'registered',
                     'ledger_path': str(LEDGERS[kind]), 'filter_field': field,
                     'filter_values': keys, 'path_count': sum(counts[key] for key in keys),
                     'boundary': PARTIAL_SCOPE.get(name, ''), 'g1_state': source['g1_state']})
        if name == 'PubChemQC JCIM2017 B3LYP':
            receipt = Path('/nas/nas1/shared/wzc-pubchemqc-archive-audit-20261024/member-full-a2/summary.json')
            audit = Path('/nas/nas1/shared/wzc-pubchemqc-archive-audit-20261024/member-full-a2/independent-finalizer.json')
            source_receipt = json.loads(receipt.read_text())
            independent = json.loads(audit.read_text())
            if source_receipt['status'] != 'PASS' or independent['status'] != 'PASS':
                raise RuntimeError('PubChemQC original archive member audit is not PASS')
            rows[-1]['additional_original_paths'] = [source_receipt['archive_path']]
            rows[-1]['original_archive_member_audit'] = str(audit)
    mapped = [r for r in rows if r['scope'] != 'protein_deferred']
    if len(mapped) != len(rows) - 13:
        raise RuntimeError(f'protein/nonprotein coverage changed: {len(mapped)}/{len(rows)}')
    OUT.mkdir(parents=True, exist_ok=True)
    report = {'generated_at': datetime.now(timezone.utc).isoformat(),
              'queue_path': str(HERE / 'data/v1/g0-g1-source-queue.csv'),
              'queue_rows': len(rows), 'protein_deferred_rows': len(rows) - len(mapped),
              'nonprotein_mapped_rows': len(mapped),
              'boundary': 'Metadata path crosswalk only; partial scopes and scientific G1/G2 are not closed by this join.',
              'rows': rows}
    (OUT / 'crosswalk.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'result': 'PASS_PATH_CROSSWALK', 'rows': len(rows),
                      'nonprotein_mapped_rows': len(mapped),
                      'partial_scope_rows': sum(r['scope'] == 'partial' for r in mapped)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
