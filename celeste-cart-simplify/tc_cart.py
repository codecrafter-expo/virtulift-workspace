import re,sys,json
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={'width':430,'height':940},device_scale_factor=2,user_agent=UA)
    pg=ctx.new_page()
    pg.goto('https://www.trueclassictees.com/products/dark-heather-navy-sleeveless-active-muscle-tee',
            wait_until='domcontentloaded',timeout=60000)
    pg.wait_for_timeout(2000)
    pj=pg.evaluate("async()=>await (await fetch(location.pathname+'.js')).json()")
    vs=[v for v in pj['variants'] if v.get('available')]
    print('product:',pj['title'][:50],'| available variants:',len(vs))
    vid=vs[0]['id']; print('using variant',vid,vs[0]['title'],'$%.2f'%(vs[0]['price']/100))
    pg.goto('https://www.trueclassictees.com/cart/%s:2'%vid,wait_until='domcontentloaded',timeout=60000)
    pg.wait_for_timeout(4000)
    print('cart url:',pg.url)
    cart=pg.evaluate("async()=>await (await fetch('/cart.js')).json()")
    print('cart items:',cart['item_count'],'total $%.2f'%(cart['total_price']/100))
    txt=pg.evaluate("()=>document.body.innerText")
    print('\n--- CART PAGE TEXT ---')
    print(txt[:2600])
    pg.screenshot(path='tc_cart_full.png',full_page=True)
    b.close()
