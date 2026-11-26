#!/usr/bin/env python3
"""One immutable queue, one SSH worker, resumable per-tree atomic publication.

Run on n01: python3 migrate.py queue.json
Queue keys: host, source_root, target_root, source_mount, target_mount, items.
Mount objects: {target, source, fstype}; items: {id, relative_path, kind: directory|file}.
Trees must be owner-frozen. Source deletion is intentionally not implemented.
"""
import base64
import ctypes
import datetime
import errno
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile

STATUS = Path('/nas/nas8/users/wzc/docs/scratch/infra/nas500-migrate/status.json')
SOURCE = '/mnt/h100t-30t/users/wzc'
TARGET = '/mnt/nfsdata/users/wzc/h-pool-archive'
EXPORT = '10.212.106.5:/share/2026-11-23-500T'


def atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix='.' + path.name, dir=path.parent)
    try:
        with os.fdopen(fd, 'w') as out:
            json.dump(value, out, ensure_ascii=False)
            out.write('\n')
            out.flush()
            os.fsync(out.fileno())
        os.replace(tmp, path)
        sync_dir(path.parent)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def sync_dir(path):
    fd = os.open(path, os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def lock(path):
    fd = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BaseException:
        os.close(fd)
        raise RuntimeError('another migration holds lock: ' + str(path))
    return fd


def validate(config):
    if config['host'] != 'h01' or config['source_root'] != SOURCE or config['target_root'] != TARGET:
        raise ValueError('only the authorized H source and private NAS500 destination are allowed')
    mount = config['target_mount']
    if mount['target'] != '/mnt/nfsdata' or mount['source'] != EXPORT or mount['fstype'] not in ('nfs', 'nfs4'):
        raise ValueError('incorrect NAS500 mount identity')
    source_mount = config['source_mount']
    if source_mount['fstype'] not in ('nfs', 'nfs4') or not SOURCE.startswith(source_mount['target'].rstrip('/') + '/'):
        raise ValueError('source must have an explicit enclosing NFS mount identity')
    seen, paths = set(), []
    for item in config['items']:
        key, relative = item['id'], item['relative_path']
        if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_.-]*', key) or key in seen:
            raise ValueError('invalid or duplicate item id')
        parts = relative.split('/')
        if parts[0] == '.incoming' or any(p in ('', '.', '..') for p in parts):
            raise ValueError('source must be a nonempty relative tree path')
        if any(relative == p or relative.startswith(p + '/') or p.startswith(relative + '/') for p in paths):
            raise ValueError('queue source trees must not overlap')
        if item.get('kind', 'directory') not in ('directory', 'file'):
            raise ValueError('kind must be directory or file')
        seen.add(key)
        paths.append(relative)


def check_mount(path, expected):
    existing = Path(path)
    while not existing.exists() and existing != existing.parent:
        existing = existing.parent
    result = subprocess.run(['findmnt', '-J', '-T', str(existing), '-o', 'TARGET,SOURCE,FSTYPE'],
                            check=True, capture_output=True, text=True)
    mounts = json.loads(result.stdout)['filesystems']
    if len(mounts) != 1 or any(mounts[0].get(k) != expected[k] for k in ('target', 'source', 'fstype')):
        raise RuntimeError('mount identity mismatch for ' + str(path))


def guard(config, source=None, target=None):
    for path, mount in ((source or config['source_root'], config['source_mount']),
                        (target or config['target_mount']['target'], config['target_mount'])):
        check_mount(path, mount)
        if os.path.realpath(path) != str(path):
            raise RuntimeError('symlink in migration path: ' + str(path))


def publish(source, target):
    # Linux renameat2 refuses an existing destination, including empty directories.
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.renameat2(-100, os.fsencode(source), -100, os.fsencode(target), 1) != 0:
        error = ctypes.get_errno()
        if error not in (errno.EINVAL, errno.ENOSYS, errno.EOPNOTSUPP):
            raise OSError(error, os.strerror(error), str(target))
        # NFSv3 may reject RENAME_NOREPLACE. The destination is private and
        # this worker holds its single-writer lock, so use plain rename there.
        if Path(target).exists() or Path(target).is_symlink():
            raise FileExistsError(target)
        os.rename(source, target)
    sync_dir(Path(source).parent)
    sync_dir(Path(target).parent)


PROGRESS = re.compile(r'^\s*([\d,]+)\s+(\d+)%\s+([\d.]+)([kMGT]?)B/s\s+(\d+):(\d+):(\d+)')


def parse_progress(line):
    match = PROGRESS.match(line)
    if not match:
        return None
    done, percent, rate, unit, hours, minutes, seconds = match.groups()
    done, percent = int(done.replace(',', '')), int(percent)
    return dict(bytes_done=done, percent=percent,
                total_bytes=round(done * 100 / percent) if percent else None,
                rate_bps=float(rate) * 1024 ** (' kMGT'.index(unit) if unit else 0),
                eta_seconds=int(hours) * 3600 + int(minutes) * 60 + int(seconds))


def transfer(source, destination, emit, lock_fd):
    cmd = ['rsync', '-aH', '--sparse', '--no-inc-recursive', '--partial',
           '--partial-dir=.rsync-partial', '--info=progress2',
           '--outbuf=L', '--', str(source) + ('/' if source.is_dir() else ''),
           str(destination) + ('/' if source.is_dir() else '')]
    env = dict(os.environ, LC_ALL='C')
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=None, env=env,
                               pass_fds=(lock_fd,), text=True)
    try:
        # Text universal-newline mode also splits rsync's carriage-return updates.
        for line in process.stdout:
            progress = parse_progress(line)
            if progress:
                emit(**progress)
        if process.wait():
            raise RuntimeError('rsync transfer failed')
    finally:
        if process.poll() is None:
            process.terminate()
            process.wait()
        process.stdout.close()


def verify(source, destination, lock_fd):
    result = subprocess.run(['rsync', '-aHnO', '--delete', '--itemize-changes',
                             '--out-format=%i %n%L', '--', str(source) + ('/' if source.is_dir() else ''),
           str(destination) + ('/' if source.is_dir() else '')],
                            capture_output=True, text=True, pass_fds=(lock_fd,),
                            env=dict(os.environ, LC_ALL='C'))
    if result.returncode or result.stdout.strip():
        raise RuntimeError('size/mtime verification failed: ' + (result.stdout + result.stderr)[-2000:])


def worker(config, send):
    state = dict(current_item=None, phase='preflight', percent=0, bytes_done=0,
                 total_bytes=None, rate_bps=0, eta_seconds=None, completed_items=0,
                 total_items=len(config['items']), source=config['source_root'], target=config['target_root'])

    def emit(**changes):
        state.update(changes)
        state['updated_at'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        send(dict(state))

    fd = None
    try:
        emit()
        guard(config)
        root = Path(config['target_root'])
        # One lock per destination across all queues and SSH reconnects.
        fd = lock('/tmp/nas500-migrate-' + digest(str(root))[:20] + '.lock')
        guard(config, target=root)
        root.mkdir(parents=True, exist_ok=True, mode=0o700)
        if root.stat().st_mode & 0o077:
            raise RuntimeError('archive root must be private (chmod 700)')
        incoming = root / '.incoming'
        incoming.mkdir(exist_ok=True, mode=0o700)
        guard(config, target=incoming)
        manifest = incoming / 'queue.json'
        if manifest.exists():
            previous_queue = json.loads(manifest.read_text())
            old_items = previous_queue.pop('items')
            base = {k: v for k, v in config.items() if k != 'items'}
            if previous_queue != base or config['items'][:len(old_items)] != old_items:
                raise RuntimeError('queue entries are immutable; only append is permitted')
            atomic_json(manifest, config)
        else:
            atomic_json(manifest, config)
        for item in config['items']:
            source = Path(config['source_root']) / item['relative_path']
            final = root / item['relative_path']
            stage = incoming / item['id']
            payload = stage / 'data'
            receipt = stage / 'receipt.json'
            emit(current_item=item['id'], phase='preflight', percent=0, bytes_done=0,
                 total_bytes=None, rate_bps=0, eta_seconds=None, source=str(source), target=str(final))
            guard(config, source, root)
            is_directory = item.get('kind', 'directory') == 'directory'
            if not (source.is_dir() if is_directory else source.is_file()):
                raise RuntimeError('source kind mismatch: ' + str(source))
            guard(config, source, final.parent)
            final.parent.mkdir(parents=True, exist_ok=True)
            guard(config, source, final.parent)
            stage.mkdir(exist_ok=True, mode=0o700)
            guard(config, source, stage)
            identity = dict(configuration_sha256=digest({k: v for k, v in config.items() if k != 'items'}), item=item)
            previous = json.loads(receipt.read_text()) if receipt.exists() else None
            if previous and previous['identity'] != identity:
                raise RuntimeError('receipt identity conflict')
            if final.exists() or final.is_symlink():
                if not previous or previous['phase'] not in ('verified', 'complete'):
                    raise RuntimeError('unowned destination already exists: ' + str(final))
                guard(config, source, final)
                emit(phase='verifying')
                verify(source, final, fd)
            else:
                if is_directory:
                    payload.mkdir(exist_ok=True)
                guard(config, source, payload)
                atomic_json(receipt, dict(identity=identity, phase='copying'))
                emit(phase='copying')
                transfer(source, payload, emit, fd)
                guard(config, source, payload)
                emit(phase='verifying', rate_bps=0, eta_seconds=None)
                verify(source, payload, fd)
                guard(config, source, payload)
                atomic_json(receipt, dict(identity=identity, phase='verified'))
                emit(phase='publishing')
                publish(payload, final)
            atomic_json(receipt, dict(identity=identity, phase='complete'))
            emit(phase='item_complete', percent=100, rate_bps=0, eta_seconds=0,
                 completed_items=state['completed_items'] + 1)
        emit(phase='complete', percent=100, rate_bps=0, eta_seconds=0)
    except BaseException as exc:
        emit(phase='failed', rate_bps=0, eta_seconds=None, error=str(exc))
        raise
    finally:
        if fd is not None:
            os.close(fd)


def controller(config, script):
    STATUS.parent.mkdir(parents=True, exist_ok=True)
    fd = lock(STATUS.with_suffix('.lock'))
    try:
        encoded_script = base64.b64encode(script).decode()
        encoded_config = base64.b64encode(json.dumps(config).encode()).decode()
        python = "import base64;exec(compile(base64.b64decode(%r),'nas500-worker','exec'))" % encoded_script
        command = shlex.join(['python3', '-u', '-c', python, '--worker', encoded_config])
        process = subprocess.Popen(['ssh', '-oBatchMode=yes', '-oServerAliveInterval=15',
                                    '-oServerAliveCountMax=3', config['host'], command],
                                   stdout=subprocess.PIPE, text=True, pass_fds=(fd,))
        latest = None
        try:
            for line in process.stdout:
                latest = json.loads(line)
                atomic_json(STATUS, latest)
            code = process.wait()
            if code or not latest or latest['phase'] != 'complete':
                raise RuntimeError('SSH worker failed or ended without completion; exit=' + str(code))
        except BaseException as exc:
            failed = latest or dict(current_item=None, percent=0, bytes_done=0, total_bytes=None,
                                    completed_items=0, total_items=len(config['items']),
                                    source=config['source_root'], target=config['target_root'])
            failed.update(phase='failed', rate_bps=0, eta_seconds=None, error=str(exc),
                          updated_at=datetime.datetime.now(datetime.timezone.utc).isoformat())
            atomic_json(STATUS, failed)
            raise
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait()
            process.stdout.close()
    finally:
        os.close(fd)


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--worker':
        configuration = json.loads(base64.b64decode(sys.argv[2]))
        validate(configuration)
        worker(configuration, lambda event: print(json.dumps(event), flush=True))
    elif len(sys.argv) == 2:
        configuration = json.loads(Path(sys.argv[1]).read_text())
        validate(configuration)
        controller(configuration, Path(__file__).read_bytes())
    else:
        raise SystemExit('usage: migrate.py IMMUTABLE_QUEUE.json')
