"""Bot-labelled preview QA of all slides and picker/resize isolation."""
import json, sys, time
from pathlib import Path
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent
QA=ROOT/'qa'; QA.mkdir(exist_ok=True)
URL='https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95?preview_theme_id=146337497139&view=simple-bogo'
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/155.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'
width_arg=next((a.split('=',1)[1] for a in sys.argv if a.startswith('--widths=')),None)
widths=[int(w) for w in width_arg.split(',')] if width_arg else [375,390,989,990,1440]
results=json.loads((QA/'responsive-results.json').read_text()) if width_arg and (QA/'responsive-results.json').exists() else []
results=[r for r in results if r['viewport'] not in widths]

def baseline(page):
    return {'price':page.locator('[data-sb-p1-now]').inner_text(),'reviews':page.locator('.sb-rate__link').inner_text(),'rating':page.locator('.sb-rate__n').inner_text()}

def settle(page,i):
    page.wait_for_function('''i=>{const t=document.querySelector('[data-sb-track]'),s=t.children[i],a=s.getBoundingClientRect(),b=t.getBoundingClientRect();return Math.abs(a.left-b.left)<2&&Math.abs(a.width-b.width)<2}''',arg=i)

with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',headless=True)
    if '--baseline' in sys.argv:
        ctx=browser.new_context(viewport={'width':390,'height':844},user_agent=UA)
        page=ctx.new_page();page.goto(URL,wait_until='domcontentloaded',timeout=60000)
        page.wait_for_selector('[data-sb-p1-now]')
        (QA/'baseline.json').write_text(json.dumps(baseline(page),indent=2))
        print('Saved pre-change price/review baseline:',baseline(page));browser.close();sys.exit()
    mapping=json.loads((ROOT/'gallery-manifest.json').read_text())
    expected_baseline=json.loads((QA/'baseline.json').read_text())
    for width,height in [(375,659),(390,844),(989,1100),(990,1100),(1440,1050)]:
        if width not in widths:continue
        mobile=width<990;layout='mobile' if mobile else 'desktop'
        ctx=browser.new_context(viewport={'width':width,'height':height},user_agent=UA,is_mobile=mobile,has_touch=mobile)
        page=ctx.new_page();errors=[];headers=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:headers.append(r.all_headers().get('user-agent','')) if r.is_navigation_request() and 'celestelamour.com' in r.url else None)
        page.goto(URL,wait_until='domcontentloaded',timeout=60000)
        # Shopify's admin preview bar is not part of the storefront and can
        # intercept clicks on the cookie banner at intermediate widths.
        page.evaluate("""()=>{const style=document.createElement('style');style.textContent='#PBarNextFrameWrapper, #preview-bar-iframe { display: none !important; }';document.head.append(style);} """)
        page.wait_for_selector('[data-sb-gallery-index="10"]',state='attached')
        consent=page.get_by_role('button',name='Decline',exact=True)
        try: consent.wait_for(state='visible',timeout=3500);consent.click()
        except Exception: pass
        assert page.evaluate('Shopify.theme.id')==146337497139
        assert headers and all('CelesteQAbot' in h for h in headers)
        assert page.locator('[data-sb-stamp]').count()==0
        assert baseline(page)==expected_baseline,(baseline(page),expected_baseline)
        assert page.locator('[data-sb-free-block]').is_visible()
        assert page.locator('[data-sb-free-toggle]').get_attribute('aria-expanded')=='true'
        assert page.locator('[data-sb-swatch]:visible').count()==6
        assert page.locator('[data-sb-free-swatch]:visible').count()==6
        cta=page.locator('[data-sb-atc]').inner_text()
        assert chr(0xb7) in cta and chr(0xc2) not in cta,cta
        text='\n'.join(page.locator('.sb-page').all_inner_texts())
        assert not any(ch in text for ch in [chr(0xc2),chr(0xc3),chr(0xe2)]),'Mojibake remains in visible page copy'
        if width in [390,1440]:page.locator('.sb-buy').screenshot(path=str(QA/f'{width}-default-pickers.png'))
        config=json.loads(page.locator('[data-sb-pdp-config]').text_content())
        assert {c['name'] for c in config['colors']}==set(mapping)
        for color,g in mapping.items():
            page.locator(f'[data-sb-swatch="{color}"]').click()
            settle(page,0)
            assert page.locator('[data-sb-gallery-index]').count()==len(g[layout])
            assert page.locator('[data-sb-dot]').count()==len(g[layout])
            assert page.locator('[data-sb-tab]').count()==len(g[layout])
            assert len(set(g[layout]))==len(g[layout])
            for i,url in enumerate(g[layout]):
                if consent.is_visible():consent.click()
                page.locator('[data-sb-dot]' if mobile else '[data-sb-tab]').nth(i).click()
                settle(page,i)
                page.wait_for_function('''({i,url})=>{const e=document.querySelectorAll('[data-sb-gallery-index]')[i];return e.complete&&e.naturalWidth>0&&e.currentSrc===url;}''',arg={'i':i,'url':url})
                facts=page.locator('[data-sb-gallery-index]').nth(i).evaluate('''e=>{const r=e.getBoundingClientRect(),t=e.closest('[data-sb-track]').getBoundingClientRect();return {src:e.currentSrc,naturalWidth:e.naturalWidth,naturalHeight:e.naturalHeight,fit:getComputedStyle(e).objectFit,position:getComputedStyle(e).objectPosition,width:r.width,height:r.height,frameWidth:t.width,frameHeight:t.height,visibleWidth:Math.max(0,Math.min(r.right,t.right)-Math.max(r.left,t.left)),alt:e.alt};}''')
                assert facts['fit']=='contain' and facts['position']=='50% 50%',facts
                assert facts['visibleWidth']>=facts['width']-2,facts
                assert abs(facts['width']-facts['frameWidth'])<2,facts
                assert (facts['naturalWidth']==facts['naturalHeight']) if mobile else (facts['naturalHeight']>facts['naturalWidth']),facts
                if mobile:assert abs(facts['frameWidth']-facts['frameHeight'])<2,facts
                if i==1:assert 'slimming-look' in facts['src'] and 'A Slimming Look' in facts['alt']
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                if width in [390,1440] and i in [0,1,len(g[layout])-1]:
                    page.locator('.sb-gal').screenshot(path=str(QA/f'{width}-{color.lower().replace(" ","-")}-{i+1}.png'))
                results.append({'viewport':width,'color':color,'slide':i+1,**facts})
                (QA/'responsive-results.json').write_text(json.dumps(results,indent=2))
            # Same-color painting on size changes must retain the last slide.
            size=page.locator('[data-sb-size]')
            options=size.locator('option').evaluate_all('(els)=>els.filter(e=>!e.disabled&&e.value).map(e=>e.value)')
            if options:size.select_option(options[0]);settle(page,len(g[layout])-1)
            assert baseline(page)==expected_baseline
            print('PASS',width,color,len(g[layout]),'slides',flush=True)
        color=list(mapping)[-1];index=len(mapping[color][layout])-1
        page.locator('[data-sb-free-swatch="Carbon"]').click();settle(page,index)
        assert page.locator('[data-sb-gallery-index]').nth(index).evaluate('e=>e.currentSrc')==mapping[color][layout][index]
        # Crossing the media-query breakpoint preserves both color and slide.
        page.set_viewport_size({'width':1440 if mobile else 390,'height':1050 if mobile else 844})
        other='desktop' if mobile else 'mobile';settle(page,index)
        page.wait_for_function('''({i,url})=>document.querySelectorAll('[data-sb-gallery-index]')[i].currentSrc===url''',arg={'i':index,'url':mapping[color][other][index]})
        page.locator('[data-sb-swatch="Black"]').click();settle(page,0)
        assert page.locator('[data-sb-free-swatch="Carbon"]').get_attribute('aria-pressed')=='true'
        page.locator('[data-sb-free-toggle]').click()
        assert page.locator('[data-sb-free-block]').is_hidden()
        assert page.locator('[data-sb-free-toggle]').get_attribute('aria-expanded')=='false'
        page.locator('[data-sb-swatch="Hot Fudge"]').click();settle(page,0)
        assert page.locator('[data-sb-free-name]').first.inner_text()=='Hot Fudge'
        page.locator('[data-sb-free-toggle]').click()
        assert page.locator('[data-sb-free-block]').is_visible()
        assert not errors,errors
        (QA/f'context-{width}.json').write_text(json.dumps({'pageErrors':errors,'storeNavigationUserAgents':headers,'baseline':baseline(page),'resizeIndex':index,'freePairIsolation':True,'colorReset':True,'bothColorRowsVisibleByDefault':True,'sameColorToggle':True,'encodingClean':True,'buttonText':cta},indent=2))
        ctx.unroute_all(behavior='ignoreErrors')
        ctx.close()
    browser.close()
assert len(results)==310 and {r['viewport'] for r in results}=={375,390,989,990,1440}
(QA/'summary.json').write_text(json.dumps({'status':'PASS','slideChecks':len(results),'widths':[375,390,989,990,1440],'colors':list(mapping),'botLabel':'CelesteQAbot','themeId':146337497139,'published':False,'testOnlyStyle':'Shopify editor preview-bar overlay hidden'},indent=2))
print('PASS',len(results),'slide checks plus picker/resize/no-stamp/price/review checks',flush=True)
