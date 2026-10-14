import copy
import json
from pathlib import Path
import unittest
from copy_adaptations import apply

POLICY = json.loads((Path(__file__).resolve().parents[1] / 'copy-policy.json').read_text(encoding='utf-8'))

class CopyTests(unittest.TestCase):
    def ad(self):
        return {'id': 'future-ad', 'originalCopy': {'primary': 'Untouched source'}, 'status': 'attention', 'versions': [], 'cards': []}

    def test_carousel_without_overview_gets_complete_copy(self):
        ad = self.ad(); ad['cards'] = [{'versions': [{'id': 'first', 'image': '/one.png'}]}]
        apply([ad], POLICY)
        for value in [ad['adaptedCopy'], ad['cards'][0]['copy'], ad['cards'][0]['versions'][0]['copy']]:
            self.assertTrue(all(value[k] for k in ('primary', 'headline', 'description')))

    def test_partial_revision_keeps_its_saved_words(self):
        ad = self.ad(); ad['versions'] = [{'archived': False, 'copy': {'primary': 'Saved author copy', 'headline': 'Saved headline'}}]
        apply([ad], POLICY)
        self.assertEqual(ad['versions'][0]['copy']['primary'], 'Saved author copy')
        self.assertEqual(ad['versions'][0]['copy']['headline'], 'Saved headline')
        self.assertTrue(ad['versions'][0]['copy']['description'])

    def test_historical_copy_source_and_review_flags_stay_intact(self):
        ad = self.ad(); ad['versions'] = [{'archived': True, 'copy': {'primary': 'FALLSALE', 'headline': '', 'description': ''}}]
        archived = copy.deepcopy(ad['versions'][0]); source = copy.deepcopy(ad['originalCopy'])
        apply([ad], POLICY)
        self.assertEqual(ad['versions'][0], archived)
        self.assertEqual(ad['originalCopy'], source)
        self.assertEqual(ad['status'], 'attention')
        self.assertNotIn('FALLSALE', ad['adaptedCopy']['primary'])

    def test_new_revision_inherits_the_ad_copy(self):
        ad = self.ad(); ad['versions'] = [{'archived': False, 'copy': {'primary': 'Saved adaptation'}}, {'archived': False, 'copy': {}}]
        apply([ad], POLICY)
        self.assertEqual(ad['versions'][1]['copy']['primary'], 'Saved adaptation')

    def test_import_is_idempotent(self):
        ad = self.ad(); apply([ad], POLICY); once = copy.deepcopy(ad)
        apply([ad], POLICY); self.assertEqual(ad, once)

if __name__ == '__main__': unittest.main()
