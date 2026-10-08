import sys, json; sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\shopify_upload')
from upload_gymshark_demo import Data
from collections import Counter
data = Data()
p = data.by_handle["gymshark-everyday-seamless-leggings-leggings-blue-aw26-b7a3l-uctn"]
print(json.dumps(p['pdp_product'].get('seo'), ensure_ascii=False))
print([m['src'] for m in p['algolia_record']['media']])
print(Counter(json.dumps(sorted((x.get('pdp_product') or {}).get('seo', {}).keys())) for x in data.products))
print(Counter((bool((x.get('pdp_product') or {}).get('seo', {}).get('title')), bool((x.get('pdp_product') or {}).get('seo', {}).get('description'))) for x in data.products))
pl = data.product_payload(p, 'LOC')
print('seo' in pl)
print(json.dumps([m for m in pl['metafields'] if m['type'] in ('date_time','number_decimal','boolean','number_integer')], ensure_ascii=False)[:1500])
