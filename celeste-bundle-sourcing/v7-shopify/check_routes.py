from pathlib import Path
import json
from urllib.parse import urlparse
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parent
a=json.loads((R/'access.private.json').read_text())
urls=[
 'https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0?view=square-hero-v7&preview_theme_id=147038044211',
 'https://celestelamour.com/products_preview?'+urlparse(a['previewUrl']).query,
]
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge');c=b.new_context(viewport={'width':390,'height':844});page=c.new_page()
 for i,url in enumerate(urls):
  try:
   r=page.goto(url,wait_until='domcontentloaded',timeout=60000);page.wait_for_timeout(4000)
   print(json.dumps({'route':i,'http':r.status,'theme':page.evaluate('window.Shopify?.theme'),'v7':page.locator('[data-v7-offers]').count()}),flush=True)
   (R/'qa'/f'route-{i}.html').write_text(page.content(),encoding='utf-8')
   if page.locator('[data-v7-offers]').count():
    page.locator('[data-v7-offers]').scroll_into_view_if_needed();page.screenshot(path=str(R/'qa'/f'route-{i}.png'))
  except Exception as e:print(type(e).__name__,str(e)[:100],flush=True)
 b.close()
