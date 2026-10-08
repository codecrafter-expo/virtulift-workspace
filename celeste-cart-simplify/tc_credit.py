import re,sys,json
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
def clean(h): return re.sub(r'\s+',' ',h)
with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_context(viewport={'width':430,'height':940},device_scale_factor=2,user_agent=UA).new_page()
    pg.goto('https://www.trueclassictees.com/products/dark-heather-navy-sleeveless-active-muscle-tee',
            wait_until='domcontentloaded',timeout=60000); pg.wait_for_timeout(2500)
    pj=pg.evaluate("async()=>await (await fetch(location.pathname+'.js')).json()")
    vid=[v for v in pj['variants'] if v.get('available')][0]['id']
    pg.evaluate("""async(id)=>(await fetch('/cart/add.js',{method:'POST',
      headers:{'Content-Type':'application/json'},body:JSON.stringify({items:[{id:id,quantity:2}]})})).status""",vid)
    pg.goto('https://www.trueclassictees.com/cart',wait_until='domcontentloaded',timeout=60000)
    pg.wait_for_timeout(4000)
    tbl=pg.evaluate("""()=>{const th=[...document.querySelectorAll('th')].find(e=>/store credit/i.test(e.textContent));
       if(!th) return null; let n=th; for(let i=0;i<6 && n;i++){ if(n.tagName==='TABLE') return n.outerHTML; n=n.parentElement;}
       return th.closest('table')?th.closest('table').outerHTML:th.parentElement.outerHTML;}""")
    print('--- SUMMARY TABLE (collapsed) ---'); print(clean(tbl or 'not found')[:2200])
    btn=pg.query_selector('xpath=//button[contains(.,"Show Details")]')
    if btn:
        btn.scroll_into_view_if_needed(); pg.wait_for_timeout(500)
        pg.screenshot(path='tc_credit_before.png')
        btn.click(); pg.wait_for_timeout(2000)
        print('\nclicked Show Details')
        tbl2=pg.evaluate("""()=>{const th=[...document.querySelectorAll('th')].find(e=>/store credit/i.test(e.textContent));
           return th? (th.closest('table')||th.parentElement).outerHTML : null;}""")
        print('\n--- AFTER EXPAND ---'); print(clean(tbl2 or '')[:3000])
        pg.screenshot(path='tc_credit_after.png')
    else: print('Show Details button not found')
    b.close()
