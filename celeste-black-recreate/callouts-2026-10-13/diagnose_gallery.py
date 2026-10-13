import json
from pathlib import Path
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
BASE = 'https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/155.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'
out = []
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome', headless=True)
    for name, suffix in [('preview', '?preview_theme_id=146337497139&view=simple-bogo'), ('regular', '')]:
        ctx = browser.new_context(viewport={'width':390,'height':844}, user_agent=UA, is_mobile=True, has_touch=True)
        page = ctx.new_page()
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(BASE + suffix, wait_until='domcontentloaded', timeout=60000)
        page.wait_for_timeout(2500)
        row = {'surface':name, 'url':page.url, 'errors':errors}
        row['theme'] = page.evaluate('window.Shopify && Shopify.theme')
        row['images'] = page.locator('.sb-gal img').evaluate_all('(els)=>els.map(e=>({src:e.currentSrc,alt:e.alt,rect:e.getBoundingClientRect().toJSON(),complete:e.complete,natural:e.naturalWidth}))')
        row['config'] = page.locator('[data-sb-pdp-config]').count()
        if row['config']:
            row['colors'] = json.loads(page.locator('[data-sb-pdp-config]').text_content())['colors']
            page.locator('[data-sb-swatch="Carbon"]').click()
            page.wait_for_timeout(1000)
        page.screenshot(path=str(ROOT/'qa'/f'diagnose-{name}-initial.png'))
        if page.locator('[data-sb-next]').count():
            page.locator('[data-sb-next]').click()
            page.wait_for_timeout(1200)
            row['after_next'] = page.locator('[data-sb-track]').evaluate('(e)=>({scroll:e.scrollLeft,width:e.clientWidth,scrollWidth:e.scrollWidth,rect:e.getBoundingClientRect().toJSON()})')
            row['after_images'] = page.locator('.sb-gal img').evaluate_all('(els)=>els.map(e=>({src:e.currentSrc,rect:e.getBoundingClientRect().toJSON(),complete:e.complete,natural:e.naturalWidth}))')
            page.screenshot(path=str(ROOT/'qa'/f'diagnose-{name}-next.png'))
        out.append(row)
        ctx.close()
    browser.close()
(ROOT/'qa/diagnosis.json').write_text(json.dumps(out,indent=2),encoding='utf-8',newline='\n')
print(json.dumps(out,indent=2))
