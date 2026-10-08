import re,sys,json
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
OUT={}
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={'width':430,'height':940},device_scale_factor=2,
        user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1')
    pg=ctx.new_page()
    pg.goto('https://trueclassic.com',wait_until='domcontentloaded',timeout=60000)
    pg.wait_for_timeout(3000)
    print('landed:',pg.url,'|',pg.title()[:70])
    # find a product link
    hrefs=pg.eval_on_selector_all('a[href*="/products/"]','as=>as.map(a=>a.getAttribute("href")).slice(0,12)')
    print('product links:',hrefs[:6])
    if hrefs:
        pg.goto('https://trueclassic.com'+hrefs[0] if hrefs[0].startswith('/') else hrefs[0],
                wait_until='domcontentloaded',timeout=60000)
        pg.wait_for_timeout(3000)
        print('pdp:',pg.url)
    # dump any add-to-cart candidates
    btns=pg.eval_on_selector_all('button,[role=button],input[type=submit]',
      "els=>els.map(e=>((e.textContent||e.value||'').trim().slice(0,40))).filter(t=>t).slice(0,40)")
    print('buttons:',btns)
    pg.screenshot(path='tc_pdp.png',full_page=False)
    b.close()
