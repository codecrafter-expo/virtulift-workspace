"""Read-only, bot-labelled capture of the actual product and visible offer."""
import json
from pathlib import Path
import requests
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent
PAGE='https://celestelamour.com/products/ultrasculpt-high-rise-pocket-legging-packs'
UA='Mozilla/5.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'
ROOT.mkdir(exist_ok=True)
response=requests.get(PAGE+'.js',headers={'User-Agent':UA},timeout=60)
response.raise_for_status()
product=response.json()
(ROOT/'product-snapshot.json').write_text(json.dumps(product,ensure_ascii=False,indent=2),encoding='utf-8')
print('Product:',product['title'])
print('Images:',json.dumps(product.get('images',[])[:12]))
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,channel='chrome')
    context=browser.new_context(viewport={'width':1440,'height':1050},user_agent=UA)
    page=context.new_page()
    page.goto(PAGE,wait_until='domcontentloaded',timeout=60000)
    page.wait_for_timeout(5000)
    page.screenshot(path=str(ROOT/'landing-current.png'),full_page=False)
    (ROOT/'landing-visible.txt').write_text(page.locator('body').inner_text(),encoding='utf-8')
    print(page.locator('body').inner_text()[:14500])
    browser.close()
