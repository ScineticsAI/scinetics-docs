"""T9-23 pass 1: one manifest-rev.json per revised pack (new file next to the revisions; the old manifest is not touched):
pin = catalog dir + members.parquet sha256 (+ units sha256), candidate2 equality, old catalog fields, revised tables with counts, limits."""
import json, glob, os, hashlib, collections
H = os.path.dirname(os.path.abspath(__file__)); RES = H + '/../results/'
OUT = '/nas/nas6/users/wzc/datasets/training-items-v1/t9-23-repoint-rev1/'
R6 = '/nas/nas6/users/wzc/datasets/training-items-v1/'; R3 = '/nas/nas3/users/wzc/datasets/training-items-v1/'
CAT1 = '/nas/nas3/users/wzc/datasets/_catalog-v3-candidate-20261112'; CAT2 = '/nas/nas3/users/wzc/datasets/_catalog-v3-candidate2-20261112'
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
pin = dict(catalog_dir=CAT1, members_sha256=sha(CAT1 + '/members.parquet'), units_sha256=sha(CAT1 + '/units.parquet'),
           note='candidate-20261112 = target of the live link _catalog/l1-v3 when the revisions were written; candidate2 shows the same mapping (verify_c2.json)',
           candidate2_dir=CAT2, candidate2_members_sha256=sha(CAT2 + '/members.parquet'), candidate2_units_sha256=sha(CAT2 + '/units.parquet'),
           candidate2_manifest_sha256_stated_by_T2=('d9b5638b6d5f46de9756de07622f1cd3889957e537eacb6932cf185c19c44b6c', 'T2 docs-56 message, not re-hashed here'))
c2 = {(r['pack'], r['glob']): r for r in json.load(open(RES + 'verify_c2.json'))}
counts = json.load(open(RES + 'verify_counts.json'))
summ = [s for f in sorted(glob.glob(OUT + '_summary.*.json')) for s in json.load(open(f))]
raw = json.load(open(RES + 'scan_raw.json'))
old_manifests = {'a-20261111-r1': [R6 + 'a-20261111-r1/manifest.json'], 'prot-pack-s20261111': [R3 + 'prot-pack-s20261111/manifest.json'],
                 't9-05-cpd-20261111': [R3 + 't9-05-cpd-20261111/manifest.json'], 'struct-pack-s20261111': [R6 + 'struct-pack-s20261111/manifest.json'],
                 't9-09-pmc-oa-20261111': [R6 + 't9-09-pmc-oa-20261111/manifest.json'], 't9-10-prot-facets-20261111': [R6 + 't9-10-prot-facets-20261111/manifest.json'],
                 't9-14-stitch-facets-20261112': [R6 + 't9-14-stitch-facets-20261112/manifest.json'], 't9-15-cpd-facets-20261112': [R6 + 't9-15-cpd-facets-20261112/manifest.json'],
                 't9-16-facets-20261112': [R6 + 't9-16-facets-20261112/manifest.json'], 't9-22-defn-text-20261112': [R6 + 't9-22-defn-text-20261112/main/manifest.json', R6 + 't9-22-defn-text-20261112/pc/manifest.json']}
LIMITS = {
 'a-20261111-r1': 'coverage-final-r5 only (r2..r4 and SUPERSEDED_* untouched); unit_id is a v2 hash prefix: 7,734 of 9,435 ids map to a live unit, 1,701 do not (unmatched_units.csv, reasons per id); catalog_ordinal_* NULL (ranges are v2 part-relative); the 9,435 stats json are not edited, see stats_l1_output.parquet',
 'prot-pack-s20261111': 'coverage-final/ledger.parquet only; 1 of 12 units (resume unit) has no hash match: 3 rows v2-fallback-only; ordinals NULL',
 't9-05-cpd-20261111': 'coverage-final only; items/facets/patch/side not rewritten (facets l1_record_id for bindingdb is key-only and has no live unit: pass 2)',
 'struct-pack-s20261111': 'coverage-final-r2/ledger.parquet and ledger_rows.parquet; items, facets, patch not rewritten',
 't9-09-pmc-oa-20261111': 'coverage/*.parquet; unit is a v2 hash prefix (21/21 map); ordinals NULL (part-relative rows); items.member column not explained',
 't9-10-prot-facets-20261111': 'parts.parquet and src_units.parquet only; 724 src_units outputs (source-* go/interpro/pfam/...) are v2-fallback-only; the 2.3B-row ledger/state/cand tables are not rewritten (they hold part ids resolved by parts.parquet)',
 't9-14-stitch-facets-20261112': 'hold/held_all_splits and held_outcome/v4 only; held_outcome/legacy and /rebuild, items, facets, ledger (ordinal-only) untouched; facets l1_record_id (v2-only keys) pass 2',
 't9-15-cpd-facets-20261112': 'COMPLETION IS UNIT-LEVEL ONLY: unitmap.lookup.parquet 360 of 360 units (125,234,916 rows of lookup/anchor_all.parquet, NOT rewritten, no row-level revision); not a row-level 100%; ik_cid.parquet has no unit_id; facets/side/cand record ids are v2-only (pass 2)',
 't9-16-facets-20261112': 'ppi_interface copies+records revised (4,763,030 rows, catalog_part/catalog_part_row added); COMPLETION IS UNIT-LEVEL ONLY: unitmap.ledger.parquet 13,252 of 13,252 units over 136 files / 2,209,149,520 old rows (per-unit sidecar, rows NOT rewritten); 24 more ledger files (77,863,909 rows; 160 ledger* files and 2,287,013,429 rows in all) have no unit_id column and are not covered; the record_id columns of ledger/seg/raw are still v2-only (never report row-level 100% for t9-16 except ppi_interface); ledger/seg/raw record ids are v2-only (pass 2)',
 't9-22-defn-text-20261112': 'pc/ledger/pcdesc.parquet only (431 keys, all in one catalog unit cdf7dbf323c5ca72); catalog_ordinal_lo = unit_row_start + (ordinal - ordinal_start) per key from the unit members.parquet (the first version copied the key-local ordinal: wrong, superseded in _superseded/t9-22-ordinal-keylocal-bug-20261112); pc/coverage has no key column (unit_key = dataset name) so it is not repointable; main/ (interpro, pfam, go) record ids are mostly v2-only (pass 2)'}
for pack, mans in old_manifests.items():
    tabs = [c for c in counts if c['pack'] == pack]
    ss = [s for s in summ if s.get('pack') == pack]
    fields = []
    for x in raw:
        if x['kind'] == 'json' and x['pack'].split()[0] in (pack, pack.split('-')[0]) or False: pass
    lic = {}
    for m in mans:
        if os.path.exists(m):
            lu = json.load(open(m)).get('licence_use')
            if lu is not None: lic[os.path.relpath(m, R6 if m.startswith(R6) else R3)] = lu
    extra = {}
    if pack == 'a-20261111-r1':
        import csv, pyarrow.parquet as pq
        reasons = collections.Counter(('v2 catalog names it' if 'v2 catalog names it' in r['reason'] else 'neither catalog' if 'neither' in r['reason'] else 'no live unit in dataset' if 'no unit in the live' in r['reason'] else 'other') for r in csv.DictReader(open(OUT + pack + '/unmatched_units.csv')))
        st = pq.read_table(OUT + pack + '/stats_l1_output.parquet', columns=['l1_output', 'resolved_via', 'v2_path_exists']).to_pylist()
        fb = {r['l1_output'] for r in st if r['resolved_via'] != 'catalog' and r['l1_output']}
        extra = dict(unmatched_ids_total=sum(reasons.values()), unmatched_by_reason=dict(reasons),
                     stats_sidecar_distinct_fallback_paths=len(fb), stats_fallback_paths_dir_exists_but_unregistered=len({r['l1_output'] for r in st if r['resolved_via'] != 'catalog' and r['v2_path_exists']}),
                     stats_fallback_paths_dir_gone=len({r['l1_output'] for r in st if r['resolved_via'] != 'catalog' and r['v2_path_exists'] is False}),
                     id_to_unit_note='7,734 ids map to 7,019 distinct units: several v2 input-<hash> dirs sit in one unit (700 biorxiv-europe-pmc dirs in one unit, 17 pmc-common-pile dirs in one unit); the first quoted 8,434 was an arithmetic slip',
                     open_item='the dirs-gone ids (v2 catalog names them, no v3 unit) and the ids named by neither catalog need an owner before v2 paths are removed')
    d = dict(pack=pack, licence_use=(lic or 'none in the old manifest(s); the old manifest remains authoritative for licence'), a_unmatched=extra, written_by='T9-23 pass 1', catalog_pin=pin, old_manifests=[dict(path=m, sha256=sha(m)) for m in mans if os.path.exists(m)],
             old_manifests_modified=False, revised_tables=tabs, sidecars=[s for s in ss if 'table' in s and 'rows' not in s or s.get('table')], limits=LIMITS[pack],
             columns_added=['catalog_dataset', 'catalog_unit_id', 'catalog_n_units', 'catalog_ordinal_lo', 'catalog_ordinal_hi (half open)', 'resolved_via', 'resolved_reason'])
    os.makedirs(OUT + pack, exist_ok=True)
    json.dump(d, open(OUT + pack + '/manifest-rev.json', 'w'), indent=1, default=str)
    print(pack, len(tabs), len(d['sidecars']))
