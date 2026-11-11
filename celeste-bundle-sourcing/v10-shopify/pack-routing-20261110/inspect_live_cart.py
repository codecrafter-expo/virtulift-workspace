"""Inspect an isolated bot-labelled live V10 cart; no checkout/order or admin writes."""
import json
from pathlib import Path
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

OUT=Path(__file__).resolve().parent/'live-cart-reference'
URL='https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0'
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'

def main():
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='msedge',headless=True)
        context=browser.new_context(viewport={'width':393,'height':852},user_agent=UA,has_touch=True,is_mobile=True,service_workers='block')
        page=context.new_page()
        print('Opening bot-labelled live V10',flush=True)
        page.goto(URL,wait_until='domcontentloaded',timeout=90000)
        page.wait_for_selector('[data-clx-atc]',timeout=45000)
        page.wait_for_timeout(1800)
        info=page.evaluate('''()=>({url:location.href,theme:window.Shopify?.theme,buttons:[...document.querySelectorAll('.clx-v10 button')].map(e=>({text:e.innerText,attrs:[...e.attributes].filter(a=>a.name.startsWith('data-')).map(a=>[a.name,a.value])})),scripts:[...document.scripts].map(s=>s.src).filter(s=>/sb-cart|clx-v10/.test(s)),styles:[...document.querySelectorAll('link[rel="stylesheet"]')].map(e=>e.href).filter(s=>/sb-cart/.test(s))})''')
        (OUT/'initial.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
        for url in info['scripts']+info['styles']:
            name=url.split('/assets/')[-1].split('?')[0]
            if '/' not in name:
                r=context.request.get(url,headers={'User-Agent':UA})
                if r.ok: (OUT/name).write_bytes(r.body())
        page.screenshot(path=str(OUT/'live-v10-mobile.png'))
        images=page.evaluate('''()=>{const m=JSON.parse(document.querySelector('[data-clx-colour-media]').textContent);return Object.fromEntries(Object.keys(m).map(c=>[c,(window.CelesteV10PairGallery?.transformUrls(c,m[c])||m[c])[0]]))}''')
        (OUT/'pair-images.json').write_text(json.dumps(images,indent=2),encoding='utf-8')
        for selector in ['#shopify-pc__banner__btn-decline:visible','[data-clc-modal][data-open="true"] [data-clc-close]:visible']:
            page.add_locator_handler(page.locator(selector).first,lambda loc:loc.evaluate('(e)=>e.click()'))
        context.request.post('https://celestelamour.com/cart/clear.js',headers={'User-Agent':UA})
        result={'url':URL,'theme':info['theme'],'isolatedBotCart':True,'orderPlaced':False,'tiers':[]}
        try:
            for tier in (1,2,3):
                page.locator(f'label.v10-offer-option:has(input[data-v10-offer-choice="{tier}"])').click()
                page.locator('[data-v10-preset]').first.click()
                for position,value in [('2','7/8 Length'),('3','M')]:
                    page.locator(f'.clx-v10 .pdp-option-selector[data-option-position="{position}"][data-option-value="{value}"]:visible').first.click()
                page.locator('[data-clx-atc]:visible').first.click()
                page.wait_for_selector('[data-sb-cart].is-open',timeout=30000)
                page.wait_for_function('(n)=>document.querySelectorAll("[data-sb-lines] .sb-line").length===n',arg=tier*2,timeout=30000)
                page.wait_for_timeout(600)
                cart=context.request.get('https://celestelamour.com/cart.js',headers={'User-Agent':UA}).json()
                fields=['key','product_id','variant_id','sku','quantity','product_title','image','options_with_values','original_price','final_price','original_line_price','final_line_price','properties']
                row={'tier':tier,'cart':{k:cart[k] for k in ['currency','item_count','total_price']},'items':[{k:i.get(k) for k in fields} for i in cart['items']],
                     'drawerText':page.locator('[data-sb-cart]').inner_text()}
                for width in (393,1440):
                    page.set_viewport_size({'width':width,'height':852 if width==393 else 1000})
                    page.wait_for_timeout(250)
                    page.locator('[data-sb-lines]').evaluate('(e)=>e.scrollTop=0')
                    page.screenshot(path=str(OUT/f'live-cart-{width}-tier-{tier}.png'))
                result['tiers'].append(row)
                print(json.dumps({'tier':tier,'realLines':len(cart['items']),'total':cart['total_price']}),flush=True)
                page.locator('[data-sb-remove-set]').first.click()
                page.wait_for_function('document.querySelectorAll("[data-sb-lines] .sb-line").length===0')
                page.locator('[data-sb-close]').first.click()
                page.set_viewport_size({'width':393,'height':852})
        finally:
            context.request.post('https://celestelamour.com/cart/clear.js',headers={'User-Agent':UA})
            (OUT/'live-inspection.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        print(json.dumps({'theme':info['theme'],'tiersChecked':len(result['tiers']),'orderPlaced':False}))
        browser.close()

if __name__=='__main__':main()
