from pathlib import Path
import json
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'qa';OUT.mkdir(exist_ok=True)
access=json.loads((ROOT/'access.private.json').read_text())
with sync_playwright() as p:
    browser=p.chromium.launch(channel='msedge')
    context=browser.new_context(viewport={'width':390,'height':844},user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)')
    page=context.new_page();errors=[];cart_posts=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:cart_posts.append(r.url) if r.method=='POST' and '/cart/add' in r.url else None)
    from urllib.parse import urlparse
    response=page.goto('https://celestelamour.com/products_preview?'+urlparse(access['previewUrl']).query,wait_until='domcontentloaded',timeout=90000)
    page.wait_for_timeout(5000)
    close=page.locator('[data-clc-close]:visible')
    if close.count():close.first.click(force=True)
    decline=page.get_by_role('button',name='Decline',exact=True)
    if decline.count() and decline.is_visible():decline.click(force=True)
    page.wait_for_timeout(500)
    # Suppress existing overlays only in the QA browser, never in theme source.
    page.add_style_tag(content='#clc-capture,#shopify-pc__banner,iframe#preview-bar-iframe{display:none!important}html,body{overflow:auto!important;position:static!important}')
    (OUT/'preview.html').write_text(page.content(),encoding='utf-8')
    (OUT/'preview.txt').write_text(page.locator('body').inner_text(),encoding='utf-8')
    page.screenshot(path=str(OUT/'preview-top.png'),full_page=False)
    print(json.dumps({'http':response.status,'title':page.title(),'v7':page.locator('[data-v7-offers]').count(),'errors':errors[:8]}))
    if page.locator('[data-v7-offers]').count():
        results=[]
        rendered=page.locator('script[id^="ProductJson-"]').first.text_content()
        assert set(v['id'] for v in json.loads(rendered))==set(json.loads((ROOT/'qa-expectations.json').read_text())['variantIds'])
        for width in [320,390,768,1440]:
            page.set_viewport_size({'width':width,'height':1000})
            for n in [1,2,3]:
                page.locator(f'[data-v7-tier="{n}"]').click(force=True)
                assert page.locator('[data-v7-group]:visible').count()==n*2
                assert page.locator('.v7-gift.is-locked').count()==3-n
                assert page.locator('[data-v7-price]').inner_text()==['$109.99','$159','$189'][n-1]
                rects=page.locator('.v7-tier-top').evaluate_all('(els)=>els.map(e=>({copy:e.querySelector(".v7-copy").getBoundingClientRect().right,price:e.querySelector(".v7-price").getBoundingClientRect().left,art:e.querySelector(".v7-products").getBoundingClientRect().right,text:e.querySelector(".v7-copy").getBoundingClientRect().left}))')
                assert all(r['copy']<=r['price']+1 and r['art']<=r['text']+1 for r in rects),rects
                assert page.locator('.v7-gift').evaluate_all('(els)=>Math.max(...els.map(e=>e.getBoundingClientRect().top))-Math.min(...els.map(e=>e.getBoundingClientRect().top))<1')
                for role in ['paid','free','paid2','free2','paid3','free3'][:n*2]:
                    sw=page.locator(f'[data-clx-card="{role}"][data-clx-colour="Evening Red"]')
                    sw.focus();sw.press('Enter')
                    page.wait_for_timeout(100)
                    assert page.locator(f'[data-clx-picked="{role}"]').inner_text()=='Evening Red',{'width':width,'tier':n,'role':role,'label':page.locator(f'[data-clx-picked="{role}"]').inner_text()}
                    assert page.locator(f'[data-clx-strip="{role}"] img').count()>=6
                results.append({'width':width,'tier':n,'pairs':n*2,'aligned':True})
            page.locator('[data-v7-offers]').evaluate('(e)=>e.scrollIntoView({block:"start"})')
            page.wait_for_timeout(200)
            page.screenshot(path=str(OUT/f'offers-{width}.png'))
            page.locator('[data-clx-pair]').evaluate('(e)=>e.scrollIntoView({block:"start"})')
            page.wait_for_timeout(200)
            page.screenshot(path=str(OUT/f'pairs-{width}.png'))
        page.set_viewport_size({'width':390,'height':1000})
        page.locator('[data-v7-tier="2"]').click(force=True)
        for colour in ['Black','Hot Fudge','Carbon','Volcanic Ash','Evening Red','Grass Grey Green']:
            sw=page.locator(f'[data-clx-card="free2"][data-clx-colour="{colour}"]');sw.focus();sw.press('Enter')
            assert page.locator('[data-clx-picked="free2"]').inner_text()==colour
        page.locator('.clx-v7 .pdp-option-selector[data-option-position="3"][data-option-value="S"]').first.click(force=True)
        page.locator('[data-clx-atc]').click(force=True)
        assert page.locator('.v7-review').is_visible()
        assert 'Offer total: $159' in page.locator('.v7-review').inner_text()
        assert not cart_posts,cart_posts
        page.locator('.v7-close').click()
        page.locator('[data-v7-offers]').evaluate('(e)=>{window.scrollTo(0,e.getBoundingClientRect().top+window.scrollY-80)}')
        page.wait_for_timeout(300)
        page.screenshot(path=str(OUT/'approved-mobile.png'))
        assert not errors,errors
        (OUT/'checks.json').write_text(json.dumps({'results':results,'page_errors':errors,'all_six_colours':True,'only_v7_variant_ids':True,'cart_writes':len(cart_posts),'draft_review_total':'$159'},indent=2))
        print('PASS: 2/4/6 pair selection, six colours, galleries, locked gifts and offer alignment at all four widths.')
    browser.close()
