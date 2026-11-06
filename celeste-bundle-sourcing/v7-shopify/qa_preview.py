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
    page.add_style_tag(content='#clc-capture,#shopify-pc__banner,iframe#preview-bar-iframe{display:none!important}')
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
                assert page.locator('.v7-gift').count()==4
                assert page.locator('.v7-gift').first.get_attribute('class')=='v7-gift v7-shipping'
                assert page.locator('.v7-shipping .v7-lock').count()==0
                assert page.locator('.v7-shipping .v7-gift-value').inner_text()=='$0.00'
                assert page.locator('.v7-gift:not(.v7-shipping) .v7-gift-value').all_text_contents()==['$64.95']*3
                assert page.locator('.v7-tier.is-selected').evaluate('(e)=>getComputedStyle(e).borderTopColor')=='rgb(36, 67, 23)'
                assert page.locator('.v7-tier.is-selected').evaluate('(e)=>getComputedStyle(e).backgroundColor')=='rgb(240, 244, 237)'
                assert page.locator('.v7-shipping-icon').evaluate('(e)=>getComputedStyle(e).color')=='rgb(36, 67, 23)'
                assert page.locator('[data-v7-price]').inner_text()==['$64.95','$119.95','$169.95'][n-1]
                rects=page.locator('.v7-tier-top').evaluate_all('(els)=>els.map(e=>({copy:e.querySelector(".v7-copy").getBoundingClientRect().right,price:e.querySelector(".v7-price").getBoundingClientRect().left,art:e.querySelector(".v7-products").getBoundingClientRect().right,text:e.querySelector(".v7-copy").getBoundingClientRect().left}))')
                assert all(r['copy']<=r['price']+1 and r['art']<=r['text']+1 for r in rects),rects
                assert page.locator('.v7-gift').evaluate_all('(els)=>Math.max(...els.map(e=>e.getBoundingClientRect().top))-Math.min(...els.map(e=>e.getBoundingClientRect().top))<1')
                assert page.locator('.v7-gift-grid').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
                assert page.locator('.v7-gift.is-locked .v7-gift-content').evaluate_all('(els)=>els.every(e=>getComputedStyle(e).filter==="blur(6px)")')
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
        gallery_checks=[]
        for width,height in [(1024,768),(1440,900),(1920,1080)]:
            page.set_viewport_size({'width':width,'height':height})
            page.locator('[data-v7-tier="3"]').click(force=True)
            assert page.locator('.v7-desktop-gallery').count()==0
            assert page.locator('.pdp-image-grid').evaluate('(g)=>getComputedStyle(g).gridTemplateColumns.split(" ").length')==2
            for target in ['[data-v7-offers]','[data-clx-pair]','.pdp-size-btn','[data-clx-atc]']:
                loc=page.locator('.clx-v7 '+target).first
                loc.evaluate('(e)=>window.scrollTo(0,e.getBoundingClientRect().top+window.scrollY-150)')
                page.wait_for_timeout(300)
                visible=page.locator('.pdp-image-grid .pdp-media-item.is-visible').evaluate_all('(els)=>els.map(e=>e.getBoundingClientRect()).filter(r=>r.bottom>150&&r.top<innerHeight-30).length')
                assert visible>0,{'width':width,'target':target}
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                gallery_checks.append({'width':width,'target':target,'original_two_column_grid':True,'visible_images':visible})
            page.screenshot(path=str(OUT/f'sticky-gallery-{width}.png'))
        expected=json.loads((ROOT/'native-gallery.json').read_text())
        mapping={r['alt']:r['url'].split('?')[0] for r in expected}
        actual=page.locator('.pdp-image-grid .pdp-media-item[data-media-alt]').evaluate_all('(els)=>els.map(e=>({alt:e.dataset.mediaAlt,url:e.querySelector("img").src.split("?")[0]}))')
        assert len(actual)==62
        assert all(mapping[r['alt']]==r['url'] for r in actual)
        for colour in ['Black','Hot Fudge','Carbon','Volcanic Ash','Evening Red','Grass Grey Green']:
            sw=page.locator(f'[data-clx-card="paid"][data-clx-colour="{colour}"]');sw.focus();sw.press('Enter')
            page.wait_for_timeout(500)
            imgs=page.locator('.pdp-image-grid .pdp-media-item.is-visible img')
            assert imgs.count()>=6
            for img in imgs.all():
                img.scroll_into_view_if_needed()
                img.evaluate('(i)=>i.loading="eager"')
                page.wait_for_function('(i)=>i.complete&&i.naturalWidth>0',arg=img.element_handle())
                assert img.evaluate('(i)=>i.naturalHeight>i.naturalWidth')
            assert all(colour+' - ' in a for a in page.locator('.pdp-image-grid .pdp-media-item.is-visible').evaluate_all('(els)=>els.map(e=>e.dataset.mediaAlt)'))
        page.set_viewport_size({'width':390,'height':1000})
        assert page.locator('.v7-desktop-gallery').count()==0
        assert page.locator('.pdp-image-grid').is_visible()
        page.locator('[data-v7-tier="2"]').click(force=True)
        for colour in ['Black','Hot Fudge','Carbon','Volcanic Ash','Evening Red','Grass Grey Green']:
            sw=page.locator(f'[data-clx-card="free2"][data-clx-colour="{colour}"]');sw.focus();sw.press('Enter')
            assert page.locator('[data-clx-picked="free2"]').inner_text()==colour
        page.locator('.clx-v7 .pdp-option-selector[data-option-position="3"][data-option-value="S"]').first.click(force=True)
        page.locator('[data-clx-atc]').click(force=True)
        assert page.locator('.v7-review').is_visible()
        assert 'Offer total: $119.95' in page.locator('.v7-review').inner_text()
        assert not cart_posts,cart_posts
        page.locator('.v7-close').click()
        page.locator('[data-v7-offers]').evaluate('(e)=>{window.scrollTo(0,e.getBoundingClientRect().top+window.scrollY-80)}')
        page.wait_for_timeout(300)
        page.screenshot(path=str(OUT/'approved-mobile.png'))
        assert not errors,errors
        (OUT/'checks.json').write_text(json.dumps({'results':results,'desktop_gallery':gallery_checks,'portrait_colours':6,'page_errors':errors,'all_six_colours':True,'only_v7_variant_ids':True,'cart_writes':len(cart_posts),'draft_review_total':'$119.95','brand_accent':'#244317','always_unlocked_shipping':True,'gift_slots_in_one_row':4,'proposed_value_per_free_pair':64.95,'shipping_charge_display':0},indent=2))
        print('PASS: 2/4/6 pair selection, six colours, galleries, locked gifts and offer alignment at all four widths.')
    browser.close()
