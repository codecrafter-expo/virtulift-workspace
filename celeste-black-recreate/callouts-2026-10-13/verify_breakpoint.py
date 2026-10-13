"""Independent browser audit at the exact mobile/desktop source breakpoint."""
import json
from pathlib import Path
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
URL = 'https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95?preview_theme_id=146337497139&view=simple-bogo'
mapping = json.loads((ROOT/'responsive-shopify-images.json').read_text(encoding='utf-8'))
checks = []
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome', headless=True)
    context = browser.new_context(viewport={'width':989,'height':1000},user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/155.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)')
    page = context.new_page()
    headers = []
    page.on('request', lambda r: headers.append(r.all_headers().get('user-agent','')) if r.is_navigation_request() and 'celestelamour.com' in r.url else None)
    page.goto(URL, wait_until='domcontentloaded', timeout=60000)
    page.wait_for_selector('[data-sb-mobile-source]', state='attached')
    assert page.evaluate('Shopify.theme.id') == 146337497139
    assert headers and all('CelesteQAbot' in h for h in headers)
    consent = page.get_by_role('button',name='Decline',exact=True)
    try:
        consent.wait_for(state='visible',timeout=4000)
        consent.click()
    except Exception:
        pass
    baseline = [page.locator('[data-sb-p1-now]').inner_text(),page.locator('.sb-rate__link').inner_text()]
    for width in [989,990]:
        mode = 'mobile' if width == 989 else 'desktop'
        page.set_viewport_size({'width':width,'height':1100})
        for color,views in mapping.items():
            page.locator(f'[data-sb-swatch="{color}"]').click()
            for i,url in enumerate(views[mode]):
                page.locator('[data-sb-dot]' if mode=='mobile' else '[data-sb-tab]').nth(i).click()
                page.wait_for_function('''({i,url})=>{const e=document.querySelectorAll('[data-sb-gallery-index]')[i];return e.complete&&e.naturalWidth>0&&e.currentSrc===new URL(url,location.href).href}''',arg={'i':i,'url':url})
                facts=page.locator('[data-sb-gallery-index]').nth(i).evaluate('''e=>({src:e.currentSrc,width:e.naturalWidth,height:e.naturalHeight,fit:getComputedStyle(e).objectFit})''')
                assert facts['fit']=='contain',facts
                assert (facts['width']==facts['height']) if mode=='mobile' else (facts['height']>facts['width']),facts
                checks.append({'viewport':width,'mode':mode,'color':color,'slide':i,**facts})
            assert [page.locator('[data-sb-p1-now]').inner_text(),page.locator('.sb-rate__link').inner_text()]==baseline
    # A narrow phone screenshot of the first and last callouts checks visual framing.
    page.set_viewport_size({'width':390,'height':844})
    for color in ['Black','Grass Grey Green','Evening Red']:
        page.locator(f'[data-sb-swatch="{color}"]').click()
        for i in [0,3]:
            page.locator('[data-sb-dot]').nth(i).click()
            page.wait_for_timeout(500)
            page.locator('.sb-gal').screenshot(path=str(ROOT/'qa'/f'independent-{color.lower().replace(" ","-")}-{i}.png'))
    browser.close()
(ROOT/'qa/independent-breakpoint-results.json').write_text(json.dumps({'botLabelVerified':True,'checks':checks},indent=2)+'\n',encoding='utf-8',newline='\n')
print('PASS:',len(checks),'source and dimension checks at 989/990px; bot label, price and review stability verified.')
