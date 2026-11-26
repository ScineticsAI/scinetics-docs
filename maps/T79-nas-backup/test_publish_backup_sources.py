import json
from pathlib import Path
import tempfile
import unittest
from publish_backup_sources import GROUPS, publish
from backup_queue import plan


class Publication(unittest.TestCase):
    def test_replay_exclusions_and_links(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            src = base/'training-items-v1'/'v1'
            src.mkdir(parents=True)
            (src/'part.tmp').touch()
            (src/'valid').touch()
            (src/'link').symlink_to(base)
            manifest = base/'release.json'
            data = {key: [] for key in GROUPS}
            data.update(l3_published=[str(src)], live_write_exclude=[], other_exclude=[],
                        l3_exclude=[], l1_test_exclude=str(base/'test'), l3_registration_only=str(base/'draft'),
                        l2_external_targets_hold=[], exclude_transient=['*.partial*'])
            manifest.write_text(json.dumps(data))
            self.assertEqual(publish(manifest,base,base)['new'],1)
            self.assertEqual(publish(manifest,base,base)['new'],0)
            listing=plan(src,base/'plan')['chunks'][0]['listing']
            self.assertEqual(set(Path(listing).read_bytes().split(b'\0')),{b'link',b'valid',b''})
            for bad in [str(src/'link'),str(base/'training-items-v1')]:
                manifest.write_text(json.dumps(dict(data,l3_published=[bad])))
                with self.assertRaises(ValueError):
                    publish(manifest,base,base)
            manifest.write_text(json.dumps(dict(data,live_write_exclude=[str(src/'active')])) )
            with self.assertRaises(ValueError):
                publish(manifest,base,base)
            self.assertEqual(len(json.loads((base/'jobs.json').read_text())),1)
