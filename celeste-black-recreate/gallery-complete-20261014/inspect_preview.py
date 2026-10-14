import json
from pathlib import Path
import celeste_qa_ua
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',headless=True)
    c=b.new_context(viewport={'width':390,'height':844},user_agent=celeste_qa_ua.tag('Mozilla/5.0'))
    page=c.new_page()
    page.goto('https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95?preview_theme_id=146337497139&view=simple-bogo',wait_until='domcontentloaded')
    page.wait_for_selector('[data-sb-hero-img]')
    print(json.dumps(page.locator('[data-sb-hero-img]').evaluate('''e=>({ancestors:(()=>{let a=[];while(e){a.push([e.tagName,e.className]);e=e.parentElement;}return a})(),styles:[...document.styleSheets].map(s=>s.href),sb:document.querySelectorAll('.sb').length})'''),indent=2))
    url=page.locator('link[href*="sb-pdp.css"]').get_attribute('href')
    css=c.request.get('https:'+url if url.startswith('//') else url).text()
    (ROOT/'qa/served.css').write_text(css)
    print('override present', 'Complete color galleries' in css)
    page.screenshot(path=str(ROOT/'qa/inspect-mobile.png'),full_page=False)
    b.close()
