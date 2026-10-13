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
    for mode, width, height in [('mobile',390,844),('short-mobile',375,659),('desktop',1440,1050),('edge-mobile',989,1100),('edge-desktop',990,1100)]:
        mobile = width < 990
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
        assert page.locator('[data-sb-dot]').evaluate_all('(els)=>els.map(e=>e.ariaLabel)') == ['The legging','Pockets','Flat tummy','Fit']
        assert page.locator('.sb-gal__stage > [data-sb-stamp]').count() == 1
        assert page.locator('[data-sb-track] [data-sb-stamp]').count() == 0
        assert page.locator('[data-sb-stamp]').is_visible()
        fixed = None
        baseline = [page.locator('[data-sb-p1-now]').inner_text(),page.locator('.sb-rate__link').inner_text()]
        for color, views in MAPPING.items():
            page.locator(f'[data-sb-swatch="{color}"]').click()
            for i, expected in enumerate(views['mobile' if mobile else 'desktop']):
                if consent.is_visible():
                    consent.click()
                page.locator('[data-sb-dot]' if mobile else '[data-sb-tab]').nth(i).click()
                page.wait_for_timeout(350)
                page.wait_for_function('''({i,url})=>{let e=document.querySelectorAll('[data-sb-gallery-index]')[i];return e.complete&&e.naturalWidth>0&&e.currentSrc===new URL(url,location.href).href;}''',arg={'i':i,'url':expected})
                try:
                    page.wait_for_function('''i=>{let e=document.querySelectorAll('[data-sb-gallery-index]')[i],r=e.getBoundingClientRect(),t=e.closest('[data-sb-track]').getBoundingClientRect();return r.left>=t.left-1&&r.right<=t.right+1;}''',arg=i,timeout=10000)
                except Exception:
                    facts=page.locator('[data-sb-track]').evaluate('''e=>({scroll:e.scrollLeft,width:e.clientWidth,scrollWidth:e.scrollWidth,rect:e.getBoundingClientRect().toJSON(),slides:[...e.children].map(s=>({rect:s.getBoundingClientRect().toJSON(),image:s.querySelector('img').getBoundingClientRect().toJSON()}))})''')
                    print('VISIBILITY FAILURE',mode,color,i,json.dumps(facts),flush=True)
                    page.screenshot(path=str(ROOT/'qa/failure.png'),full_page=True)
                    raise
                facts = page.locator('[data-sb-gallery-index]').nth(i).evaluate('''e=>{let r=e.getBoundingClientRect(),t=e.closest('[data-sb-track]').getBoundingClientRect(); return {src:e.currentSrc,width:e.naturalWidth,height:e.naturalHeight,fit:getComputedStyle(e).objectFit,visibleWidth:Math.max(0,Math.min(r.right,t.right)-Math.max(r.left,t.left)),frameWidth:r.width,frameHeight:r.height};}''')
                assert facts['fit']=='contain'
                assert facts['visibleWidth'] >= facts['frameWidth']-2, (color,i,facts)
                assert (facts['width']==facts['height']) if mobile else (facts['height']>facts['width']), facts
                stamp = page.locator('[data-sb-stamp]').evaluate('''e=>{let r=e.getBoundingClientRect(),s=e.closest('.sb-gal__stage').getBoundingClientRect(),t=document.querySelector('[data-sb-track]').getBoundingClientRect();return {x:r.left-s.left,y:r.top-s.top,width:r.width,height:r.height,clear:r.bottom<=t.top,background:getComputedStyle(e.closest('.sb-gal__stage')).backgroundColor,text:e.innerText.replace(/\\s+/g,' ').trim()};}''')
                assert stamp['clear'], (color,i,stamp)
                assert stamp['background']=='rgb(216, 223, 227)', stamp
                assert stamp['text']=='BUY 1 GET 1 FREE', stamp
                if fixed is None: fixed=stamp
                assert all(abs(stamp[k]-fixed[k])<1 for k in ['x','y','width','height']), (fixed,stamp)
                if i==1: assert 'slimming-look' in facts['src'], facts
                assert ['hero','slimming-look','shape-support','no-roll-no-slip'][i] in facts['src']
                facts['stamp']=stamp
                if i in (1,3):
                    page.locator('.sb-gal').screenshot(path=str(ROOT/'qa'/f'uniform-{mode}-{color.lower().replace(" ","-")}-slide-{i+1}.png'))
                results.append({'mode':mode,'color':color,'slide':i,**facts})
            page.locator('[data-sb-dot]' if mobile else '[data-sb-tab]').nth(0).click()
            page.wait_for_function('()=>document.querySelector("[data-sb-track]").scrollLeft<=1')
            page.locator('.sb-gal').screenshot(path=str(ROOT/'qa'/f'repaired-{mode}-{color.lower().replace(" ","-")}.png'))
            assert [page.locator('[data-sb-p1-now]').inner_text(),page.locator('.sb-rate__link').inner_text()]==baseline
            print('PASS',mode,color,'four slides and fixed stamp',flush=True)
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
print('PASS',len(results),'gallery checks: source selection, order, fixed unobstructed stamp, common background, resize, color isolation, price/reviews, bot requests.')
