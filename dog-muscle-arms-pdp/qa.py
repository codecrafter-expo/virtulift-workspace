"""Screenshot + behaviour check of the draft page. Usage: python qa.py <preview url> <out dir> [warm-up url]"""
import sys, pathlib
from concurrent.futures import ThreadPoolExecutor
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding="utf8")
url, out = sys.argv[1], pathlib.Path(sys.argv[2]); out.mkdir(exist_ok=True, parents=True)
# Draft products cannot render on a draft theme, so QA runs on a stand-in product. MOCK then swaps in
# this product's title, tiers and empty photo slots for the screenshots only.
MOCK = """()=>{const T='Dog Muscle Arms Costume';document.querySelectorAll('h1,.gd-sticky b').forEach(e=>e.textContent=T);
const d=[['Single','$39.99',''],['Duo','$63.99','$79.98','$15.99'],['Trio','$87.99','$119.97','$31.98']];
document.querySelectorAll('.gd-offer').forEach((o,i)=>{const x=d[i],r=o.querySelector('input');r.disabled=false;r.checked=i==0;r.dataset.price=x[1];r.dataset.full=x[2];
o.querySelector('.gd-offer__main b').firstChild.textContent=x[0]+' ';o.querySelector('small').innerHTML=(i+1)+(i?' pairs · <strong>Save '+x[3]+'</strong>':' pair');o.querySelector('.gd-offer__price').innerHTML='<b>'+x[1]+'</b>'+(x[2]?'<s>'+x[2]+'</s>':'')});
document.querySelector('.gd-form').dispatchEvent(new Event('change'));
const S=[...document.querySelectorAll('.gd-slide')],B=[...document.querySelectorAll('.gd-thumbs button')];
S.slice(4).forEach(e=>e.remove());B.slice(4).forEach(e=>e.remove());S.slice(0,4).forEach((e,i)=>{e.className='gd-slide gd-slide--empty';e.innerHTML='<span>Your product photo '+(i+1)+'</span>'});B.slice(0,4).forEach(e=>e.innerHTML='');
document.querySelector('.gd-sticky img')?.remove()}"""
TOK = " (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)"
def run(view):
  L = []; say = lambda *a: L.append(" ".join(map(str, a)))
  with sync_playwright() as p:
    b = p.chromium.launch()
    for name, w, h in [view]:
        c = b.new_context(viewport={"width": w, "height": h}, user_agent="Mozilla/5.0 Chrome/140.0" + TOK)
        pg = c.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
        if len(sys.argv) > 3: pg.goto(sys.argv[3], wait_until="commit")
        r = pg.goto(url, wait_until="load", timeout=60000); pg.wait_for_timeout(3000)
        say(name, r.status, pg.url[:110], "| theme", pg.evaluate("window.Shopify&&Shopify.theme&&Shopify.theme.id"))
        if not pg.query_selector(".gd-atc"):
            say("  template missing:", pg.title()); pg.screenshot(path=out / f"{name}.png"); continue
        say("  overflow", pg.evaluate("document.documentElement.scrollWidth-innerWidth"), "h1", pg.inner_text("h1"), "font", pg.evaluate("document.fonts.check('700 16px Poppins')"))
        say("  tiers", [t.replace("\n", " ") for t in pg.locator(".gd-offer").all_inner_texts()])
        pg.evaluate(MOCK)
        pg.screenshot(path=out / f"{name}.png", full_page=True)
        pg.locator(".gd-offer").nth(1).click(); pg.locator(".gd-thumbs button").nth(2).click()
        pg.evaluate("document.querySelector('.gd-story').scrollIntoView()"); pg.wait_for_timeout(900)
        say("  sticky", pg.locator(".gd-sticky").get_attribute("class"), pg.inner_text(".gd-sticky").replace("\n", " "), "thumb3", pg.locator(".gd-thumbs button").nth(2).get_attribute("aria-current"))
        pg.screenshot(path=out / f"{name}-sticky.png"); say("  errors", errs)
        if name == "desktop":
            pg.goto(url, wait_until="load"); pg.locator(".gd-offer").nth(1).click(); want = pg.locator(".gd-offer input").nth(1).input_value()
            pg.locator(".gd-atc").click(); pg.wait_for_timeout(4000)
            say("  cart", pg.url, "right variant:", pg.evaluate("fetch('/cart.js').then(r=>r.json()).then(c=>c.items.map(i=>[i.variant_id,i.quantity,i.final_line_price]))"), "want", want)
    b.close()
  return "\n".join(L)
with ThreadPoolExecutor(3) as ex:
    print("\n".join(ex.map(run, [("desktop", 1280, 900), ("tablet", 800, 1000), ("mobile", 375, 812)])))
