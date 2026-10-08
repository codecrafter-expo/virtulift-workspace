import re,sys,json
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_context(viewport={'width':430,'height':940},device_scale_factor=2,user_agent=UA).new_page()
    pg.goto('https://www.trueclassictees.com/products/dark-heather-navy-sleeveless-active-muscle-tee',
            wait_until='domcontentloaded',timeout=60000)
    pg.wait_for_timeout(2500)
    pj=pg.evaluate("async()=>await (await fetch(location.pathname+'.js')).json()")
    vid=[v for v in pj['variants'] if v.get('available')][0]['id']
    r=pg.evaluate("""async(id)=>{const r=await fetch('/cart/add.js',{method:'POST',
        headers:{'Content-Type':'application/json'},body:JSON.stringify({items:[{id:id,quantity:2}]})});
        return r.status;}""",vid)
    print('add.js status',r)
    pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
    # open the cart drawer
    for sel in ['[aria-label*="cart" i]','[href="/cart"]','button[class*="cart" i]','[data-cart-toggle]']:
        el=pg.query_selector(sel)
        if el:
            try:
                el.click(timeout=4000); print('clicked',sel); break
            except Exception as e: print('click fail',sel,str(e)[:60])
    pg.wait_for_timeout(3500)
    txt=pg.evaluate("""()=>{
      const cands=[...document.querySelectorAll('*')].filter(e=>{
        const s=getComputedStyle(e); const r=e.getBoundingClientRect();
        return s.position==='fixed' && r.width>250 && r.height>400 && s.visibility!=='hidden' && s.display!=='none';});
      cands.sort((a,b)=>b.getBoundingClientRect().height-a.getBoundingClientRect().height);
      return cands.length?cands[0].innerText:document.body.innerText;}""")
    print('\n--- DRAWER TEXT ---'); print(txt[:2200])
    pg.screenshot(path='tc_drawer.png')
    b.close()
