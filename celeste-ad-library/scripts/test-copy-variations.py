import copy
import json
from pathlib import Path
import unittest
from copy_variations import apply, normalized, workflow_copy

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT.parent / 'leggings-ad-library'
read = lambda p: json.loads(p.read_text(encoding='utf-8'))
ADS = read(ROOT / 'data/library.json')['ads']
POLICY = read(ROOT / 'copy-variations-policy.json')
WORKFLOW = read(DEST / 'data/workflow.json')
BY_ID = {a['id']: a for a in ADS}

class VariationTests(unittest.TestCase):
    def assert_options(self, choices, base=None, owner=None):
        self.assertEqual(len(choices), 4 if base else 5)
        all_copies = ([base] if base else []) + [v['copy'] for v in choices]
        for field in ('primary','headline','description'):
            self.assertEqual(len({normalized(v[field]) for v in all_copies}), 5, (owner, field))
        for v in choices:
            source = BY_ID[v['sourceAdId']]
            self.assertNotEqual(v['sourceAdId'], owner)
            self.assertEqual(v['copy']['primary'], source['adaptedCopy']['primary'])
            self.assertTrue(source['originalCopy']['primary'].strip(), 'Use actual source-ad copy')
            self.assertEqual(v['sourceUrl'], source['sourceUrl'])
            self.assertIn(v['copy']['headline'], POLICY['offerHeadlines'])
            self.assertIn(v['copy']['description'], POLICY['proofDescriptions'])
            self.assertNotRegex(v['copy']['description'].lower(), r'\$|shipping|free|bogo|buy|%|discount')
            self.assertNotRegex(normalized(v['copy']['headline']), r'ultrasculpt|celeste|58%|50%')

    def test_every_ad_and_card_has_five_distinct_fields(self):
        for ad in ADS:
            with self.subTest(ad=ad['id']):
                self.assert_options(ad['copyVariations'], ad['adaptedCopy'], ad['id'])
                for card in ad['cards']:
                    self.assert_options(card['copyVariations'], card['copy'], ad['id'])

    def test_every_workflow_render_resolves_five_options(self):
        generated = workflow_copy(WORKFLOW, ADS, POLICY, DEST)
        self.assertEqual(set(generated['items']), {i['id'] for i in WORKFLOW['items']})
        self.assertEqual(generated, read(DEST / 'data/workflow-copy-variations.json'))
        for entry in generated['items'].values(): self.assert_options(entry['variations'])

    def test_distinct_angles_get_different_sources(self):
        a = BY_ID['01-03-V12794']['cards']
        self.assertNotEqual(a[1]['copyVariations'], a[2]['copyVariations'])
        w = POLICY['workflow']
        for left,right in [('hero-12s','hero-20s'),('ugc-multilook-1','ugc-multilook-2'),('unboxing-desk','unboxing-selfie'),('static-stack','static-callout')]:
            self.assertNotEqual(w[left]['sourceAds'],w[right]['sourceAds'])

    def test_reuses_revised_foreplay_copy_and_emojis(self):
        ads = copy.deepcopy(ADS)
        next(a for a in ads if a['id']=='hero-12')['adaptedCopy']['primary'] = 'Pocket copy\n\n✅ Refreshed 💙'
        apply(ads, POLICY)
        options = next(a for a in ads if a['id']=='fb-02')['copyVariations']
        self.assertEqual(options[0]['copy']['primary'], 'Pocket copy\n\n✅ Refreshed 💙')

    def test_originals_media_main_copy_and_flags_untouched(self):
        def clean(ads):
            ads = copy.deepcopy(ads)
            for a in ads:
                for obj in [a, *a['cards']]:
                    obj.pop('copyVariations',None); obj.pop('copyVariationFocus',None)
            return ads
        result = apply(copy.deepcopy(ADS), POLICY)
        self.assertEqual(clean(result),clean(ADS))
        self.assertEqual(apply(copy.deepcopy(result), POLICY),result)

    def test_unreviewed_creative_and_render_cannot_inherit_generic_copy(self):
        ads = copy.deepcopy(ADS);ads[0]['id']='new-ad'
        with self.assertRaisesRegex(ValueError,'matching required'): apply(ads,POLICY)
        workflow = copy.deepcopy(WORKFLOW);workflow['items'][0]['asset']='changed-video.mp4'
        with self.assertRaisesRegex(ValueError,'individual copy matching'): workflow_copy(workflow,ADS,POLICY,DEST)

    def test_duplicate_other_ad_primary_is_rejected(self):
        policy=copy.deepcopy(POLICY);policy['foreplay']['fb-01']['sourceAds']=['fb-15','15-01-U0344','fb-09','fb-13']
        with self.assertRaisesRegex(ValueError,'Duplicate'): apply(copy.deepcopy(ADS),policy)

if __name__ == '__main__': unittest.main()
