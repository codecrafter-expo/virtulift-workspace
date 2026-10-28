import importlib.util
from pathlib import Path
from contextlib import nullcontext
from unittest.mock import patch
import unittest
import tempfile
import hashlib

spec = importlib.util.spec_from_file_location('foreplay', Path(__file__).with_name('auto-sync-foreplay.py'))
sync = importlib.util.module_from_spec(spec); spec.loader.exec_module(sync)

class ForeplaySyncTests(unittest.TestCase):
    def test_verified_alias_is_assigned_after_domain_check(self):
        domains = '{"domains":[{"name":"' + sync.HOST + '","projectId":"' + sync.PROJECT + '","verified":true}]}'
        with patch.object(sync, 'inspect_live', side_effect=['old', 'new']), patch.object(sync, 'run', side_effect=[domains, '']) as run:
            self.assertEqual(sync.activate_verified_deployment({'id':'new','url':'verified.example'}, 'old'), 'new')
            self.assertEqual(run.call_args_list[-1].args[0], ['vercel.cmd','alias','set','verified.example',sync.HOST])

    def test_alias_does_not_overwrite_another_deployment(self):
        with patch.object(sync, 'inspect_live', return_value='concurrent'), patch.object(sync, 'run') as run:
            with self.assertRaisesRegex(RuntimeError, 'changed during deployment'):
                sync.activate_verified_deployment({'id':'new','url':'verified.example'}, 'old')
            run.assert_not_called()

    def test_alias_requires_verified_project_domain(self):
        with patch.object(sync, 'inspect_live', return_value='old'), patch.object(sync, 'run', return_value='{"domains":[]}') as run:
            with self.assertRaisesRegex(RuntimeError, 'not a verified domain'):
                sync.activate_verified_deployment({'id':'new','url':'verified.example'}, 'old')
            self.assertEqual(run.call_count, 1)

    def test_preservation_detects_changed_file(self):
        audit = sync.ROOT / '.audit'
        audit.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=audit) as directory:
            root = Path(directory)
            asset = root / 'app.js'
            asset.write_bytes(b'production')
            expected = hashlib.sha1(b'production').hexdigest()
            with patch.object(sync, 'ROOT', root):
                sync.verify_preserved({'app.js': expected})
                asset.write_bytes(b'unrelated change')
                with self.assertRaisesRegex(RuntimeError, 'differ outside'):
                    sync.verify_preserved({'app.js': expected})

    def test_dependency_patch_triggers_export(self):
        audit = sync.ROOT / '.audit'
        audit.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=audit) as directory:
            root = Path(directory) / 'destination'
            source = Path(directory) / 'source'
            root.mkdir(); source.mkdir()
            package = source / 'package.json'
            package.write_text('{"dependencies":{"next":"16.4.0"}}')
            with patch.object(sync, 'ROOT', root), patch.object(sync, 'SOURCE', source):
                before = sync.fingerprint()
                package.write_text('{"dependencies":{"next":"16.4.3"}}')
                self.assertNotEqual(before, sync.fingerprint())

    def test_unchanged_does_not_build_or_deploy(self):
        with patch.object(sync, 'read', side_effect=[{'projectId':sync.PROJECT}, {'fingerprint':'same'}]), patch.object(sync, 'lock', return_value=nullcontext()), patch.object(sync, 'fingerprint', return_value='same'), patch.object(sync, 'run') as run:
            sync.main(); run.assert_not_called()

    def test_wrong_project_never_deploys(self):
        with patch.object(sync, 'read', return_value={'projectId':'other'}), patch.object(sync, 'run') as run:
            with self.assertRaisesRegex(RuntimeError, 'project link changed'): sync.main()
            run.assert_not_called()

    def test_failed_deploy_does_not_record_success(self):
        with patch.object(sync, 'read', side_effect=[{'projectId':sync.PROJECT}, {}]), patch.object(sync, 'lock', return_value=nullcontext()), patch.object(sync, 'fingerprint', return_value='changed'), patch.object(sync, 'inspect_live', side_effect=RuntimeError('network failure')), patch.object(sync.os, 'replace') as replace:
            with self.assertRaisesRegex(RuntimeError, 'network failure'): sync.main()
            replace.assert_not_called()

    def test_file_inventory_and_scope(self):
        self.assertEqual(sync.flatten([{'name':'src','type':'directory','children':[{'name':'app.js','type':'file','uid':'hash'}]}]), {'app.js':'hash'})
        self.assertTrue(sync.managed('foreplay/media/a.png'))
        self.assertFalse(sync.managed('app.js'))
        self.assertFalse(sync.managed('data/live-ads.json'))
        self.assertFalse(sync.managed('data/workflow.json'))
        self.assertFalse(sync.managed('workflow/video/hero-12s.mp4'))
        self.assertFalse(sync.managed('index.html'))
        for file in sync.WORKFLOW_COPY_FILES: self.assertTrue(sync.managed(file))
        with self.assertRaisesRegex(RuntimeError, 'missing locally'): sync.verify_preserved({'../outside.js':'bad'})

if __name__ == '__main__': unittest.main()
