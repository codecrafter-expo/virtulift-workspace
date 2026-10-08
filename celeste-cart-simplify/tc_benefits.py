import re,sys
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_context(viewport={'width':430,'height':1100},device_scale_factor=2,user_agent=UA).new_page()
    pg.goto('https://www.trueclassictees.com/products/dark-heather-navy-sleeveless-active-muscle-tee',
            wait_until='domcontentloaded',timeout=60000); pg.wait_for_timeout(2500)
    pj=pg.evaluate("async()=>await (await fetch(location.pathname+'.js')).json()")
    vid=[v for v in pj['variants'] if v.get('available')][0]['id']
    pg.evaluate("""async(id)=>(await fetch('/cart/add.js',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({items:[{id:id,quantity:2}]})})).status""",vid)
    pg.goto('https://www.trueclassictees.com/cart',wait_until='domcontentloaded',timeout=60000)
    pg.wait_for_timeout(4000)
    btn=pg.query_selector('xpath=//*[contains(text(),"See all benefits")]')
    if btn:
        btn.scroll_into_view_if_needed(); pg.wait_for_timeout(400); btn.click(); pg.wait_for_timeout(2000)
        print('clicked See all benefits')
    tb=pg.query_selector('.insiders-table')
    if tb:
        tb.scroll_into_view_if_needed(); pg.wait_for_timeout(600)
        box=tb.bounding_box()
        pg.screenshot(path='tc_benefits.png',clip={'x':0,'y':max(0,box['y']-170),'width':430,'height':min(640,box['height']+230)})
        print('table text:\n',tb.inner_text())
    # where does the green store-credit strong live?
    g=pg.evaluate("""()=>{const e=[...document.querySelectorAll('strong')].find(x=>/store credit earned/i.test(x.textContent));
      if(!e)return null; const p=e.closest('div,section,li')||e.parentElement;
      return {txt:e.textContent.trim(), parent:p.className.toString().slice(0,80),
              ctx:p.innerText.slice(0,260), visible:e.getBoundingClientRect().height>0};}""")
    print('\ngreen store-credit element:',g)
    b.close()
