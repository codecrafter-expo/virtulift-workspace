"""Exercise actual gallery visibility, responsive sources and primary/free color isolation."""
import json
from pathlib import Path
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
MAPPING = json.loads((ROOT/'responsive-shopify-images.json').read_text(encoding='utf-8'))
URL = 'https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95?preview_theme_id=146337497139&view=simple-bogo'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/155.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'
results = []
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome', headless=True)
    for mode, width, height in [('mobile',390,844),('short-mobile',375,659),('desktop',1440,1050)]:
        mobile = mode != 'desktop'
        context = browser.new_context(viewport={'width':width,'height':height}, user_agent=UA, is_mobile=mobile, has_touch=mobile)
        page = context.new_page()
        errors, headers = [], []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('request', lambda r: headers.append(r.all_headers().get('user-agent','')) if r.is_navigation_request() and 'celestelamour.com' in r.url else None)
        page.goto(URL, wait_until='domcontentloaded', timeout=60000)
        page.wait_for_selector('[data-sb-mobile-source]', state='attached')
        consent = page.get_by_role('button', name='Decline', exact=True)
        try:
            consent.wait_for(state='visible', timeout=4000)
            consent.click()
        except Exception:
            pass
        assert page.evaluate('Shopify.theme.id') == 146337497139
        assert headers and all('CelesteQAbot' in h for h in headers)
        config = json.loads(page.locator('[data-sb-pdp-config]').text_content())
        assert set(c['name'] for c in config['colors']) == set(MAPPING)
        baseline = [page.locator('[data-sb-p1-now]').inner_text(),page.locator('.sb-rate__link').inner_text()]
        for color, views in MAPPING.items():
            page.locator(f'[data-sb-swatch="{color}"]').click()
            for i, expected in enumerate(views['mobile' if mobile else 'desktop']):
                page.locator('[data-sb-dot]' if mobile else '[data-sb-tab]').nth(i).click()
                page.wait_for_timeout(350)
                page.wait_for_function('''({i,url})=>{let e=document.querySelectorAll('[data-sb-gallery-index]')[i];return e.complete&&e.naturalWidth>0&&e.currentSrc===new URL(url,location.href).href;}''',arg={'i':i,'url':expected})
                page.wait_for_function('''i=>{let e=document.querySelectorAll('[data-sb-gallery-index]')[i],r=e.getBoundingClientRect(),t=e.closest('[data-sb-track]').getBoundingClientRect();return r.left>=t.left-1&&r.right<=t.right+1;}''',arg=i)
                facts = page.locator('[data-sb-gallery-index]').nth(i).evaluate('''e=>{let r=e.getBoundingClientRect(),t=e.closest('[data-sb-track]').getBoundingClientRect(); return {src:e.currentSrc,width:e.naturalWidth,height:e.naturalHeight,fit:getComputedStyle(e).objectFit,visibleWidth:Math.max(0,Math.min(r.right,t.right)-Math.max(r.left,t.left)),frameWidth:r.width,frameHeight:r.height};}''')
                assert facts['fit']=='contain'
                assert facts['visibleWidth'] >= facts['frameWidth']-2, (color,i,facts)
                assert (facts['width']==facts['height']) if mobile else (facts['height']>facts['width']), facts
                results.append({'mode':mode,'color':color,'slide':i,**facts})
            page.locator('[data-sb-dot]' if mobile else '[data-sb-tab]').nth(0).click()
            page.wait_for_function('()=>document.querySelector("[data-sb-track]").scrollLeft<=1')
            page.locator('.sb-gal').screenshot(path=str(ROOT/'qa'/f'repaired-{mode}-{color.lower().replace(" ","-")}.png'))
            assert [page.locator('[data-sb-p1-now]').inner_text(),page.locator('.sb-rate__link').inner_text()]==baseline
        # Free-pair selection must not replace the main gallery.
        page.locator('[data-sb-free-toggle]').click()
        page.locator('[data-sb-free-swatch="Carbon"]').click()
        page.wait_for_timeout(300)
        expected=MAPPING['Evening Red']['mobile' if mobile else 'desktop'][0]
        assert page.locator('[data-sb-gallery-index]').first.evaluate('e=>e.currentSrc') == expected
        # Resize across the breakpoint while retaining the current selection.
        page.set_viewport_size({'width':1440 if mobile else 390,'height':1050 if mobile else 844})
        expected=MAPPING['Evening Red']['desktop' if mobile else 'mobile'][0]
        page.wait_for_function('(url)=>document.querySelector("[data-sb-gallery-index]").currentSrc===url',arg=expected)
        assert not errors, errors
        context.close()
    browser.close()
(ROOT/'qa/responsive-results.json').write_text(json.dumps(results,indent=2),encoding='utf-8',newline='\n')
print('PASS',len(results),'visible gallery checks, square/portrait source selection, resize, color isolation, price/review stability, bot-labelled requests.')
