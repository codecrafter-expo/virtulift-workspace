"""Place the live rewrite test order as a customer would.

    python qa_buy.py

Target basket, chosen to match the owner's own book row exactly:

    B2G2F / 3XL / 1x Black + 1x Volcanic Ash + 2x Carbon
    -> 1x Black single + 1x Volcanic Ash single + 1x Carbon 2-pack   $34.97

Every store request is tagged CelesteQAbot, so Shopify files this as a bot
session and it never lands in the shopper numbers.

Pays nothing: a 100% off code plus a free shipping code, both single-use and
expiring 2026-11-20. No card details are entered at any point - a $0 order
skips payment entirely.
"""
import os, sys, time

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

PDP = "https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0"
SHOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "qa-shots")
os.makedirs(SHOT, exist_ok=True)

PAIRS = [("paid", "Black"), ("free", "Volcanic Ash"),
         ("paid2", "Carbon"), ("free2", "Carbon")]
SIZE = "3XL"
CODES = ["QAZERO-RW1118", "QASHIP-RW1118"]

BUYER = {"email": "qa.rewrite.test@example.com", "first": "QA", "last": "RewriteTest",
         "address1": "1 Test Street", "city": "Columbus", "zip": "43085",
         "phone": "6145550123"}

def ascii_only(x):
    """This shell is cp1252; the storefront is full of arrows and trademarks."""
    return str(x).encode('ascii', 'replace').decode('ascii')


step = [0]


def shot(page, name):
    step[0] += 1
    p = os.path.join(SHOT, "%02d-%s.png" % (step[0], name))
    try:
        page.screenshot(path=p, full_page=False)
        print("   shot -> %s" % os.path.basename(p))
    except Exception as e:
        print("   shot failed (%s)" % str(e)[:60])
    return p


def frames(page):
    """Shopify checkout sometimes lives in an iframe; try the page then every frame."""
    return [page] + list(page.frames)


def fill(page, selectors, value):
    for ctx in frames(page):
        for sel in selectors:
            try:
                el = ctx.query_selector(sel)
                if el and el.is_visible():
                    el.click()
                    el.fill(value)
                    print("   filled %-28s = %s" % (sel, value))
                    return True
            except Exception:
                continue
    print("   COULD NOT FILL %s" % selectors[0])
    return False


def select(page, sel, value):
    for ctx in frames(page):
        try:
            el = ctx.query_selector(sel)
            if el and el.is_visible():
                el.select_option(value)
                print("   selected %-26s = %s" % (sel, value))
                return True
        except Exception:
            continue
    return False


def apply_code(page, code):
    for ctx in frames(page):
        for sel in ['input[name="reductions"]', 'input[name="discount"]',
                    '#checkout-discount-code', 'input[placeholder*="iscount"]']:
            try:
                el = ctx.query_selector(sel)
                if el and el.is_visible():
                    el.click()
                    el.fill(code)
                    page.wait_for_timeout(600)
                    el.press("Enter")
                    print("   applied code %s" % code)
                    page.wait_for_timeout(7000)
                    return True
            except Exception:
                continue
    print("   COULD NOT APPLY %s" % code)
    return False


def totals(page):
    for ctx in frames(page):
        try:
            t = ctx.evaluate("""() => {
              const n=[...document.querySelectorAll('*')].filter(e=>/Total|Subtotal|Shipping/i.test(e.textContent||'') && e.children.length===0);
              return n.slice(-8).map(e=>e.textContent.trim()).join(' | ').slice(0,200);
            }""")
            if t:
                return t
        except Exception:
            continue
    return "?"


def pay(page):
    for ctx in frames(page):
        for sel in ['#checkout-pay-button', 'button[type="submit"]:has-text("Pay now")',
                    'button:has-text("Pay now")', 'button:has-text("Complete order")',
                    'button:has-text("Complete purchase")']:
            try:
                el = ctx.query_selector(sel)
                if el and el.is_visible() and not el.is_disabled():
                    el.click()
                    return sel
            except Exception:
                continue
    return "no pay button found"


def read_state(page):
    return page.evaluate("""() => {
      const sel={};
      document.querySelectorAll('.clx-alo__sw.is-on').forEach(b=>{sel[b.dataset.clxCard]=b.dataset.clxColour;});
      const size=[...document.querySelectorAll('.pdp-size-btn.active')].map(b=>b.innerText.trim());
      const offer=[...document.querySelectorAll('.v10-offer-option input')].filter(i=>i.checked).map(i=>i.value);
      const atc=document.querySelector('.pdp-main-atc-button');
      return {colours:sel, active:size, offer:offer,
              atc:atc?atc.innerText.trim().replace(/\\s+/g,' '):null};
    }""")


def main():
    with sync_playwright() as p:
        br = p.chromium.launch(headless=True, args=["--disable-blink-features=AutomationControlled"])
        ctx = br.new_context(viewport={"width": 1280, "height": 1800}, locale="en-US")
        page = ctx.new_page()

        print("1. PDP")
        page.goto(PDP, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(9000)
        for _ in range(3):
            page.mouse.wheel(0, 700)
            page.wait_for_timeout(600)
        page.wait_for_timeout(2500)
        shot(page, "pdp-landing")

        print("2. choosing the bundle")
        # B2G2F is the page default; only switch if it is not already on.
        page.evaluate("""() => {
          const i=[...document.querySelectorAll('.v10-offer-option input')].find(x=>x.value==='2');
          if (i && !i.checked) { i.click(); }
        }""")
        page.wait_for_timeout(2500)

        for card, colour in PAIRS:
            ok = page.evaluate("""([card, colour]) => {
              const b=document.querySelector('.clx-alo__sw[data-clx-card="'+card+'"][data-clx-colour="'+colour+'"]');
              if(!b) return 'no swatch';
              b.scrollIntoView({block:'center'});
              ['mousedown','mouseup','click'].forEach(t=>b.dispatchEvent(
                 new MouseEvent(t,{bubbles:true,cancelable:true,view:window})));
              return 'clicked';
            }""", [card, colour])
            print("   %-6s -> %-18s %s" % (card, colour, ok))
            page.wait_for_timeout(1400)

        sz = page.evaluate("""(size) => {
          const btns=[...document.querySelectorAll('.pdp-size-btn')];
          const txt=e=>(e.textContent||'').replace(/\\s+/g,' ').trim();
          const b=btns.find(x=>{const t=txt(x);
                 return t===size || t.startsWith(size+' ') || t.startsWith(size+'(');});
          if(!b) return 'no match; saw: ' + btns.map(txt).join(' / ').slice(0,160);
          b.scrollIntoView({block:'center'});
          ['mousedown','mouseup','click'].forEach(t=>b.dispatchEvent(
             new MouseEvent(t,{bubbles:true,cancelable:true,view:window})));
          return txt(b);
        }""", SIZE)
        print("   size   -> %s" % ascii_only(sz))
        page.wait_for_timeout(3000)

        st = read_state(page)
        print("   offer=%s  colours=%s  active=%s" % (st["offer"], ascii_only(st["colours"]), ascii_only(st["active"])))
        print("   ATC reads: %s" % ascii_only(st["atc"]))
        shot(page, "pdp-configured")

        want = {c: v for c, v in PAIRS}
        got = {k: v for k, v in st["colours"].items() if k in want}
        if got != want:
            print("   STOPPING: colours are %s, wanted %s" % (got, want))
            br.close()
            return 1

        print("3. add to cart")
        page.click('.pdp-main-atc-button')
        page.wait_for_timeout(7000)
        shot(page, "cart-drawer")

        print("4. cart page")
        page.goto("https://celestelamour.com/cart", wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(6000)
        shot(page, "cart-page")
        cart = page.evaluate("""async () => {
          const r = await fetch('/cart.js', {headers:{'Accept':'application/json'}});
          const j = await r.json();
          return {count:j.item_count, total:j.total_price,
                  items:j.items.map(i=>({id:i.variant_id, q:i.quantity, price:i.price,
                                         title:i.title, props:i.properties}))};
        }""")
        print("   cart: %d items, total %s" % (cart["count"], cart["total"]))
        for i in cart["items"]:
            print("     %s x%d  %s  %s" % (i["id"], i["q"], ascii_only(i["title"])[:48], ascii_only(i["props"])))

        print("5. checkout")
        page.goto("https://celestelamour.com/checkout", wait_until="domcontentloaded", timeout=90000)
        page.wait_for_timeout(12000)
        shot(page, "checkout-landing")

        fill(page, ['input[name="email"]', '#email'], BUYER["email"])
        fill(page, ['input[name="firstName"]', '#TextField-firstName'], BUYER["first"])
        fill(page, ['input[name="lastName"]', '#TextField-lastName'], BUYER["last"])
        fill(page, ['input[name="address1"]', '#shipping-address1'], BUYER["address1"])
        fill(page, ['input[name="city"]'], BUYER["city"])
        fill(page, ['input[name="postalCode"]'], BUYER["zip"])
        fill(page, ['input[name="phone"]'], BUYER["phone"])
        select(page, 'select[name="countryCode"]', "US")
        select(page, 'select[name="zone"]', "OH")
        page.wait_for_timeout(6000)
        shot(page, "checkout-details")

        for code in CODES:
            apply_code(page, code)
        page.wait_for_timeout(8000)
        shot(page, "checkout-discounted")
        print("   totals now: %s" % ascii_only(totals(page)))

        print("6. placing the order")
        placed = pay(page)
        print("   pay clicked: %s" % placed)
        page.wait_for_timeout(25000)
        shot(page, "thank-you")
        print("   final url has /thank_you or /orders: %s"
              % ("thank" in page.url or "/orders/" in page.url))
        print("   page says: %s" % ascii_only(
            page.evaluate("document.body.innerText.slice(0,220).replace(/\\n+/g,' | ')")))
        br.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
