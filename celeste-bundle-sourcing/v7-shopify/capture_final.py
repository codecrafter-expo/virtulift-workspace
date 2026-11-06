"""Capture the current draft offer module without storefront or cart writes."""
from pathlib import Path
import json
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'qa'/'comparison'
url=json.loads((ROOT/'comparison-access.private.json').read_text())['v7']
with sync_playwright() as p:
    browser=p.chromium.launch(channel='msedge')
    context=browser.new_context(user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)')
    context.route('**/shop.app/**',lambda route:route.abort())
    page=context.new_page()
    page.goto(url,wait_until='domcontentloaded');page.wait_for_selector('[data-v7-tier]');page.wait_for_timeout(1500)
    close=page.locator('[data-clc-close]:visible')
    if close.count():close.first.click(force=True)
    decline=page.get_by_role('button',name='Decline',exact=True)
    if decline.count() and decline.is_visible():decline.click(force=True)
    page.add_style_tag(content='#clc-capture,#shopify-pc__banner,iframe#preview-bar-iframe,#PBarNextFrame{display:none!important}')
    checks=[]
    for width,tier,name in [(390,2,'mobile'),(1440,3,'desktop')]:
        page.set_viewport_size({'width':width,'height':1100})
        page.locator(f'[data-v7-tier="{tier}"]').evaluate('(e)=>e.click()')
        host=page.locator('[data-v7-offers]')
        host.evaluate('(e)=>window.scrollTo(0,e.getBoundingClientRect().top+scrollY-140)')
        page.wait_for_timeout(700)
        page.evaluate('document.activeElement.blur()')
        host.screenshot(path=str(OUT/f'v7-{name}-final.png'))
        page.locator('[data-clx-atc]').evaluate('(e)=>window.scrollTo(0,e.getBoundingClientRect().top+scrollY-460)')
        page.wait_for_timeout(200)
        page.screenshot(path=str(OUT/f'v7-{name}-delivery-final.png'))
        report=page.evaluate('''()=>{
          const old=[];for(const e of document.querySelectorAll('.clx-v7 *')){
            if(!e.getClientRects().length)continue;
            const s=getComputedStyle(e);
            if([s.color,s.backgroundColor,s.borderTopColor].some(c=>['rgb(36, 67, 23)','rgb(29, 59, 20)'].includes(c)))old.push(e.getAttribute('class')||e.tagName);
          }
          const h=document.querySelector('.v7-sale');
          return{oldForestGreen:[...new Set(old)],headerOverflow:h.scrollWidth>h.clientWidth+1,heading:getComputedStyle(document.querySelector('.v7-copy b')).fontWeight,price:getComputedStyle(document.querySelector('.v7-price b')).fontSize,comparison:getComputedStyle(document.querySelector('.v7-price del')).fontSize};
        }''')
        checks.append({'width':width,**report})
        assert not report['oldForestGreen'],report
        assert not report['headerOverflow'],report
    (OUT/'final-checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    print(json.dumps(checks))
    page.goto(json.loads((ROOT/'comparison-access.private.json').read_text())['v6'],wait_until='domcontentloaded')
    page.wait_for_selector('[data-usv6-tier]');page.wait_for_timeout(1200)
    close=page.locator('[data-clc-close]:visible')
    if close.count():close.first.click(force=True)
    page.add_style_tag(content='#clc-capture,#shopify-pc__banner,iframe#preview-bar-iframe,#PBarNextFrame{display:none!important}')
    page.locator('[data-usv6-tier="1"]').evaluate('(e)=>e.click()')
    for width,name in [(390,'mobile'),(1440,'desktop')]:
        page.set_viewport_size({'width':width,'height':1100});page.wait_for_timeout(250)
        page.evaluate('document.activeElement.blur()')
        page.locator('#usv6').screenshot(path=str(OUT/f'v6-{name}-final.png'))
        page.locator('.usv6-buy').screenshot(path=str(OUT/f'v6-{name}-delivery-final.png'))
    browser.close()
