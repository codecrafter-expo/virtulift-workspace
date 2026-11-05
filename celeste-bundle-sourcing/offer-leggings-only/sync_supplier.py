from pathlib import Path
import re,json,urllib.request
from playwright.sync_api import sync_playwright
out=Path('celeste-bundle-sourcing/offer-leggings-only')
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge');pg=b.new_page()
 pg.goto('https://www.amazon.com/dp/B0CKZ4ZWYG',wait_until='domcontentloaded');r=pg.content()
 m=re.search(r'"dimensionValuesDisplayData"\s*:\s*',r);variants=json.JSONDecoder().raw_decode(r[m.end():])[0]
 colors=['Black','Grey','Brown','Red','Army Green','Heather Grey']; variants={k:v for k,v in variants.items() if v[2] in colors}
 images={}
 for color in colors:
  images[color]={}
  for length in ['Full Length','Capri']:
   candidates=[k for k,v in variants.items() if v[0]==length and v[2]==color]
   if not candidates:continue
   asin=candidates[0];pg.goto('https://www.amazon.com/dp/'+asin,wait_until='domcontentloaded');html=pg.content()
   urls=re.findall(r'"hiRes":"([^"]+)"',html)
   if not urls:raise RuntimeError('No photos '+asin)
   url=urls[0];name='supplier-'+color.lower().replace(' ','-')+'-'+length.lower().replace(' ','-')+'.jpg'
   data=urllib.request.urlopen(url,timeout=30).read();(out/'assets'/name).write_bytes(data)
   images[color][length]={'asin':asin,'url':url,'file':'assets/'+name}
   print(color,length,asin,len(data))
 b.close()
manifest={'source':'https://www.amazon.com/dp/B0CKZ4ZWYG','checked':'2026-11-05','note':'Listed catalog combinations; not live inventory or destination-specific delivery confirmation.','variants':variants,'images':images}
(out/'supplier-catalog.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
(out/'supplier-catalog.js').write_text('const supplierCatalog='+json.dumps(manifest)+';',encoding='utf-8')
