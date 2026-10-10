"""Read-only Foreplay research and bot-labelled storefront capture."""
import argparse
import json
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent
BASE = 'https://public.api.foreplay.co'
PAGE = 'https://celestelamour.com/products/ultrasculpt-high-rise-pocket-legging-packs'
UA = 'Mozilla/5.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'

def key():
    import os
    if os.environ.get('FOREPLAY_API_KEY'):
        return os.environ['FOREPLAY_API_KEY']
    return next(line.split('=', 1)[1].strip() for line in (ROOT / '.env').read_text().splitlines() if line.startswith('FOREPLAY_API_KEY='))

def request(path, params=None, output=None):
    r = requests.get(BASE + path, params=params, headers={'Authorization': key()}, timeout=60)
    print('Foreplay status:', r.status_code, 'remaining:', r.headers.get('X-Credits-Remaining', 'not reported'))
    data = r.json()
    if output:
        (ROOT / output).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    if r.status_code != 200:
        print(json.dumps(data)[:1600])
        return
    if path.endswith('usage'):
        def clean(obj):
            if isinstance(obj, dict):
                return {k:clean(v) for k,v in obj.items() if k not in ['user', 'email', 'api_key']}
            return obj
        print(json.dumps(clean(data), indent=2))
    else:
        ads = data.get('data', [])
        print('Response shape:', type(ads).__name__, 'count:', len(ads))
        print('Metadata:', json.dumps(data.get('metadata', {})))
        if isinstance(ads, list):
            for a in ads:
                print(json.dumps({k:a.get(k) for k in ['id','name','headline','running_duration','foreplay_url']}, ensure_ascii=False)[:650])

def landing():
    r = requests.get(PAGE, headers={'User-Agent': UA}, timeout=60)
    r.raise_for_status()
    (ROOT / 'landing-page.html').write_text(r.text, encoding='utf-8')
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(r.text, 'html.parser')
    for el in soup(['script', 'style', 'noscript']):
        el.decompose()
    text = soup.get_text('\n', strip=True)
    (ROOT / 'landing-page.txt').write_text(text, encoding='utf-8')
    print('Landing page:', r.status_code, 'text length:', len(text))
    print(text[-24000:])

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['usage','landing','search'])
    p.add_argument('--query', default='leggings')
    p.add_argument('--limit', type=int, default=30)
    p.add_argument('--cursor')
    p.add_argument('--start-date')
    p.add_argument('--platform')
    p.add_argument('--order', default='longest_running')
    p.add_argument('--output', default='foreplay-search-01.json')
    args = p.parse_args()
    if args.mode == 'usage':
        request('/api/usage')
    elif args.mode == 'landing':
        landing()
    else:
        params = {'query':args.query,'display_format':'image','order':args.order,'running_duration_min_days':60,'languages':'English','limit':args.limit}
        if args.start_date:
            params['start_date'] = args.start_date
        if args.platform:
            params['publisher_platform'] = args.platform
        if args.cursor:
            params['cursor'] = args.cursor
        request('/api/discovery/ads', params, args.output)
