"""Read-only Meta interest research; credentials never included in output."""
import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
config = {}
for line in (ROOT / 'BrandSearch-pipeline' / '.env').read_text(encoding='utf-8-sig').splitlines():
    if '=' in line and not line.lstrip().startswith('#'):
        k, v = line.split('=', 1)
        config[k.strip()] = v.strip().strip('\"').strip("'")
base = 'https://graph.facebook.com/' + config.get('GRAPH_VERSION', 'v21.0')
headers = {'Authorization': 'Bearer ' + config['META_ACCESS_TOKEN']}
account = config['META_AD_ACCOUNT_ID']
if not account.startswith('act_'):
    account = 'act_' + account

def get(path, params):
    try:
        r = requests.get(base + '/' + path, params=params, headers=headers, timeout=35)
        body = r.json()
        if r.status_code != 200:
            e = body.get('error', {})
            return {'error': {'code': e.get('code'), 'message': e.get('message', '')[:400]}}
        body.pop('paging', None)
        return body
    except requests.RequestException:
        return {'error': 'Network request failed; request details suppressed.'}

if __name__ == '__main__':
    queries = ['Yoga', 'Pilates', 'Physical fitness', 'Physical exercise', 'Fitness and wellness', 'Sportswear', 'Leggings', 'Athleta', 'Lululemon Athletica', 'Fabletics', 'Alo Yoga', 'Nike', 'Adidas', 'Shopping and fashion', "Women's clothing", 'Online shopping', 'Discount stores', 'Coupons', 'Bargain', 'Fashion accessories', 'Walking', 'Dance', 'Zumba', 'Shapewear', 'Spanx', 'Old Navy', 'H&M', 'Zara']
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = dict(zip(queries, pool.map(lambda q: get('search', {'type':'adinterest','q':q,'limit':15,'locale':'en_US'}), queries)))
    (OUT / 'meta-interest-search.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
    for q, body in results.items():
        print(q, json.dumps(body, ensure_ascii=True)[:2300])
