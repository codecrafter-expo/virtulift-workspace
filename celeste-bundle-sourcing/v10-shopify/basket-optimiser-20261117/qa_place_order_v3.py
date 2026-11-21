"""Place a V3 landing-page B1G1F test order as a customer would.

    python qa_place_order_v3.py --dry     # configure the PDP, stop at the cart
    python qa_place_order_v3.py           # place it

Modelled on qa_place_order.py, which does the same for the V10 page. The V3
page is the same component family - `.clx-alo__sw` swatches, `.pdp-size-btn`,
`.pdp-main-atc-button` - with one difference that matters: it has exactly TWO
colour cards, `paid` and `free`. There is no offer selector, because B1G1F is
the only offer V3 sells. That is not read off the product's labels, which are
stale (custom.offer_family still says b2g1f and it is tagged "promo: Buy 2 Get
1 Free"); it is the live automatic discount "UltraSculpt Pocket Legging - Buy
1, Get 1 Free" and the shape of every V3 order so far.

The case is Black + Hot Fudge in M, chosen because it resolves to a MIXED
two-colour pack rather than singles:

    1x Black + 1x Hot Fudge (M)  ->  CLX-V10-P2-BKHF-M [B0DG22GYB6]  $14.99

so it exercises the pack path and the colour-set lookup at once. A basket that
came back as two singles, or in any size but M, would be wrong on its face.

Every store request is tagged CelesteQAbot via celeste_qa_ua, so Shopify files
this as a bot session and it never lands in the shopper numbers. Pays nothing:
a 100%-off code, so no card details are entered at any point - and if the total
is not $0.00 the script stops before payment rather than asking for a card.

Read the pricing with care: as #1250 showed, a 100%-off code can suppress the
bundle automatic, because the store's combination settings will not let both
apply. The total will be right and the per-line economics will not. That does
not affect what this tests - whether the rewrite fires and AutoDS sees the
right basket - but do not read margin off this order.
"""
import argparse, os, sys

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

# The apex domain Cloudflare-blocks the CelesteQAbot user agent, intermittently
# - a run can configure the PDP fine and then get an HTML challenge page back
# from /cart.js, which is what happened on the first attempt at this order. The
# myshopify origin serves the same storefront and does not block it, so that is
# the one the harness uses. Do not "fix" this by dropping the bot tag: the whole
# point of the tag is that these runs stay out of the shopper numbers.
ORIGIN = "https://5k20rb-1r.myshopify.com"
PDP = ORIGIN + "/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0"
SHOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "qa-shots")
os.makedirs(SHOT, exist_ok=True)

CARDS = ["paid", "free"]            # the V3 page's two colour cards
CASE = {"email": "qa.v3.rewrite@example.com", "size": "M",
        "colours": ["Black", "Hot Fudge"],
        "expect": "1x Black + Hot Fudge  CLX-V10-P2-BKHF-M [B0DG22GYB6]  $14.99"}
CODES = ["QAV3-RW1121"]
BUYER = {"first": "QA", "last": "V3Test", "address1": "1 Test Street",
         "city": "Columbus", "zip": "43085", "phone": "6145550123"}

step = [0]


def ascii_only(x):
    return str(x).encode("ascii", "replace").decode("ascii")


def shot(page, name):
    step[0] += 1
    p = os.path.join(SHOT, "v3-%02d-%s.png" % (step[0], name))
    try:
        page.screenshot(path=p, full_page=False)
        print("   shot -> %s" % os.path.basename(p))
    except Exception as e:
        print("   shot failed (%s)" % str(e)[:60])


def frames(page):
    return [page] + list(page.frames)


def fill(page, selectors, value):
    for ctx in frames(page):
        for sel in selectors:
            try:
                el = ctx.query_selector(sel)
                if el and el.is_visible():
                    el.click(); el.fill(value)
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
                return True
        except Exception:
            continue
    return False


def order_total(page):
    """The checkout's TOTAL row, by name - not whichever money value is last."""
    for ctx in frames(page):
        try:
            t = ctx.evaluate("""() => {
              const txt=document.body.innerText;
              let m=txt.match(/\\bTotal\\b[^\\n$]*\\$\\s*([\\d,]+\\.\\d{2})/);
              if(m) return m[1];
              m=txt.match(/No payment is required/i);
              return m? '0.00' : null;
            }""")
            if t:
                return float(t.replace(",", ""))
        except Exception:
            continue
    return None


def apply_code(page, code):
    """Enter the code and CHECK the total actually moved before believing it."""
    before = order_total(page)
    for ctx in frames(page):
        for sel in ['input[name="reductions"]', 'input[name="discount"]',
                    "#checkout-discount-code", 'input[placeholder*="iscount" i]']:
            try:
                el = ctx.query_selector(sel)
                if not (el and el.is_visible()):
                    continue
                el.click(); el.fill(code)
                page.wait_for_timeout(600)
                for bsel in ['button:has-text("Apply")', 'button[type="submit"]']:
                    try:
                        b = ctx.query_selector(bsel)
                        if b and b.is_visible() and not b.is_disabled():
                            b.click(); break
                    except Exception:
                        continue
                else:
                    el.press("Enter")
                page.wait_for_timeout(8000)
                after = order_total(page)
                if after is not None and before is not None and after < before:
                    print("   %s applied: $%.2f -> $%.2f" % (code, before, after))
                    return True
                print("   %s DID NOT APPLY (total still $%s)" % (code, after))
                return False
            except Exception:
                continue
    print("   COULD NOT FIND the discount field for %s" % code)
    return False


def pay(page):
    for ctx in frames(page):
        for sel in ["#checkout-pay-button", 'button:has-text("Pay now")',
                    'button:has-text("Complete order")',
                    'button:has-text("Complete purchase")']:
            try:
                el = ctx.query_selector(sel)
                if el and el.is_visible() and not el.is_disabled():
                    el.click()
                    return sel
            except Exception:
                continue
    return "no pay button found"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true",
                    help="configure and add to cart, but do not check out")
    a = ap.parse_args()
    c = CASE

    print("V3 landing page  B1G1F  size %s  %s" % (c["size"], " + ".join(c["colours"])))
    print("expected basket: %s" % c["expect"])
    print("")

    with sync_playwright() as p:
        br = p.chromium.launch(headless=True,
                               args=["--disable-blink-features=AutomationControlled"])
        page = br.new_context(viewport={"width": 1280, "height": 1800},
                              locale="en-US").new_page()
        print("1. PDP")
        page.goto(PDP, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(9000)
        for _ in range(3):
            page.mouse.wheel(0, 700); page.wait_for_timeout(600)
        page.wait_for_timeout(2500)
        shot(page, "pdp")

        print("2. colours")
        for card, colour in zip(CARDS, c["colours"]):
            ok = page.evaluate("""([card, colour]) => {
              const b=document.querySelector(
                '.clx-alo__sw[data-clx-card="'+card+'"][data-clx-colour="'+colour+'"]');
              if(!b) return 'no swatch';
              b.scrollIntoView({block:'center'});
              ['mousedown','mouseup','click'].forEach(t=>b.dispatchEvent(
                 new MouseEvent(t,{bubbles:true,cancelable:true,view:window})));
              return 'ok';
            }""", [card, colour])
            print("   %-6s -> %-18s %s" % (card, colour, ok))
            page.wait_for_timeout(1500)

        print("3. size")
        sz = page.evaluate("""(size) => {
          const btns=[...document.querySelectorAll('.pdp-size-btn')];
          const txt=e=>(e.textContent||'').replace(/\\s+/g,' ').trim();
          const b=btns.find(x=>{const t=txt(x);
                 return t===size||t.startsWith(size+' ')||t.startsWith(size+'(');});
          if(!b) return 'no match: '+btns.map(txt).join(' / ').slice(0,140);
          b.scrollIntoView({block:'center'});
          ['mousedown','mouseup','click'].forEach(t=>b.dispatchEvent(
             new MouseEvent(t,{bubbles:true,cancelable:true,view:window})));
          return txt(b);
        }""", c["size"])
        print("   size -> %s" % ascii_only(sz))
        page.wait_for_timeout(2500)

        st = page.evaluate("""() => {
          const sel={};
          document.querySelectorAll('.clx-alo__sw.is-on').forEach(
             b=>{sel[b.dataset.clxCard]=b.dataset.clxColour;});
          return {colours:sel,
                  active:[...document.querySelectorAll('.pdp-size-btn.active')]
                          .map(b=>b.innerText.trim())};
        }""")
        print("   state: size=%s colours=%s"
              % (ascii_only(st["active"]), ascii_only(st["colours"])))
        want = dict(zip(CARDS, c["colours"]))
        got = {k: v for k, v in st["colours"].items() if k in want}
        if got != want:
            print("   STOPPING: colours are %s, wanted %s"
                  % (ascii_only(got), ascii_only(want)))
            br.close(); return 1
        shot(page, "configured")

        print("4. add to bag")
        page.click(".pdp-main-atc-button")
        page.wait_for_timeout(7000)
        shot(page, "cart")
        # Adding to the bag can navigate (/cart renders the hl-bag), which
        # destroys the execution context mid-evaluate. Settle first, then read,
        # and retry once rather than failing the run over a race.
        cart = None
        for attempt in range(3):
            try:
                page.wait_for_load_state("domcontentloaded", timeout=20000)
            except Exception:
                pass
            page.wait_for_timeout(3000)
            try:
                cart = page.evaluate("""async () => {
                  const j = await (await fetch('/cart.js',
                      {headers:{Accept:'application/json'}})).json();
                  return {n:j.item_count, total:j.total_price,
                          items:j.items.map(i=>({v:i.variant_id,q:i.quantity,
                                                 t:i.title, p:i.properties}))};
                }""")
                break
            except Exception as e:
                print("   cart read attempt %d failed (%s)" % (attempt + 1, str(e)[:70]))
        if cart is None:
            print("   COULD NOT READ THE CART - stopping rather than guessing")
            br.close(); return 1
        print("   cart: %d items, total %s" % (cart["n"], cart["total"]))
        for i in cart["items"]:
            print("     %s x%d  %s" % (i["v"], i["q"], ascii_only(i["t"])[:46]))
            print("        props: %s" % ascii_only(i["p"])[:110])

        if a.dry:
            print("")
            print("--dry: stopped before checkout. Nothing ordered.")
            br.close(); return 0

        print("5. checkout")
        page.goto(ORIGIN + "/checkout",
                  wait_until="domcontentloaded", timeout=90000)
        page.wait_for_timeout(12000)
        fill(page, ['input[name="email"]', "#email"], c["email"])
        fill(page, ['input[name="firstName"]', "#TextField-firstName"], BUYER["first"])
        fill(page, ['input[name="lastName"]', "#TextField-lastName"], BUYER["last"])
        fill(page, ['input[name="address1"]', "#shipping-address1"], BUYER["address1"])
        fill(page, ['input[name="city"]'], BUYER["city"])
        fill(page, ['input[name="postalCode"]'], BUYER["zip"])
        fill(page, ['input[name="phone"]'], BUYER["phone"])
        select(page, 'select[name="countryCode"]', "US")
        select(page, 'select[name="zone"]', "OH")
        page.wait_for_timeout(6000)
        shot(page, "checkout")
        for code in CODES:
            apply_code(page, code)
        page.wait_for_timeout(5000)
        shot(page, "discounted")

        total = order_total(page)
        print("   total now: %s" % ("$%.2f" % total if total is not None else "?"))
        if total is None or total > 0.004:
            print("")
            print("   STOPPING BEFORE PAYMENT. The total is not $0.00, so this")
            print("   checkout wants real card details. No card is ever entered")
            print("   by this script - fix the discount code and re-run.")
            br.close(); return 1

        print("6. placing")
        print("   pay clicked: %s" % pay(page))
        page.wait_for_timeout(25000)
        shot(page, "thankyou")
        print("   confirmation reached: %s"
              % ("thank" in page.url or "/orders/" in page.url))
        br.close()

    print("")
    print("The watcher polls every 20s. Watch it with:")
    print("   Get-Content watch-orders.log -Tail 20 -Wait")
    return 0


if __name__ == "__main__":
    sys.exit(main())
