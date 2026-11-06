"""Final draft-only presentation checks for V6 and the V7 delivery/CTA row."""
from pathlib import Path
import json,re
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'qa'/'comparison';OUT.mkdir(parents=True,exist_ok=True)
urls=json.loads((ROOT/'comparison-access.private.json').read_text())
reports=[]
with sync_playwright() as p:
    browser=p.chromium.launch(channel='msedge')
    for site in ['v6','v7']:
        context=browser.new_context(user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)')
        context.route('**/shop.app/**',lambda r:r.abort())
        page=context.new_page();errors=[];writes=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:writes.append(r.url) if r.method=='POST' and '/cart/add' in r.url else None)
        page.goto(urls[site],wait_until='domcontentloaded',timeout=90000)
        page.wait_for_selector('#usv6-add' if site=='v6' else '[data-v7-tier]')
        page.wait_for_timeout(1200)
        close=page.locator('[data-clc-close]:visible')
        if close.count():close.first.click(force=True)
        decline=page.get_by_role('button',name='Decline',exact=True)
        if decline.count() and decline.is_visible():decline.click(force=True)
        page.add_style_tag(content='#clc-capture,#shopify-pc__banner,iframe#preview-bar-iframe{display:none!important}html{scroll-behavior:auto!important}')
        for width in [320,390,1440]:
            page.set_viewport_size({'width':width,'height':1000})
            page.wait_for_timeout(300)
            for tier in [1,2,3]:
                sel=f'[data-usv6-tier="{tier-1}"]' if site=='v6' else f'[data-v7-tier="{tier}"]'
                page.locator(sel).scroll_into_view_if_needed();page.wait_for_timeout(250)
                page.locator(sel).click()
                if site=='v6':
                    assert json.loads(page.locator('#usv6-data').text_content())['pricingLive'] is False
                    assert page.locator('#usv6-sale-price').inner_text()==['$109.99','$159','$189'][tier-1],{'width':width,'tier':tier,'price':page.locator('#usv6-sale-price').inner_text(),'errors':errors}
                    assert page.locator('#usv6-add .usv6-price-pill').inner_text()==['$109.99','$159','$189'][tier-1]
                    assert page.locator('.usv6-offer.is-selected .usv6-divider').count()==(1 if tier==3 else 0)
                    assert page.locator('.usv6-art small,.usv6-copy small').count()==0
                    assert page.locator('#usv6-delivery').evaluate('(e)=>getComputedStyle(e).borderTopStyle==="dashed"')
                    assert re.match(r'\w{3}, \w{3} \d+',page.locator('#usv6-delivery-date').inner_text())
                    boxes=page.locator('.usv6-offer').evaluate_all('(els)=>els.map(e=>({art:e.querySelector(".usv6-art").getBoundingClientRect().right,copy:e.querySelector(".usv6-copy").getBoundingClientRect(),price:e.querySelector(".usv6-total").getBoundingClientRect().left}))')
                    assert all(b['art']<=b['copy']['left']+1 and b['copy']['right']<=b['price']+1 for b in boxes),boxes
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(site,width)
                reports.append({'site':site,'width':width,'tier':tier,'passed':True})
            if width in [390,1440]:
                name='mobile' if width==390 else 'desktop'
                if site=='v6':
                    page.locator('[data-usv6-tier="1"]').focus();page.locator('[data-usv6-tier="1"]').press('Enter')
                    page.locator('#usv6').screenshot(path=str(OUT/f'v6-{name}-final.png'))
                    page.locator('.usv6-buy').screenshot(path=str(OUT/f'v6-{name}-delivery-final.png'))
                else:
                    page.locator('[data-clx-atc]').evaluate('(e)=>window.scrollTo(0,e.getBoundingClientRect().top+scrollY-500)')
                    page.wait_for_timeout(400)
                    page.screenshot(path=str(OUT/f'v7-{name}-delivery-final.png'))
        if site=='v6':
            # A fully configured entry tier must still reach the pricing gate, not the cart.
            page.locator('[data-usv6-tier="0"]').focus();page.locator('[data-usv6-tier="0"]').press('Enter')
            data=json.loads(page.locator('#usv6-data').text_content())
            variant=next(v for v in data['variants'] if v['available'])
            for i in range(2):
                page.locator(f'[data-usv6-pair="{i}"]').first.click(force=True)
                page.locator(f'[data-usv6-color="{variant["color"]}"]').click(force=True)
            page.locator('[data-usv6-fit="length"]').filter(has_text=variant['length']).first.click(force=True)
            page.locator(f'[data-usv6-fit="size"][data-usv6-value="{variant["size"]}"]').click(force=True)
            page.locator('#usv6-add').click(force=True)
            assert 'Preview only' in page.locator('#usv6-blocked').inner_text()
        assert not writes,writes
        assert not errors,errors
        context.close()
    browser.close()
(OUT/'completion-checks.json').write_text(json.dumps({'checks':reports,'cart_writes':0,'page_errors':[],'v6_pricing_gate_preserved':True},indent=2),encoding='utf-8')
print('PASS: V6/V7 responsive offers, live date formatting and CTA, with no cart writes.')
