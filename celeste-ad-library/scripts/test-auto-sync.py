"""Safety/regression checks without contacting Vercel or modifying source assets."""
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('auto_sync', Path(__file__).with_name('auto-sync.py'))
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)

class AutoSyncTests(unittest.TestCase):
    def test_destination_retry_is_checked_even_when_source_is_unchanged(self):
        from contextlib import nullcontext
        settings = {'projectId': sync.EXPECTED_PROJECT, 'sourceDirectories': [], 'syncForeplayStaticWinners': True}
        with patch.object(sync, 'read_json', side_effect=[settings, {'projectId': sync.EXPECTED_PROJECT}, {'sourceFingerprint': 'same'}]), patch.object(sync, 'lock', return_value=nullcontext()), patch.object(sync, 'source_paths', return_value=[]), patch.object(sync, 'fingerprint', return_value=('same', 0)), patch.object(sync, 'unknown_sources', return_value=[]), patch.object(sync, 'sync_foreplay', return_value={'status':'changes_detected'}) as downstream:
            sync.main(); downstream.assert_called_once()

    def test_rejects_production_before_inspection(self):
        with patch.object(sync, 'run') as run:
            with self.assertRaisesRegex(RuntimeError, 'Unexpected Vercel environment'):
                sync.verify_preview({'readyState': 'READY', 'target': 'production'})
            run.assert_not_called()

    def test_rejects_unready_and_foreign_deployments(self):
        for deployment in [{'readyState': 'BUILDING', 'target': None}, {'readyState': 'READY', 'target': None, 'url': 'https://other.vercel.app'}]:
            with self.subTest(deployment=deployment), patch.object(sync, 'run') as run:
                with self.assertRaises(RuntimeError): sync.verify_preview(deployment)
                run.assert_not_called()

    def test_verifies_actual_preview_not_just_exit_code(self):
        deployment = {'readyState': 'READY', 'target': None, 'url': 'https://celeste-ad-library-01a137cf-example-virtulift.vercel.app'}
        with patch.object(sync, 'run', return_value=('', 'target production')):
            with self.assertRaisesRegex(RuntimeError, 'independently confirm'): sync.verify_preview(deployment)
        with patch.object(sync, 'run', return_value=('', 'target preview\nstatus Ready')):
            self.assertEqual(sync.verify_preview(deployment), deployment['url'])

    def test_parses_cli_json_without_trusting_surrounding_output(self):
        self.assertEqual(sync.deployment_result('banner\n{"status":"ok","deployment":{"id":"dpl_test"}}\nnoise')['id'], 'dpl_test')
        with self.assertRaises(RuntimeError): sync.deployment_result('Build succeeded, no deployment metadata')

    def test_unchanged_run_cannot_build_or_deploy(self):
        from contextlib import nullcontext
        settings = {'projectId': sync.EXPECTED_PROJECT, 'sourceDirectories': []}
        with patch.object(sync, 'read_json', side_effect=[settings, {'projectId': sync.EXPECTED_PROJECT}, {'sourceFingerprint': 'same'}]), patch.object(sync, 'lock', return_value=nullcontext()), patch.object(sync, 'source_paths', return_value=[]), patch.object(sync, 'fingerprint', return_value=('same', 0)), patch.object(sync, 'unknown_sources', return_value=[]), patch.object(sync, 'run') as run:
            sync.main()
            run.assert_not_called()

if __name__ == '__main__': unittest.main()
