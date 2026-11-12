"""One bot-tagged request at a time; no browser, app requests or checkout."""
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
import requests

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / 'qa-sequential'
OUTPUT.mkdir(exist_ok=True)
URL = ('https://celestelamour.com/products/'
       'ultrasculpt-high-waisted-tummy-control-leggings-v10-0?preview_theme_id=147176914995')
UA = ('Mozilla/5.0 (compatible; CelesteQAbot/1.0; '
      '+https://celestelamour.com/robots.txt)')


class Scripts(HTMLParser):
    def __init__(self):
        super().__init__()
        self.current = None
        self.scripts = []

    def handle_starttag(self, tag, attrs):
        if tag == 'script':
            self.current = {'attrs': dict(attrs), 'text': ''}

    def handle_data(self, text):
        if self.current is not None:
            self.current['text'] += text

    def handle_endtag(self, tag):
        if tag == 'script' and self.current is not None:
            self.scripts.append(self.current)
            self.current = None


def main():
    result = {'passed': False, 'status': 'running', 'orderPlaced': False,
              'cartMutated': False, 'themeMutated': False, 'requests': []}
    session = requests.Session()
    session.headers.update({'User-Agent': UA, 'Accept': 'text/html'})
    session.max_redirects = 4
    try:
        print('Reading draft HTML once; timeout20s', flush=True)
        response = session.get(URL, timeout=20)
        result['requests'].append({'path': urlparse(response.url).path,
                                   'status': response.status_code, 'method': 'GET'})
        print(f'Draft HTML returned HTTP {response.status_code}', flush=True)
        if response.status_code == 429:
            result.update(status='blocked', error='First request returned HTTP429; no retry.')
            return
        response.raise_for_status()
        parser = Scripts()
        parser.feed(response.text)
        theme_match = re.search(r'Shopify\.theme\s*=\s*(\{.*?\});', response.text, re.S)
        result['theme'] = json.loads(theme_match.group(1)) if theme_match else None
        assert result['theme'] and result['theme']['id'] == 147176914995
        assert result['theme']['role'] != 'main', 'Refusing live theme'
        config_scripts = [s for s in parser.scripts if 'data-sb-cart-config' in s['attrs']]
        assert len(config_scripts) == 1
        config = json.loads(config_scripts[0]['text'])
        result['protectionConfig'] = config.get('protection')
        product_scripts = [s for s in parser.scripts if s['attrs'].get('id', '').startswith('ProductJson-')]
        variants = json.loads(product_scripts[0]['text']) if product_scripts else []
        result['productVariantCount'] = len(variants)
        result['availablePrices'] = sorted({v['price'] for v in variants if v.get('available')})
        result['availableFourPackPriceVariants'] = [
            {k: v.get(k) for k in ('id', 'title', 'available', 'price', 'option1', 'option2', 'option3')}
            for v in variants if v.get('available') and v.get('price') == 11495]
        result['packScriptSources'] = [s['attrs'].get('src') for s in parser.scripts
                                      if 'pack' in s['attrs'].get('src', '').lower()]
        result['status'] = 'config_verified'
        result['configAvailable'] = config.get('protection', {}).get('available') is True
        result['nativeCartVerification'] = 'not_run'
        print(json.dumps({k: result.get(k) for k in ('status', 'protectionConfig',
            'availablePrices', 'availableFourPackPriceVariants', 'packScriptSources')}, indent=2), flush=True)
    except Exception as error:
        result.update(status='blocked', error=str(error))
    finally:
        (OUTPUT / 'config-results.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
        session.close()
        print(f'Result saved: {OUTPUT / "config-results.json"}', flush=True)


if __name__ == '__main__':
    main()
