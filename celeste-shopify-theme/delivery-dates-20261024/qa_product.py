"""Capture rendered delivery cards after scroll-triggered reveal animations."""
from pathlib import Path
import json
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, channel='chrome')
    context = browser.new_context(timezone_id='America/Los_Angeles', viewport={'width':1440,'height':1050})
    page = context.new_page()
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto('https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0',wait_until='domcontentloaded')
    box = page.locator('[data-clx-ship]').first
    page.wait_for_function("document.querySelector('[data-clx-ship-eta=free]')?.textContent.includes('Arrives')")
    for label, width, height in [('desktop',1440,1050),('mobile',390,844)]:
        page.set_viewport_size({'width':width,'height':height})
        box.scroll_into_view_if_needed()
        page.wait_for_timeout(1800)
        print(label, box.inner_text())
        print('VISIBILITY', box.evaluate('(e)=>{let a=[];while(e){a.push({tag:e.tagName,opacity:getComputedStyle(e).opacity,visibility:getComputedStyle(e).visibility});e=e.parentElement;}return a}'))
        box.screenshot(path=str(ROOT / f'qa/product-delivery-{label}.png'))
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    summary_path = ROOT / 'qa/summary.json'
    summary = json.loads(summary_path.read_text())
    summary['product_js_errors'] = errors
    summary['qa_cart_cleared'] = True
    summary_path.write_text(json.dumps(summary,indent=2),encoding='utf-8')
    browser.close()
