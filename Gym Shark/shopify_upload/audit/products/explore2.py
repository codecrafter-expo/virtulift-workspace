import sys, json; sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\shopify_upload')
from upload_gymshark_demo import Data
from collections import Counter
data = Data()
P = data.products
for p in P:
    r = p['algolia_record']; pdp = p.get('pdp_product') or {}
    if pdp.get('legLengths'):
        print('LEG', r['handle'], json.dumps(pdp.get('legLengths'))[:300])
print(Counter(type(r['algolia_record'].get('compareAtPrice')).__name__ for r in P))
print([(p['algolia_record']['handle'], p['algolia_record']['price'], p['algolia_record'].get('compareAtPrice'), (p.get('pdp_product') or {}).get('compareAtPrice')) for p in P if p['algolia_record'].get('compareAtPrice')][:10])
print('pdp compareAt', [(p['algolia_record']['handle'], (p.get('pdp_product') or {}).get('compareAtPrice')) for p in P if (p.get('pdp_product') or {}).get('compareAtPrice')][:10])
byPos = {p.get('position'): p['algolia_record']['handle'] for p in P if p.get('position')}
print('pos1', byPos.get(1), 'pos60', byPos.get(60), 'pos126', byPos.get(126), max(byPos))
dso = [p['algolia_record']['handle'] for p in P if not p.get('in_default_collection_view')]
print('dso', len(dso), dso[:43])
print('no pdp', [p['algolia_record']['handle'] for p in P if not p.get('pdp_product')])
print('pdp desc missing', sum(1 for p in P if not (p.get('pdp_product') or {}).get('description')))
print('seo', Counter(bool((p.get('pdp_product') or {}).get('seo')) for p in P))
print('size guide key missing', [p['algolia_record']['handle'] for p in P if not (data.meta.get('size_guides') or {}).get(p.get('size_guide_key') or '')])
print('no media', [p['algolia_record']['handle'] for p in P if not p['algolia_record'].get('media')])
print('media keys', list(P[0]['algolia_record']['media'][0].keys()))
print('sizes out of order in record', sum(1 for p in P if [s['size'] for s in p['algolia_record']['availableSizes']] != sorted([s['size'] for s in p['algolia_record']['availableSizes']], key=['xxs','xs','s','m','l','xl','xxl','3xl'].index)))
print('price per size differs', [p['algolia_record']['handle'] for p in P if any(s.get('price') != p['algolia_record']['price'] for s in p['algolia_record']['availableSizes'])][:5])
print('neg inv', sum(1 for p in P for s in p['algolia_record']['availableSizes'] if (s.get('inventoryQuantity') or 0) < 0))
print('missing barcode', sum(1 for p in P for s in p['algolia_record']['availableSizes'] if not {x.get('sku'):x.get('barcode') for x in (p.get('pdp_product') or {}).get('availableSizes') or []}.get(s['sku'])))
print('buckets', data.buckets)
print('colour none', [p['algolia_record']['handle'] for p in P if not p['algolia_record'].get('colour')])
