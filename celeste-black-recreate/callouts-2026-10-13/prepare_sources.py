"""Extract the six preview colors and download exact callout/color references."""
import json
from pathlib import Path
from urllib.request import Request, urlopen
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
UA = 'Mozilla/5.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'
soup = BeautifulSoup((ROOT / 'sources/preview.html').read_text(encoding='utf-8'), 'html.parser')
config = json.loads(soup.find('script', attrs={'data-sb-pdp-config': True}).get_text())
items = []
for color in config['colors']:
    items.append({'color': color['name'], 'role': 'color-reference', 'url': color['image'], 'file': 'sources/' + color['name'].lower().replace(' ', '-') + '-reference.png'})
for i, img in enumerate(soup.select('.sb-gal img')):
    if i:
        items.append({'color': 'Black', 'role': 'callout-' + str(i), 'url': img['src'], 'file': 'sources/black-callout-' + str(i) + '.png'})
if len(items) != 9:
    raise RuntimeError(f'Expected six references and three callouts, found {len(items)}')
for item in items:
    url = 'https:' + item['url'] if item['url'].startswith('//') else item['url']
    url = url.split('&width=')[0]
    item['url'] = url
    path = ROOT / item['file']
    if not path.exists():
        with urlopen(Request(url, headers={'User-Agent': UA}), timeout=45) as response:
            path.write_bytes(response.read())
    print(item['file'])
(ROOT / 'source-manifest.json').write_text(json.dumps(items, indent=2), encoding='utf-8', newline='\n')
