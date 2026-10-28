import copy
import importlib.util
import json
from pathlib import Path
import re
import unittest
from copy_adaptations import apply, normalize

ROOT = Path(__file__).resolve().parents[1]
POLICY = json.loads((ROOT / 'copy-policy.json').read_text(encoding='utf-8'))
ADS = json.loads((ROOT / 'data/library.json').read_text(encoding='utf-8'))['ads']
spec = importlib.util.spec_from_file_location('builder', ROOT / 'scripts/build-source-copy-policy.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)

def current_copies(ad):
    yield ad['adaptedCopy']
    for version in ad['versions']:
        if not version['archived']: yield version['copy']
    for card in ad['cards']:
        yield card['copy']
        for version in card['versions']: yield version['copy']

class CopyTests(unittest.TestCase):
    def setUp(self):
        self.ads = copy.deepcopy(ADS)
        apply(self.ads, POLICY)

    def test_all_current_headlines_offer_descriptions_not_offer(self):
        for ad in self.ads:
            for value in current_copies(ad):
                with self.subTest(ad=ad['id']):
                    self.assertEqual(value['description'], '4.6★ · 10,837 reviews · 30-day returns')
                    offer_text = re.sub(r'\s+', ' ', re.sub('[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]', '', normalize(value['headline']))).strip()
                    offer_text = offer_text.removeprefix('bestseller is back in stock · ')
                    self.assertEqual(offer_text, 'buy 1, get 1 free · 2 pairs $49.95 · free shipping')
                    head = re.sub(r'buy 1,? get 1', 'buy 1, get 1', normalize(value['headline']).replace('one','1'))
                    for term in ['buy 1, get 1 free', '$49.95', 'free shipping']:
                        self.assertIn(term, head)
                    self.assertNotRegex(normalize(value['description']), r'[$£₹]|% *off|buy *[1234]|free shipping|discount|coupon')
                    self.assertNotRegex(normalize(' '.join(value.values())), r'\d+% *(?:off|saving)|(?:code|coupon):|sun25|sun30|power20|ml20|qm20|fall[s ]?sale|£|₹|350zł')

    def test_no_competitor_destinations_or_brand_names(self):
        for ad in self.ads:
            for value in current_copies(ad):
                text = normalize(' '.join(value.values()))
                for match in builder.URL_RE.finditer(text):
                    self.assertEqual(match[0].rstrip('.'), POLICY['adaptations'][ad['id']].get('productUrl', POLICY['productUrl']))
                for brand in builder.BRANDS + ['ELITEFIT','SootheKnit','CelluFit','IONIX','Lululemon','Scrublegging']:
                    self.assertNotRegex(text, r'(?<![a-z])' + re.escape(brand.casefold()) + r'(?![a-z])', ad['id'])

    def test_emojis_lines_indentation_and_blank_lines_survive(self):
        emoji = re.compile('[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]')
        for before, after in zip(ADS, self.ads):
            source, adapted = before['originalCopy']['primary'], after['adaptedCopy']['primary']
            if not source: continue
            with self.subTest(ad=before['id']):
                self.assertEqual(emoji.findall(source), emoji.findall(adapted))
                a, b = source.split('\n'), adapted.split('\n')
                self.assertEqual(len(a), len(b))
                for old, new in zip(a, b):
                    self.assertEqual(bool(old.strip()), bool(new.strip()))
                    self.assertEqual(re.match(r'^\s*',old)[0], re.match(r'^\s*',new)[0])
                    self.assertEqual(re.search(r'\s*$',old)[0], re.search(r'\s*$',new)[0])
        gear = next(a for a in self.ads if a['id']=='16-02-V11273')['adaptedCopy']['primary']
        self.assertTrue(gear.startswith('𝐔𝐧𝐥𝐞𝐚𝐬𝐡'))
        self.assertIn('𝐞𝐯𝐞𝐫𝐲𝐝𝐚𝐲 𝐜𝐨𝐧𝐟𝐢𝐝𝐞𝐧𝐜𝐞',gear)
        self.assertIn('✅ Sculpting high-rise design',gear)
        self.assertNotIn('American',gear)

    def test_originals_media_archives_and_flags_unchanged(self):
        def without_current_copy(ad):
            result = copy.deepcopy(ad)
            result.pop('adaptedCopy',None)
            for v in result['versions']:
                if not v['archived']: v.pop('copy',None)
            for c in result['cards']:
                c.pop('copy',None)
                for v in c['versions']: v.pop('copy',None)
            return result
        self.assertEqual([without_current_copy(a) for a in ADS], [without_current_copy(a) for a in self.ads])

    def test_new_image_revision_inherits_reviewed_copy(self):
        ad = self.ads[0]
        ad['versions'].append({'id':'future-image','archived':False,'copy':{'description':'OLD OFFER'},'image':'/media/new.png'})
        apply([ad], POLICY)
        self.assertEqual(ad['versions'][-1]['copy'], ad['adaptedCopy'])

    def test_changed_or_unknown_source_needs_review(self):
        ad = copy.deepcopy(self.ads[0]); ad['originalCopy']['primary'] += ' A new offer.'
        with self.assertRaisesRegex(ValueError,'source-copy review'): apply([ad],POLICY)
        ad['id']='unknown-source'
        with self.assertRaisesRegex(ValueError,'source-copy review'): apply([ad],POLICY)

    def test_missing_source_retains_explicit_companion_draft(self):
        for ad in self.ads:
            if not ad['originalCopy']['primary']:
                self.assertEqual(ad['adaptedCopy']['primary'],builder.SOURCELESS_PRIMARY[ad['id']])
                self.assertEqual(POLICY['adaptations'][ad['id']]['primaryOrigin'],'retained-companion-draft-no-source-primary')

    def test_links_do_not_interrupt_hooks_but_shop_links_survive(self):
        ads = {a['id']:a for a in self.ads}
        self.assertNotIn('https://',ads['03-02-V3913']['adaptedCopy']['primary'])
        self.assertIn('Shop Now: '+POLICY['productUrl'],ads['01-01-C0130']['adaptedCopy']['primary'])
        self.assertEqual(POLICY['credibility']['productReviewCount'],10837)
        self.assertNotIn('22,104',ads['03-02-V3913']['adaptedCopy']['description'])

    def test_approved_offer_framing_survives_without_product_brand_prefixes(self):
        ads = {a['id']:a for a in self.ads}
        self.assertTrue(ads['fb-09']['adaptedCopy']['headline'].startswith('💥𝐁𝐮𝐲'))
        self.assertTrue(ads['hero-07']['adaptedCopy']['headline'].startswith('BESTSELLER IS BACK IN STOCK ✨ · '))
        self.assertEqual(ads['fb-03']['adaptedCopy']['headline'], 'Buy 1, Get 1 Free · 2 pairs $49.95 · Free shipping')

    def test_import_is_idempotent(self):
        once = copy.deepcopy(self.ads)
        apply(self.ads,POLICY)
        self.assertEqual(self.ads,once)

if __name__ == '__main__': unittest.main()
