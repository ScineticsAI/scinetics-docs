import bz2, hashlib, json, os, re, tarfile, time
from pathlib import Path

ROOT = Path('/nas/nas5/yjx/scinetics-unified-tokenizer/data/biolip3/raw-20261021/files')
OUT = Path(os.environ['RESOURCE_RUN_DIR']) / 'biolip3-structure-pilot.json'
N_PER_CLASS = 64
SEED = '20261023-biolip3-pilot-v1'


def chosen(rows, cls):
    return sorted(rows, key=lambda p: hashlib.sha256((SEED + '\0' + p.name).encode()).hexdigest())[:N_PER_CLASS]


def parse_pdb(data):
    result = {'atom': 0, 'hetatm': 0, 'bad_xyz': 0, 'chains': set(), 'residues': set(), 'models': 0, 'first_coordinate_seen': False}
    for raw in data.splitlines():
        line = raw.decode('ascii', 'replace') if isinstance(raw, bytes) else raw
        rec = line[:6].strip()
        if rec == 'MODEL':
            result['models'] += 1
        if rec not in ('ATOM', 'HETATM'):
            continue
        if len(line) < 54:
            result['bad_xyz'] += 1
            continue
        result[rec.lower()] += 1
        result['chains'].add(line[21:22].strip() or '_')
        result['residues'].add((line[21:22], line[22:27], line[17:20]))
        try:
            float(line[30:38]); float(line[38:46]); float(line[46:54])
            result['first_coordinate_seen'] = True
        except ValueError:
            result['bad_xyz'] += 1
    result['chains'] = sorted(result['chains'])
    result['residues'] = len(result['residues'])
    return result


def main():
    started = time.time()
    files = [p for p in ROOT.iterdir() if p.is_file() and p.name.endswith('.tar.bz2')]
    classes = {'receptor': chosen([p for p in files if p.name.startswith('receptor_')], 'receptor'),
               'ligand': chosen([p for p in files if p.name.startswith('ligand_')], 'ligand')}
    report = {'schema': 'biolip3-structure-pilot-v1', 'seed': SEED, 'sample_per_archive_class': N_PER_CLASS,
              'archive_class_denominator': {k: sum(p.name.startswith(k + '_') for p in files) for k in classes},
              'sample_count': sum(map(len, classes.values())), 'root': str(ROOT), 'sampled_archives': [],
              'errors': [], 'started_unix': started}
    for cls, paths in classes.items():
        for p in paths:
            st = p.stat()
            row = {'class': cls, 'name': p.name, 'size_bytes': st.st_size, 'mtime_ns': st.st_mtime_ns,
                   'member_count': 0, 'regular_member_count': 0, 'pdb_candidate_count': 0, 'parsed_pdb_count': 0,
                   'coordinate_atoms': 0, 'coordinate_hetatm': 0, 'bad_xyz': 0, 'sampled_members': []}
            try:
                with tarfile.open(p, mode='r:bz2') as tar:
                    for member in tar:
                        row['member_count'] += 1
                        if not member.isfile():
                            continue
                        row['regular_member_count'] += 1
                        if not re.search(r'\.(pdb|ent)(\.gz)?$', member.name, re.I):
                            continue
                        row['pdb_candidate_count'] += 1
                        if row['parsed_pdb_count'] >= 8:
                            continue
                        f = tar.extractfile(member)
                        if f is None:
                            continue
                        content = f.read()
                        if member.name.lower().endswith('.gz'):
                            content = bz2.decompress(content) if content[:3] == b'BZh' else __import__('gzip').decompress(content)
                        parsed = parse_pdb(content)
                        row['parsed_pdb_count'] += 1
                        row['coordinate_atoms'] += parsed['atom']
                        row['coordinate_hetatm'] += parsed['hetatm']
                        row['bad_xyz'] += parsed['bad_xyz']
                        row['sampled_members'].append({'name': member.name, **parsed})
            except Exception as exc:
                row['error'] = type(exc).__name__ + ': ' + str(exc)[:300]
                report['errors'].append({'archive': p.name, 'error': row['error']})
            report['sampled_archives'].append(row)
    report['elapsed_seconds'] = round(time.time() - started, 3)
    report['archive_files_read'] = len(report['sampled_archives'])
    report['archive_bytes_read_upper_bound'] = sum(x['size_bytes'] for x in report['sampled_archives'])
    report['archive_errors'] = len(report['errors'])
    report['pdb_files_parsed'] = sum(x['parsed_pdb_count'] for x in report['sampled_archives'])
    report['pdb_candidates_in_sample'] = sum(x['pdb_candidate_count'] for x in report['sampled_archives'])
    report['coordinate_atoms_in_sample'] = sum(x['coordinate_atoms'] for x in report['sampled_archives'])
    report['bad_xyz_in_sample'] = sum(x['bad_xyz'] for x in report['sampled_archives'])
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ('sample_count', 'archive_files_read', 'archive_bytes_read_upper_bound', 'archive_errors', 'pdb_candidates_in_sample', 'pdb_files_parsed', 'coordinate_atoms_in_sample', 'bad_xyz_in_sample', 'elapsed_seconds', 'errors')}, ensure_ascii=False))

if __name__ == '__main__':
    main()
