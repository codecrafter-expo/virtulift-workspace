"""Read-only refresh of the prior two-pack child map; never purchases or maps."""
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
import json, re, hashlib
import requests
from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / 'v7-shopify/preset-addition/research/two-and-singles.json'
prior = json.loads(SOURCE.read_text(encoding='utf-8'))

def js_value(html, key):
    match = re.search('"' + key + r'"\s*:\s*', html)
    if match:
        try: return json.JSONDecoder().raw_decode(html[match.end():])[0]
        except ValueError: return None

def fetch(item):
    preset, size, child = item
    rec = {'preset_id': preset['id'], 'supplier_colour': preset['supplierLabel'],
           'supplier_size': size, 'asin': child['asin'], 'url': child['url'],
           'supplier_quantity': 1, 'garments_per_supplier_unit': 2,
           'prior_verified_at': prior['captured_at_utc']}
    try:
        r = requests.get(child['url'], headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36'}, timeout=40)
        soup = BeautifulSoup(r.text, 'html.parser')
        text = lambda selector: (soup.select_one(selector).get_text(' ', strip=True) if soup.select_one(selector) else None)
        rec.update(http_status=r.status_code, final_url=r.url, response_sha256=hashlib.sha256(r.content).hexdigest(),
                   title=text('#productTitle'), selected_rows=[n.get_text(' ',strip=True) for n in soup.select('[id^="inline-twister-row-"]')],
                   availability=text('#availability'), price=text('#corePrice_feature_div .a-offscreen') or text('#corePriceDisplay_desktop_feature_div .a-offscreen'),
                   current_dimensions=(js_value(r.text,'dimensionValuesDisplayData') or {}).get(child['asin']),
                   catalog=js_value(r.text,'dimensionValuesDisplayData'),
                   product_details=text('#productDetails_techSpec_section_1') or text('#detailBullets_feature_div'),
                   features=text('#feature-bullets'))
        rec['current_child_verified'] = bool(rec['title'] and rec['current_dimensions'] and size in rec['current_dimensions'] and preset['supplierLabel'] in rec['current_dimensions'])
    except Exception as error:
        rec.update(error=type(error).__name__, current_child_verified=False)
    return rec

targets=[(p,s,c) for p in prior['two_pack']['recommended_four_presets'] for s,c in p['child_asins_by_size'].items()]
rows=list(ThreadPoolExecutor(max_workers=3).map(fetch,targets))
result={'captured_at_utc':datetime.now(timezone.utc).isoformat(), 'mode':'Read-only Amazon requests; no cart/order/Shopify/AutoDS changes', 'prior_source':str(SOURCE), 'children':rows}
(HERE/'two-pack-http.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps([{'asin':r['asin'],'http_status':r.get('http_status'),'title':r.get('title'),'selected':r.get('current_dimensions'),'verified':r['current_child_verified'],'error':r.get('error')} for r in rows],indent=2))
