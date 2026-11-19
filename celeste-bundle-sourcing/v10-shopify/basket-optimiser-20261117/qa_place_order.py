"""Place a V10 bundle test order as a customer would, for a named test case.

    python qa_place_order.py --case A --dry      # configure the PDP, stop at cart
    python qa_place_order.py --case A            # place it
    python qa_place_order.py --case B

Two cases, chosen so neither one's optimal rewrite is just Walifrey singles -
the point is to exercise the pack path, which is where the saving and the risk
both live. Both are B3G3F / 2XL and neither substitutes a size, so if a line
comes back labelled anything other than 2XL something is wrong.

  A  1x Black + 1x Volcanic Ash + 3x Carbon + 1x Evening Red
     -> 1x 2x Carbon [B0GYX635G9] + 1x BK+VA+CB+ER [B0H989RV3T]
     $34.98, saving $23.96. TWO packs, no singles at all - the strongest test
     of the pack path, and it crosses two suppliers (Leafigure + CHRLEISURE).

  B  2x Black + 2x Carbon + 1x Evening Red + 1x Grass Grey Green
     -> 1x Black single + 1x 2x Carbon + 1x BK+ER+GG [B0F9P1PGLD]
     $41.97, saving $15.97. A single AND two packs across three suppliers
     (Walifrey + Leafigure + GYMGUN), so it tests the mixed path.

Between them the two cases touch all four suppliers and both pack families that
carry a 3-pack and a 4-pack.

Every store request is tagged CelesteQAbot, so Shopify files these as bot
sessions and they never land in the shopper numbers. Pays nothing: a 100% off
code plus free shipping, so no card details are entered at any point.

Read the pricing with care
--------------------------
As `#1250` showed, a 100%-off product-class code suppresses the bundle
automatic, because the store's combination settings will not let both apply. The
TOTAL will be right at $0.00 and the per-line economics will not be. That does
not affect what these tests are for - whether the rewrite fires and AutoDS buys
the right things - but do not read margin off these orders.
"""
import argparse, os, sys

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

PDP = ("https://celestelamour.com/products/"
       "ultrasculpt-high-waisted-tummy-control-leggings-v10-0")
SHOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "qa-shots")
os.makedirs(SHOT, exist_ok=True)

# card ids on the PDP, in slot order, for a 6-pair (B3G3F) bundle
CARDS = ["paid", "free", "paid2", "free2", "paid3", "free3"]

CASES = {
    "A": {"email": "qa.rewrite.test@example.com", "tier": "3", "size": "2XL",
          "colours": ["Black", "Volcanic Ash", "Carbon", "Carbon", "Carbon",
                      "Evening Red"],
          "expect": "1x 2x Carbon [B0GYX635G9] | 1x BK+VA+CB+ER [B0H989RV3T]  $34.98"},
    "B": {"email": "keitamory9923@gmail.com", "tier": "3", "size": "2XL",
          "colours": ["Black", "Black", "Carbon", "Carbon", "Evening Red",
                      "Grass Grey Green"],
          "expect": "1x 1x Black | 1x 2x Carbon | 1x BK+ER+GG [B0F9P1PGLD]  $41.97"},
}

# QAZERO-RW1118 was usageLimit 1 and #1250 consumed it, so case A's first run
# silently checked out at $162.94 and stalled on a card form. Shipping already
# shows Free on this checkout, so only the 100%-off code is needed.
CODES = ["QAZERO-RW1119"]
BUYER = {"first": "QA", "last": "BundleTest", "address1": "1 Test Street",
         "city": "Columbus", "zip": "43085", "phone": "6145550123"}

step = [0]


def ascii_only(x):
    return str(x).encode("ascii", "replace").decode("ascii")


def shot(page, name):
    step[0] += 1
    p = os.path.join(SHOT, "%s-%02d-%s.png" % (CASE, step[0], name))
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
                    el.click()
                    el.fill(value)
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
    """The checkout's TOTAL, as a float, or None.

    Read off the "Total" row by name. The first version took the last money
    value on the page, which is the pre-discount subtotal - so a checkout
    sitting at a correct $0.00 with the code applied and "no payment required"
    on screen was reported as $392.69 and refused. Grabbing whichever number is
    nearest is how a guard ends up blocking the thing it was meant to protect.
    """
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
    """Enter the code, press Apply, and CHECK it actually took.

    The first run of case A printed "applied" for a code that Shopify had
    already rejected - QAZERO-RW1118 was usageLimit 1 and #1250 had spent it -
    so the run sailed on to a card form at $162.94. Reporting success without
    reading the total back is the same class of mistake as trusting an AutoDS
    import that says "Completed". So this returns True only if the total moved.
    """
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
                # this checkout has an Apply button; Enter alone is not enough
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
    global CASE
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", choices=sorted(CASES), required=True)
    ap.add_argument("--dry", action="store_true",
                    help="configure and add to cart, but do not check out")
    a = ap.parse_args()
    CASE = a.case
    c = CASES[a.case]

    print("case %s  tier B%sG%sF  size %s  email %s"
          % (a.case, c["tier"], c["tier"], c["size"], c["email"]))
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

        print("2. offer tier")
        page.evaluate("""(tier) => {
          const i=[...document.querySelectorAll('.v10-offer-option input')]
                  .find(x=>x.value===tier);
          if (i && !i.checked) i.click();
        }""", c["tier"])
        page.wait_for_timeout(3000)

        print("3. colours")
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
            page.wait_for_timeout(1200)

        print("4. size")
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
                          .map(b=>b.innerText.trim()),
                  offer:[...document.querySelectorAll('.v10-offer-option input')]
                          .filter(i=>i.checked).map(i=>i.value)};
        }""")
        print("   state: offer=%s size=%s" % (st["offer"], ascii_only(st["active"])))
        want = dict(zip(CARDS, c["colours"]))
        got = {k: v for k, v in st["colours"].items() if k in want}
        if got != want:
            print("   STOPPING: colours are %s, wanted %s" % (ascii_only(got), ascii_only(want)))
            br.close(); return 1
        shot(page, "configured")

        print("5. add to cart")
        page.click(".pdp-main-atc-button")
        page.wait_for_timeout(7000)
        shot(page, "cart")
        cart = page.evaluate("""async () => {
          const j = await (await fetch('/cart.js',{headers:{Accept:'application/json'}})).json();
          return {n:j.item_count, total:j.total_price,
                  items:j.items.map(i=>({v:i.variant_id,q:i.quantity,t:i.title}))};
        }""")
        print("   cart: %d items, total %s" % (cart["n"], cart["total"]))
        for i in cart["items"]:
            print("     %s x%d  %s" % (i["v"], i["q"], ascii_only(i["t"])[:52]))

        if a.dry:
            print("")
            print("--dry: stopped before checkout. Nothing ordered.")
            br.close(); return 0

        print("6. checkout")
        page.goto("https://celestelamour.com/checkout",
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
            br.close()
            return 1

        print("7. placing")
        print("   pay clicked: %s" % pay(page))
        page.wait_for_timeout(25000)
        shot(page, "thankyou")
        print("   confirmation reached: %s"
              % ("thank" in page.url or "/orders/" in page.url))
        br.close()

    print("")
    print("Next: python watch_orders.py --once      (see the plan)")
    print("      python watch_orders.py --once --send   (apply it)")
    print("      then AutoDS Orders - the rewritten lines should appear mapped.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
