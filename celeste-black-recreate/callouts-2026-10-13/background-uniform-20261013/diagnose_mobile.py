import json
from pathlib import Path
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent
URL='https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95?preview_theme_id=146337497139&view=simple-bogo'
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',headless=True)
    context=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
    page=context.new_page()
    page.on('pageerror',lambda e:print('JS ERROR',str(e),flush=True))
    page.on('requestfailed',lambda r:print('FAILED',r.url,r.failure,flush=True) if 'sb-pdp' in r.url else None)
    page.goto(URL,wait_until='load',timeout=60000)
    print('scripts',page.locator('script[src]').evaluate_all("els=>els.map(e=>e.src).filter(s=>s.includes('sb-'))"),flush=True)
    print('header',page.locator('.sb-rate__link').inner_text(),flush=True)
    decline=page.get_by_role('button',name='Decline',exact=True)
    if decline.is_visible():decline.click()
    page.locator('[data-sb-swatch="Carbon"]').click()
    print('After Carbon',page.locator('[data-sb-gallery-index]').first.evaluate('e=>e.currentSrc'),flush=True)
    for i in range(4):
        page.locator('[data-sb-dot]').nth(i).click()
        page.wait_for_timeout(700)
        print(i,page.locator('[data-sb-track]').evaluate("e=>({scroll:e.scrollLeft,width:e.clientWidth,range:e.scrollWidth-e.clientWidth,dots:[...document.querySelectorAll('[data-sb-dot]')].map(d=>d.className)})"),flush=True)
    page.locator('.sb-gal').screenshot(path=str(ROOT/'qa/mobile-diagnostic.png'))
    browser.close()
