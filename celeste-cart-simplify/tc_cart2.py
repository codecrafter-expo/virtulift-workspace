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
    print('add status',pg.evaluate("""async(id)=>(await fetch('/cart/add.js',{method:'POST',
      headers:{'Content-Type':'application/json'},body:JSON.stringify({items:[{id:id,quantity:2}]})})).status""",vid))
    pg.goto('https://www.trueclassictees.com/cart',wait_until='domcontentloaded',timeout=60000)
    pg.wait_for_timeout(4000)
    print('url:',pg.url)
    txt=pg.evaluate("()=>document.body.innerText")
    print('\n--- /cart TEXT (first 1800) ---'); print(txt[:1800])
    hits=pg.evaluate("""()=>{const out=[];
      for(const e of document.querySelectorAll('*')){
        if(e.children.length) continue;
        const t=(e.textContent||'').trim();
        if(/credit|more details|learn more|details/i.test(t) && t.length<90)
          out.push({tag:e.tagName,cls:(e.className||'').toString().slice(0,60),txt:t});}
      return out.slice(0,30);}""")
    print('\n--- credit/details candidates ---')
    for h in hits: print('  %-6s %-30s %s'%(h['tag'],h['cls'],h['txt'][:70]))
    pg.screenshot(path='tc_cart_page.png',full_page=True)
    b.close()
