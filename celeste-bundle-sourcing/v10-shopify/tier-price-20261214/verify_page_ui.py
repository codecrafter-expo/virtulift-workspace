import sys, json, time
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright
ORIGIN="https://celestelamour.com"
URL=ORIGIN+"/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0?no_popup=1"
with sync_playwright() as pw:
    br=pw.chromium.launch(headless=True)
    ctx=br.new_context(viewport={"width":1280,"height":1200}); pg=ctx.new_page()
    seen=[]
    pg.on("response", lambda r: seen.append((r.status, r.url.split("?")[0][-24:])) if "/cart/" in r.url else None)
    pg.goto(URL, wait_until="domcontentloaded", timeout=90000); pg.wait_for_timeout(9000)
    # the option selectors ARE the individual choices
    for pos in (2,3):
        pg.evaluate("""(p)=>{const c=[...document.querySelectorAll('.pdp-option-selector[data-option-position="'+p+'"]')]
            .filter(e=>e.offsetParent && !e.disabled && e.getAttribute('aria-disabled')!=='true');
            if(c.length) c[0].click();}""", pos)
        pg.wait_for_timeout(1500)
    chosen=pg.evaluate("""()=>[...document.querySelectorAll('.pdp-option-selector')]
        .filter(e=>e.offsetParent && (e.getAttribute('aria-checked')==='true'||e.classList.contains('is-selected')||e.dataset.selected!=null))
        .map(e=>e.textContent.replace(/\\s+/g,' ').trim().slice(0,14))""")
    print("length/size chosen:", chosen)
    pg.evaluate("()=>[...document.querySelectorAll('[data-v10-offer-choice]')].find(x=>Number(x.value)===1).click()")
    pg.wait_for_timeout(1500)
    pg.evaluate("""()=>{document.querySelectorAll('[data-v10-group]').forEach(g=>{if(g.hidden)return;
        const s=g.querySelector('[data-clx-colour]'); if(s)s.click();});}""")
    pg.wait_for_timeout(2500)
    seen.clear()
    b=pg.locator("[data-clx-atc]").first
    b.scroll_into_view_if_needed(); pg.wait_for_timeout(700)
    b.click(timeout=20000)
    pg.wait_for_timeout(14000)
    print("cart traffic      :", seen[:6] or "NONE")
    print("page message      :", pg.evaluate("""()=>{const e=document.querySelector('[data-v10-cart-message]');
        return e?e.textContent.trim().slice(0,110):null}"""))
    t=ctx.new_page(); r=t.goto(ORIGIN+"/cart.js", wait_until="domcontentloaded", timeout=60000)
    if r.status==200:
        j=json.loads(r.text()); v=[i for i in j["items"] if str(i["product_id"])=="8057659490355"]
        print("cart              : v10 lines=%d  charged $%.2f  free=%d  each=%s"
              %(len(v), sum(i["final_line_price"] for i in v)/100,
                sum(1 for i in v if i["final_line_price"]==0), [i["final_line_price"] for i in v]))
        print("VERDICT           :", "PASS" if (len(v)==2 and sum(i["final_line_price"] for i in v)==3495) else "FAIL")
    else: print("cart read status", r.status)
    t.close()
    t2=ctx.new_page(); t2.goto(ORIGIN+"/cart/clear", wait_until="domcontentloaded", timeout=60000); t2.close()
    ctx.close(); br.close()
