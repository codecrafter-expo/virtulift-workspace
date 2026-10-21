import importlib.util
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

spec = importlib.util.spec_from_file_location('study',Path(__file__).with_name('study.py'))
study = importlib.util.module_from_spec(spec)
spec.loader.exec_module(study)

class StudyTests(unittest.TestCase):
    def test_selection_deduplicates_without_counting_images_or_reordering(self):
        m={'account':'thebranding.ai','videos':[]}
        rows=[{'url':f'https://www.instagram.com/thebranding.ai/reel/{x}/'} for x in ['AAA','BBB','AAA','CCC','DDD']]
        study.merge_rows(m,rows,3)
        self.assertEqual([r['id'] for r in m['videos']],['AAA','BBB','CCC'])
        self.assertEqual([r['rank'] for r in m['videos']],[1,2,3])
        self.assertTrue(m['discovery_complete'])

    def test_resume_preserves_download_receipts(self):
        m={'account':'thebranding.ai','videos':[{'id':'AAA','rank':1,'status':'downloaded','sha256':'verified'}]}
        study.merge_rows(m,[{'url':'https://www.instagram.com/reel/AAA/','views':'100K'}],100)
        self.assertEqual(m['videos'][0]['sha256'],'verified')
        self.assertEqual(m['videos'][0]['views'],'100K')
        self.assertFalse(m['discovery_complete'])

    def test_rejects_other_accounts_and_arbitrary_urls(self):
        for url in ['https://evil.test/reel/AAA/','https://www.instagram.com/other/reel/AAA/','file:///etc/passwd']:
            with self.assertRaises(ValueError): study.canonical(url,'thebranding.ai')

    def test_report_does_not_claim_machine_evidence_was_reviewed(self):
        scratch = Path(__file__).resolve().parent/'tests'/'output'
        scratch.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as temp:
            root=Path(temp)
            self.assertTrue(root.resolve().is_relative_to(scratch.resolve()))
            m={'videos':[{'id':'AAA','url':'https://www.instagram.com/reel/AAA/','rank':1,
                         'status':'downloaded','caption':'<script>untrusted()</script>'}]}
            study.save(root/'evidence'/'AAA.json',{'evidence_ready':True})
            args=SimpleNamespace(account='thebranding.ai',limit=100)
            study.report(args,root,m)
            summary=study.read(root/'coverage.json')
            self.assertEqual(summary['evidence_prepared'],1)
            self.assertEqual(summary['editorially_reviewed'],0)
            page=(root/'index.html').read_text(encoding='utf-8')
            self.assertNotIn('<script>untrusted()',page)
            self.assertIn('&lt;script&gt;',page)

if __name__=='__main__': unittest.main()
