import sys, json; sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\shopify_upload')
from upload_gymshark_demo import Data, SIZE_ORDER
data = Data()
P = data.products
print(len(P))
p0 = P[0]
print(list(p0.keys()))
print(list(p0['algolia_record'].keys()))
from collections import Counter
print(Counter(p['algolia_record'].get('canonicalColour') for p in P))
print('positions', sorted([p.get('position') for p in P if p.get('position') is not None])[:5], sum(1 for p in P if p.get('position') is None))
print('in_default', Counter(bool(p.get('in_default_collection_view')) for p in P))
print('compareAt', [p['algolia_record']['handle'] for p in P if p['algolia_record'].get('compareAtPrice')])
print('labels', Counter(tuple(p['algolia_record'].get('labels') or []) for p in P))
mc = sorted(P, key=lambda p: -len(p['algolia_record'].get('media') or []))
print('media max', [(p['algolia_record']['handle'], len(p['algolia_record'].get('media') or [])) for p in mc[:3]])
print('sizes', Counter(s['size'] for p in P for s in (p['algolia_record'].get('availableSizes') or [])))
print('sizes not in order', Counter(s['size'] for p in P for s in (p['algolia_record'].get('availableSizes') or []) if s['size'] not in SIZE_ORDER))
# leg length options?
for k in ('pdp_product',):
    print(list((p0.get(k) or {}).keys()))
print(json.dumps(p0['algolia_record'].get('availableSizes')[:2], ensure_ascii=False))
print(json.dumps((p0.get('pdp_product') or {}).get('availableSizes', [])[:2], ensure_ascii=False))
