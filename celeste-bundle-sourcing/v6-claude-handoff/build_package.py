from pathlib import Path
import urllib.request, urllib.parse, json,re,concurrent.futures,hashlib,shutil
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'package'; OUT.mkdir(exist_ok=True)
UA='Mozilla/5.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'
url='https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0'
def fetch(u):
 return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=60).read()
src=OUT/'source-v3';src.mkdir(exist_ok=True)
product=json.loads(fetch(url+'.js'));html=fetch(url).decode('utf-8')
(src/'product-public.json').write_text(json.dumps(product,indent=2),encoding='utf-8')
(src/'storefront.html').write_text(html,encoding='utf-8')
print('Template hints:',re.findall(r'.{0,70}(?:template_suffix|templateSuffix|product\.ultrasculpt|template--).{0,100}',html)[:10])
assets=[]
for u in product['images']: assets.append(('product-media',urllib.parse.urljoin(url,u)))
from html import unescape
for raw in re.findall(r'(?:src|href)=[\"\']([^\"\']+)[\"\']',html):
 u=urllib.parse.urljoin(url,unescape(raw));host=urllib.parse.urlparse(u).hostname or ''
 if host in ['celestelamour.com','cdn.shopify.com'] and re.search(r'\.(?:css|js|woff2?)(?:\?|$)',u) and ('/assets/' in u or '/fonts/' in u):assets.append(('theme-public-assets',u))
assets=list(dict.fromkeys(assets))
def download(item):
 kind,u=item;name=hashlib.sha256(u.encode()).hexdigest()[:10]+'-'+urllib.parse.unquote(urllib.parse.urlparse(u).path.split('/')[-1]);dest=src/kind/name;dest.parent.mkdir(exist_ok=True)
 try:
  data=fetch(u);dest.write_bytes(data);return {'url':u,'path':str(dest.relative_to(OUT)).replace('\\','/'),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
 except Exception as e:return {'url':u,'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool: manifest=list(pool.map(download,assets))
(src/'download-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
icons=src/'inline-icons';icons.mkdir(exist_ok=True)
svgs=list(dict.fromkeys(re.findall(r'<svg\b.*?</svg>',html,re.S)))
for i,s in enumerate(svgs): (icons/f'icon-{i+1:03}.svg').write_text(s,encoding='utf-8')
# The local mockup is the approved offer-module reference, not a replacement for the live V3 intro/gallery.
mock=ROOT.parent/'offer-mockup-v2';dst=OUT/'offer-reference';dst.mkdir(exist_ok=True)
for n in ['index.html','app.js','style.css','CURRENT-OFFER-ECONOMICS.md','GIFT-GROUP-PROMPTS.md','aligned-offers-mobile.png']:
 shutil.copy2(mock/n,dst/n)
(dst/'assets').mkdir(exist_ok=True)
for n in ['black.png','carbon.png','hot-fudge.png','evening-red.png','grass-grey-green.png','volcanic-ash.png','leggings-model-cutout.png','free-gifts-duo.png','free-gifts-trio.png','gift-shorts.png','gift-flare.png']:
 shutil.copy2(mock/'assets'/n,dst/'assets'/n)
# Standalone copies of inline preview icons, with originals retained in index.html.
mi=dst/'icons';mi.mkdir(exist_ok=True)
for i,s in enumerate(re.findall(r'<svg\b.*?</svg>',(mock/'index.html').read_text(encoding='utf-8'),re.S)):(mi/f'preview-icon-{i+1:02}.svg').write_text(s,encoding='utf-8')
refs=OUT/'preserve-references';refs.mkdir(exist_ok=True)
for name,uid in [('01-intro-copy-desktop','7b0460f1-900f-4329-a1ed-0b633afa00ab'),('02-header-gallery-mobile','95d43124-8477-4fdd-9958-f6027e3d9ee7'),('03-intro-benefits-mobile','14dbf7b2-a56e-4cb3-bece-12e34b55d9d8')]:
 shutil.copy2(Path('C:/Users/keita/AppData/Local/Temp')/f'codex-clipboard-{uid}.png',refs/(name+'.png'))
print(json.dumps({'product_title':product['title'],'variants':len(product['variants']),'downloaded':sum('path'in x for x in manifest),'failed':[x for x in manifest if 'error'in x],'inline_svg_count':len(svgs)},indent=2))
