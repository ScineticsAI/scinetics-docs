"""DATA publication hook for approved N-only backup sources."""
import argparse
import fcntl
from fnmatch import fnmatchcase
import hashlib
import json
from pathlib import Path

from backup_queue import ROOT, load, save, validate

BASE = Path('/nas/nas3/users/wzc/datasets')
# Only the versioned portions of the DATA release schema are auto-enrolled.
GROUPS = {'l1_registered_versions': ('L1', 'l1-v3-general'),
          'l2_version_dirs': ('L2', '_l2_proj/prod/proj'),
          'l2_aux_versions': ('L2', '_l2_proj/prod'),
          'l3_published': ('L3', 'training-items-v1')}


def publish(manifest, root=ROOT, base=BASE, dry_run=False):
    data = json.loads(manifest.read_text())
    exclude = [Path(x) for x in data['live_write_exclude'] + data['other_exclude']
               + data['l3_exclude'] + [data['l1_test_exclude'], data['l3_registration_only']]
               + [x['alias'] for x in data['l2_external_targets_hold']]]
    candidates = {}
    for key, (layer, prefix) in GROUPS.items():
        if not isinstance(data[key], list):
            raise ValueError(f'{key} must be a version list')
        for src in data[key]:
            p = Path(src)
            if key == 'l2_aux_versions' and not any(p.parent == base/'_l2_proj/prod'/part
                    for part in ('registry/snapshots','bridges','bridges-zinc')):
                raise ValueError(f'L2 辅助目录不在允许范围: {p}')
            if (not p.is_relative_to(base/prefix) or p == base/prefix or p.resolve(strict=True) != p
                    or not p.is_dir() or any(p == e or e in p.parents or p in e.parents for e in exclude)
                    or any(fnmatchcase(part, pat) for part in p.parts for pat in data['exclude_transient'])):
                raise ValueError(f'目录未通过冻结源边界检查: {p}')
            candidates[str(p)] = layer
    with (root/'publish.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        jobs = load(root/'jobs.json', [])
        existing = {j['source'] for j in jobs}
        added = []
        for src, layer in candidates.items():
            if src in existing:
                continue
            job = dict(id='data-'+hashlib.sha256(src.encode()).hexdigest()[:24],
                       layer=layer, source=src, immutable=True, owner_confirmed=str(manifest),
                       authorized=True, authority='T79 N-only long NAS backup',
                       freeze_exception=True)
            if base == BASE and validate(job, True):
                raise ValueError(f'队列拒绝目录: {src}')
            if any(j['id']==job['id'] or Path(src) in Path(j['source']).parents
                   or Path(j['source']) in Path(src).parents for j in jobs+added):
                raise ValueError(f'任务或目录与队列冲突: {src}')
            added.append(job)
        if added and not dry_run:
            save(root/'jobs.json', jobs+added)
        return dict(confirmed=len(candidates), already_queued=len(candidates)-len(added),
                    new=len(added), dry_run=dry_run)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path, help='DATA 发布时确认的冻结源清单')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    print(json.dumps(publish(args.manifest.resolve(strict=True), dry_run=args.dry_run)))
