#!/usr/bin/env python3
"""N-only immutable backup queue: <=9.5GB tar.zst packs, resumable transfer, atomic publish."""
import argparse
import fcntl
from fnmatch import fnmatchcase
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import time

ROOT = Path('/nas/nas8/users/wzc/docs/scratch/infra/nas-backup-queue-20261121')
TEAM_DEST = '/root/nfsdata/teams/scinetics/backups'
PERSONAL_DEST = '/root/nfsdata/users/wzc/backups'
PACK_ROOT = Path('/tmp/t79-nas-backup-wzc')
MAX_PACK = 9_500_000_000
MAX_FILES = 100_000
SAFE = re.compile(r'^[A-Za-z0-9_.-]+$')
SOURCE = re.compile(r'^/nas/nas[2-8]/users/wzc/(?:[^/]+/)*[^/]+$')


def load(path, default=None):
    return json.loads(path.read_text()) if path.exists() else default


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
    os.replace(temp, path)


def utc():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def ssh(command, timeout=60, check=True):
    return subprocess.run(['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=8', 'h01', command],
                          capture_output=True, text=True, timeout=timeout, check=check)


def destination(job):
    source = job['source']
    if (not SOURCE.fullmatch(source) or any(part in ('.','..') for part in Path(source).parts) or
            '/.partial' in source or '/tmp/' in source):
        raise ValueError('source must be a concrete N /users/wzc directory')
    volume = source.split('/')[2]
    if not os.path.realpath(source).startswith(f'/nas/{volume}/users/wzc/'):
        raise ValueError('source resolves outside its approved N volume')
    if job.get('scope') not in ('team', 'personal'):
        raise ValueError('team or personal destination scope required')
    base = TEAM_DEST if job['scope'] == 'team' else PERSONAL_DEST
    return base + '/' + source.removeprefix('/nas/')


def validate(job, frozen):
    if not SAFE.fullmatch(job.get('id', '')) or job.get('authorized') is not True or not job.get('authority'):
        return 'WAITING_AUTHORIZED_SOURCE'
    if job.get('immutable') is not True or not job.get('owner_confirmed'):
        return 'WAITING_IMMUTABLE_OWNER_CONFIRMATION'
    if frozen and job.get('freeze_exception') is not True:
        return 'WAITING_FREEZE_EXCEPTION'
    try:
        destination(job)
    except (KeyError, ValueError):
        return 'INVALID_N_SOURCE'
    return None


def plan(source, folder):
    """Persist a frozen relative-file list; large single files use rsync directly."""
    file = folder/'plan.json'
    if file.exists():
        return load(file)
    if not source.is_dir():
        raise FileNotFoundError(source)
    folder.mkdir(parents=True, exist_ok=True)
    chunks, current, current_bytes, count, total = [], [], 0, 0, 0

    def flush():
        nonlocal current, current_bytes
        if current:
            index = len(chunks)
            listing = folder/f'chunk-{index:04d}.list'
            listing.write_bytes(b''.join(os.fsencode(path)+b'\0' for path in current))
            chunks.append(dict(kind='pack', index=index, listing=str(listing),
                               files=len(current), bytes=current_bytes))
            current, current_bytes = [], 0

    for base, dirs, files in os.walk(source, followlinks=False):
        def published(name):
            return not any(fnmatchcase(name, pattern) for pattern in
                           ('*.partial*', '*.building', '*.tmp', '.incoming-*'))
        dirs[:] = sorted(name for name in dirs if published(name))
        files = sorted(name for name in files if published(name))
        symlinks = [name for name in dirs if (Path(base)/name).is_symlink()]
        dirs[:] = [name for name in dirs if name not in symlinks]
        for name in files + symlinks:
            path = Path(base)/name
            relative = str(path.relative_to(source))
            size = path.lstat().st_size
            count += 1
            total += size
            if size > MAX_PACK:
                flush()
                chunks.append(dict(kind='large', index=len(chunks), relative=relative, files=1, bytes=size))
            else:
                if current and (current_bytes+size > MAX_PACK or len(current) >= MAX_FILES):
                    flush()
                current.append(relative)
                current_bytes += size
    flush()
    result = dict(source=str(source), chunks=chunks, files=count, logical_bytes=total,
                  max_pack_bytes=MAX_PACK, created_at=utc())
    save(file, result)
    return result


def rsync(source, target):
    return subprocess.run(['rsync', '-a', '--partial', '--append-verify', '-e',
                           'ssh -o BatchMode=yes -o ConnectTimeout=8', '--rsync-path=sudo -n rsync',
                           str(source), f'h01:{target}'], capture_output=True, text=True,
                          timeout=7200, check=True)


def pack(source, chunk, local):
    if local.exists():
        return
    temp = local.with_suffix(local.suffix+'.tmp')
    temp.unlink(missing_ok=True)
    command = ('tar -C ' + shlex.quote(str(source)) + ' --null -T ' + shlex.quote(chunk['listing']) +
               ' -cf - | zstd -1 -c > ' + shlex.quote(str(temp)))
    subprocess.run(['bash', '-o', 'pipefail', '-c', command], timeout=7200, check=True)
    os.replace(temp, local)


def remote_stats(stage):
    code = '''import json,os,sys
root=sys.argv[1]; n=0; size=0
for base,dirs,files in os.walk(root,followlinks=False):
 syms=[x for x in dirs if os.path.islink(os.path.join(base,x))]
 dirs[:]=[x for x in dirs if x not in syms and x not in ('.packs','.backup-state')]
 for name in files+syms:
  if name=='.backup-owner.json': continue
  p=os.path.join(base,name); n+=1; size+=os.lstat(p).st_size
print(json.dumps({'files':n,'logical_bytes':size}))'''
    result = ssh('sudo -n python3 -c ' + shlex.quote(code) + ' ' + shlex.quote(stage), timeout=3600)
    return json.loads(result.stdout)


def transfer(job, root=ROOT):
    source = Path(job['source'])
    final = destination(job)
    stage = final.rsplit('/',1)[0]+'/.incoming-'+final.rsplit('/',1)[1]+'-'+job['id']
    folder = root/'jobs'/job['id']
    folder.mkdir(parents=True, exist_ok=True)
    state_path = folder/'status.json'
    state = load(state_path, dict(status='PLANNING', id=job['id'], source=str(source), target=final,
                                  stage=stage, started_at=utc()))
    if state.get('source') != str(source) or state.get('target') != final:
        raise RuntimeError('job ID already bound to another source or destination')
    if state['status'] == 'COMPLETE':
        ssh(f'sudo -n test -d {shlex.quote(final)}')
        return state
    packdir = PACK_ROOT/job['id']
    packdir.mkdir(parents=True, exist_ok=True)
    packdir.chmod(0o700)
    plan_data = plan(source, folder)
    if state.get('plan_files') not in (None, plan_data['files']) or state.get('plan_bytes') not in (None, plan_data['logical_bytes']):
        raise RuntimeError('saved plan identity mismatch')
    state.update(status='TRANSFERRING', plan_files=plan_data['files'], plan_bytes=plan_data['logical_bytes'],
                 total_chunks=len(plan_data['chunks']), updated_at=utc())
    save(state_path, state)
    q = shlex.quote
    identity = dict(id=job['id'], source=str(source), files=plan_data['files'],
                    logical_bytes=plan_data['logical_bytes'])
    if ssh(f'sudo -n test -d {q(final)}', check=False).returncode == 0:
        found = json.loads(ssh(f'sudo -n cat {q(final+"/.backup-owner.json")}').stdout)
        if found != identity:
            raise RuntimeError('published destination belongs to a different source or job')
        state.update(status='COMPLETE', published_at='recovered_after_restart', updated_at=utc())
        save(state_path, state)
        return state
    ssh(f'sudo -n mkdir -p {q(final.rsplit("/",1)[0])} && sudo -n test ! -e {q(final)} && '
        f'sudo -n mkdir -p {q(stage+"/.packs")} {q(stage+"/.backup-state")}')
    for chunk in plan_data['chunks']:
        number = chunk['index']
        chunk_marker = f'{stage}/.backup-state/{number:04d}.done'
        if ssh(f'sudo -n test -f {q(chunk_marker)}', timeout=30, check=False).returncode == 0:
            continue
        free = int(ssh('sudo -n df -B1 --output=avail /root/nfsdata | tail -1').stdout.strip())
        if free - chunk['bytes'] < 10 * 1024**4:
            raise RuntimeError('new NAS free-space floor 10TiB would be crossed')
        if chunk['kind'] == 'pack':
            local = packdir/f'{number:04d}.tar.zst'
            pack(source, chunk, local)
            remote_pack = f'{stage}/.packs/{number:04d}.tar.zst'
            rsync(local, remote_pack)
            ssh(f'sudo -n tar -I zstd -C {q(stage)} -xf {q(remote_pack)}', timeout=7200)
            ssh(f'sudo -n touch {q(chunk_marker)} && sudo -n rm -f {q(remote_pack)}')
            local.unlink()
        else:
            relative = chunk['relative']
            target = stage+'/'+relative
            ssh(f'sudo -n mkdir -p {q(target.rsplit("/",1)[0])}')
            rsync(source/relative, target)
            ssh(f'sudo -n touch {q(chunk_marker)}')
        state.update(completed_chunks=number+1, updated_at=utc())
        save(state_path, state)
    observed = remote_stats(stage)
    if observed != {'files':plan_data['files'],'logical_bytes':plan_data['logical_bytes']}:
        raise RuntimeError(f'target count/size differs: {observed}')
    code = 'from pathlib import Path; Path(' + repr(stage+'/.backup-owner.json') + ').write_text(' + repr(json.dumps(identity,sort_keys=True)) + ')'
    ssh('sudo -n python3 -c ' + q(code))
    ssh(f'sudo -n rm -rf {q(stage+"/.packs")} {q(stage+"/.backup-state")} && '
        f'sudo -n test ! -e {q(final)} && sudo -n mv -T {q(stage)} {q(final)}', timeout=120)
    state.update(status='COMPLETE', published_at=utc(), target_files=observed['files'],
                 target_logical_bytes=observed['logical_bytes'], updated_at=utc())
    save(state_path, state)
    return state


def once(root=ROOT):
    root.mkdir(parents=True, exist_ok=True)
    with (root/'queue.lock').open('a+') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if root == ROOT and subprocess.run(['systemctl','--user','is-active','--quiet',
                                            't79-r5-shards02-26-stream-r1.service']).returncode == 0:
            status = {'upstream':'WAITING_EXISTING_T79_QUEUE'}
            save(root/'queue-status.json', dict(pid=os.getpid(), checked_at=utc(), jobs=status))
            return status
        jobs = load(root/'jobs.json', [])
        frozen = load(Path('/nas/nas8/users/wzc/docs/scratch/infra/resource-intake-20261121/freeze.json'), {}).get('status','').startswith('FROZEN')
        statuses = {}
        for job in jobs:
            reason = validate(job, frozen)
            if reason:
                statuses[job.get('id','invalid')] = reason
                continue
            try:
                statuses[job['id']] = transfer(job, root)['status']
            except (FileNotFoundError, ValueError) as exc:
                statuses[job['id']] = 'WAITING_SOURCE:' + str(exc)[:180]
                continue
            except (OSError, RuntimeError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
                statuses[job['id']] = 'WAITING_ERROR:' + str(exc)[:180]
                save(root/'queue-status.json', dict(pid=os.getpid(), checked_at=utc(), jobs=statuses))
                return statuses
        save(root/'queue-status.json', dict(pid=os.getpid(), checked_at=utc(), jobs=statuses))
        return statuses


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=('once','serve'))
    parser.add_argument('--root', type=Path, default=ROOT)
    args = parser.parse_args()
    if args.mode == 'once':
        print(json.dumps(once(args.root), ensure_ascii=False))
    else:
        while True:
            try:
                once(args.root)
            except BlockingIOError:
                pass
            time.sleep(60)


if __name__ == '__main__':
    main()
