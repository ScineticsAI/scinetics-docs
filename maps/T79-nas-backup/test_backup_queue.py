"""Local queue policy tests; no real N data or h01 writes."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import backup_queue as q


class BackupQueueTest(unittest.TestCase):
    def test_small_file_packs_and_large_direct_file(self):
        with tempfile.TemporaryDirectory() as temp, mock.patch.object(q, 'MAX_PACK', 10):
            source=Path(temp)/'source';source.mkdir()
            for name,size in [('a',4),('b',6),('c',7),('large',11)]:
                (source/name).write_bytes(b'x'*size)
            result=q.plan(source,Path(temp)/'plan')
            self.assertEqual(result['files'],4)
            self.assertEqual(result['logical_bytes'],28)
            self.assertEqual([x['kind'] for x in result['chunks']],['pack','pack','large'])
            self.assertEqual(result['chunks'][0]['bytes'],10)

    def test_unapproved_mutable_and_non_n_sources_wait(self):
        job={'id':'one','scope':'team','source':'/nas/nas3/users/wzc/datasets/frozen','authorized':True,
             'authority':'user','immutable':True,'owner_confirmed':'DATA','freeze_exception':True}
        self.assertIsNone(q.validate(job,True))
        self.assertEqual(q.validate({**job,'immutable':False},True),'WAITING_IMMUTABLE_OWNER_CONFIRMATION')
        self.assertEqual(q.validate({**job,'freeze_exception':False},True),'WAITING_FREEZE_EXCEPTION')
        self.assertEqual(q.validate({**job,'source':'/mnt/h100t-30t/x'},False),'INVALID_N_SOURCE')

    def test_empty_queue_and_authorization_do_not_start_transfer(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            q.save(root/'jobs.json',[{'id':'one','source':'/nas/nas3/users/wzc/datasets/frozen'}])
            self.assertEqual(q.once(root),{'one':'WAITING_AUTHORIZED_SOURCE'})
            self.assertEqual(json.loads((root/'queue-status.json').read_text())['jobs']['one'],
                             'WAITING_AUTHORIZED_SOURCE')


if __name__=='__main__':
    unittest.main()
