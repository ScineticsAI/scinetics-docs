import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('migrate', Path(__file__).with_name('migrate.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class MigrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.source = self.base / 'source'
        self.target = self.base / 'target'
        (self.source / 'nested/tree').mkdir(parents=True)
        (self.source / 'nested/tree/data').write_bytes(b'actual bytes\n' * 1000)
        (self.source / 'nested/tree/link').symlink_to('data')
        self.config = dict(source_root=str(self.source), target_root=str(self.target),
                           source_mount={}, target_mount={'target': str(self.target)},
                           items=[dict(id='tree', relative_path='nested/tree')])
        self.events = []

    def run_worker(self):
        with patch.object(m, 'guard'):
            m.worker(self.config, self.events.append)

    def test_real_rsync_copy_publish_restart_and_append_file(self):
        self.run_worker()
        final = self.target / 'nested/tree'
        self.assertEqual((final / 'data').read_bytes(), (self.source / 'nested/tree/data').read_bytes())
        self.assertTrue((final / 'link').is_symlink())
        self.assertEqual(self.events[-1]['phase'], 'complete')
        self.assertTrue(any(e['bytes_done'] > 0 for e in self.events))
        self.run_worker()
        (self.source / 'root.py').write_text('root file\n')
        self.config['items'].append(dict(id='root-file', relative_path='root.py', kind='file'))
        self.run_worker()
        self.assertEqual((self.target / 'root.py').read_text(), 'root file\n')
        self.assertEqual(self.events[-1]['completed_items'], 2)

    def test_interrupted_copy_resumes_existing_partial(self):
        def interrupted(source, destination, emit, fd):
            (destination / 'data').write_bytes(b'partial')
            raise RuntimeError('simulated disconnect')
        with patch.object(m, 'transfer', interrupted):
            with self.assertRaisesRegex(RuntimeError, 'disconnect'):
                self.run_worker()
        self.assertFalse((self.target / 'nested/tree').exists())
        self.assertEqual((self.target / '.incoming/tree/data/data').read_bytes(), b'partial')
        self.run_worker()
        self.assertEqual(self.events[-1]['phase'], 'complete')

    def test_checksum_mismatch_blocks_publication(self):
        real = m.transfer
        def corrupt(source, destination, emit, fd):
            real(source, destination, emit, fd)
            path = destination / 'data'
            stat = path.stat()
            path.write_bytes(b'X' * stat.st_size)
            os.utime(path, ns=(stat.st_atime_ns, stat.st_mtime_ns))
        with patch.object(m, 'transfer', corrupt):
            with self.assertRaisesRegex(RuntimeError, 'checksum verification'):
                self.run_worker()
        self.assertFalse((self.target / 'nested/tree').exists())

    def test_unowned_final_conflict(self):
        (self.target / 'nested/tree').mkdir(parents=True)
        self.target.chmod(0o700)
        with self.assertRaisesRegex(RuntimeError, 'unowned destination'):
            self.run_worker()

    def test_crash_after_rename_recovers_verified_receipt(self):
        real = m.publish
        def crash(source, target):
            real(source, target)
            raise RuntimeError('simulated crash after rename')
        with patch.object(m, 'publish', crash):
            with self.assertRaisesRegex(RuntimeError, 'after rename'):
                self.run_worker()
        self.run_worker()
        self.assertEqual(self.events[-1]['phase'], 'complete')

    def test_mount_mismatch_before_any_target_write(self):
        with patch.object(m, 'check_mount', side_effect=RuntimeError('mount identity mismatch')):
            with self.assertRaisesRegex(RuntimeError, 'mount identity'):
                m.worker(self.config, self.events.append)
        self.assertFalse(self.target.exists())

    def test_findmnt_checks_identity_and_nonexistent_parent(self):
        result = type('Result', (), {'stdout': json.dumps({'filesystems': [
            {'target': '/', 'source': 'actual', 'fstype': 'nfs'}]})})()
        with patch.object(m.subprocess, 'run', return_value=result) as run:
            m.check_mount(self.base / 'missing/deeper', {'target': '/', 'source': 'actual', 'fstype': 'nfs'})
            self.assertEqual(run.call_args.args[0][3], str(self.base))
            with self.assertRaisesRegex(RuntimeError, 'identity mismatch'):
                m.check_mount(self.base, {'target': '/', 'source': 'wrong', 'fstype': 'nfs'})

    def test_lock_conflict(self):
        path = self.base / 'lock'
        fd = m.lock(path)
        try:
            with self.assertRaisesRegex(RuntimeError, 'another migration'):
                m.lock(path)
        finally:
            os.close(fd)

    def test_rename_never_overwrites_empty_directory(self):
        source, target = self.base / 'a', self.base / 'b'
        source.mkdir()
        target.mkdir()
        with self.assertRaises(FileExistsError):
            m.publish(source, target)
        self.assertTrue(source.exists())

    def test_queue_change_rejected(self):
        self.run_worker()
        self.config['items'][0]['id'] = 'replacement'
        with self.assertRaisesRegex(RuntimeError, 'immutable'):
            self.run_worker()

    def test_progress(self):
        actual = m.parse_progress('  1,024  50%  1.50MB/s  0:00:02')
        self.assertEqual(actual['bytes_done'], 1024)
        self.assertEqual(actual['total_bytes'], 2048)
        self.assertEqual(actual['rate_bps'], 1.5 * 1024 ** 2)
        self.assertEqual(actual['eta_seconds'], 2)

    def test_controller_with_fake_ssh_and_disconnect(self):
        self.config['host'] = 'h01'
        binary = self.base / 'ssh'
        status = self.base / 'status.json'
        binary.write_text('#!/usr/bin/env python3\nimport json\nprint(json.dumps({"phase": "complete"}))\n')
        binary.chmod(0o700)
        with patch.object(m, 'STATUS', status), patch.dict(os.environ, PATH=str(self.base) + ':' + os.environ['PATH']):
            m.controller(self.config, b'# fake remote script')
            self.assertEqual(json.loads(status.read_text())['phase'], 'complete')
            binary.write_text('#!/usr/bin/env python3\nraise SystemExit(255)\n')
            with self.assertRaisesRegex(RuntimeError, 'SSH worker failed'):
                m.controller(self.config, b'# fake remote script')
            failure = json.loads(status.read_text())
            self.assertEqual(failure['phase'], 'failed')
            self.assertEqual(failure['total_items'], 1)


if __name__ == '__main__':
    unittest.main()
