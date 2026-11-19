"""Answer the one question the Cart Transform design rests on.

    python qa_probe.py              # cart only - proves the merge, places nothing
    python qa_probe.py --order      # also places the order, so AutoDS can be read

The question
------------
After a `linesMerge`, does AutoDS read the merged PARENT line or the original
COMPONENT lines underneath it?

    parent     -> it buys the 2-pack. The Cart Transform design works.
    components -> it buys two singles and the merge achieves nothing.

Nothing else in the V10 fulfilment design gets built until this answers, because
the in-place order rewrite already died on exactly this class of unknown: live
test #1250 proved AutoDS does not re-read an edited order.

Two phases on purpose
---------------------
Phase 1 (default) configures the cart and reads `/cart.js`. If the merge did not
happen there is no point spending a test order, so the script stops and says so.
Phase 2 (`--order`) only runs once phase 1 has shown the merged parent.

The basket this reproduces
--------------------------
    B2G2F / 3XL / 1x Black + 1x Volcanic Ash + 2x Carbon

which BASKET-BOOK.csv resolves to

    1x Black [B0FVSMZC4W] | 1x Volcanic Ash [B0CBS4LKXJ] | 1x 2x Carbon [B0GYX635G9]
    $34.97, saving $4.99

The probe merges the two Carbon lines into CLX-V10-P2-TWO7-2XL, whose mapped
supplier item IS B0GYX635G9. So if AutoDS shows B0GYX635G9 it read the parent;
if it shows two B0CBT9R4FM singles it read the components.

Safety
------
- Every store request is tagged CelesteQAbot, so Shopify files this as a bot
  session and it never lands in the shopper numbers.
- The function no-ops unless the cart carries `_clx_ct_probe=1`, which only this
  script sets. A real shopper's cart cannot be merged by it.
- The function sets no price override, so it cannot move a total or create a
  balance.
- Pays nothing: a 100% off code plus a free shipping code. No card is entered.
  NOTE: as #1250 showed, a 100%-off product-class code suppresses the B2G2F
  automatic, so the LINE economics on this order will be wrong. That does not
  affect what this probe measures - which supplier item AutoDS buys - but do not
  read the per-line prices off this order as if they were real.
"""
import json, os, sys, time

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

PDP = ("https://celestelamour.com/products/"
       "ultrasculpt-high-waisted-tummy-control-leggings-v10-0")
SHOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "probe-shots")
os.makedirs(SHOT, exist_ok=True)

PAIRS = [("paid", "Black"), ("free", "Volcanic Ash"),
         ("paid2", "Carbon"), ("free2", "Carbon")]
SIZE = "3XL"
CODES = ["QAZERO-RW1118", "QASHIP-RW1118"]

COMPONENT_VARIANT = 45292180865075      # Carbon / 7/8 Length / 3XL
PARENT_VARIANT = 45395150471219         # CLX-V10-P2-TWO7-2XL -> B0GYX635G9

BUYER = {"email": "qa.probe.test@example.com", "first": "QA", "last": "ProbeTest",
         "address1": "1 Test Street", "city": "Columbus", "zip": "43085",
         "phone": "6145550123"}

step = [0]


def ascii_only(x):
    """This shell is cp1252; the storefront is full of arrows and trademarks."""
    return str(x).encode("ascii", "replace").decode("ascii")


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


def apply_code(page, code):
    for ctx in frames(page):
        for sel in ['input[name="reductions"]', 'input[name="discount"]',
                    "#checkout-discount-code", 'input[placeholder*="iscount"]']:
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


def pay(page):
    for ctx in frames(page):
        for sel in ["#checkout-pay-button",
                    'button:has-text("Pay now")',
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


def read_cart(page):
    """The whole cart, including nested lines if the transform fired."""
    return page.evaluate("""async () => {
      const r = await fetch('/cart.js', {headers:{'Accept':'application/json'}});
      const j = await r.json();
      return {count:j.item_count, total:j.total_price, attributes:j.attributes,
              items:j.items.map(i=>({
                 id:i.variant_id, q:i.quantity, price:i.price, line:i.line_price,
                 sku:i.sku, title:i.title, props:i.properties,
                 components:(i.line_level_discount_allocations!==undefined &&
                             i.item_components) ? i.item_components.map(c=>
                                ({id:c.variant_id, q:c.quantity, sku:c.sku})) : null,
                 rawKeys:Object.keys(i)}))};
    }""")


def set_probe_attribute(page):
    """The safety gate. Without this the function returns no operations."""
    return page.evaluate("""async () => {
      const r = await fetch('/cart/update.js', {
        method:'POST',
        headers:{'Content-Type':'application/json','Accept':'application/json'},
        body: JSON.stringify({attributes:{_clx_ct_probe:'1'}})
      });
      const j = await r.json();
      return {status:r.status, attributes:j.attributes, count:j.item_count};
    }""")


def read_state(page):
    return page.evaluate("""() => {
      const sel={};
      document.querySelectorAll('.clx-alo__sw.is-on').forEach(
         b=>{sel[b.dataset.clxCard]=b.dataset.clxColour;});
      const size=[...document.querySelectorAll('.pdp-size-btn.active')]
                 .map(b=>b.innerText.trim());
      const offer=[...document.querySelectorAll('.v10-offer-option input')]
                 .filter(i=>i.checked).map(i=>i.value);
      return {colours:sel, active:size, offer:offer};
    }""")


def describe(cart):
    print("   cart: %d items, total %s, attributes %s"
          % (cart["count"], cart["total"], ascii_only(cart["attributes"])))
    for i in cart["items"]:
        print("     variant %-16s x%-2d  %-10s %s"
              % (i["id"], i["q"], i["price"], ascii_only(i["title"])[:44]))
        if i.get("components"):
            for c in i["components"]:
                print("        component %-16s x%d  %s"
                      % (c["id"], c["q"], ascii_only(c.get("sku"))[:40]))


def verdict(cart):
    """Did the merge happen in the cart at all?"""
    tops = [int(i["id"]) for i in cart["items"]]
    merged = PARENT_VARIANT in tops
    loose = tops.count(COMPONENT_VARIANT)
    print("")
    print("   parent %s present in cart lines : %s" % (PARENT_VARIANT, merged))
    print("   loose Carbon component lines    : %d" % loose)
    if merged and loose == 0:
        print("   -> MERGE FIRED. The cart holds 3 top-level lines.")
        return True
    if not merged and loose >= 2:
        print("   -> MERGE DID NOT FIRE. Still 4 separate lines.")
        print("      Check: is the function deployed AND activated via")
        print("      cartTransformCreate? Deploying alone does nothing.")
        return False
    print("   -> UNEXPECTED SHAPE. Read the dump above before going further.")
    return False


def main():
    place_order = "--order" in sys.argv

    with sync_playwright() as p:
        br = p.chromium.launch(headless=True,
                               args=["--disable-blink-features=AutomationControlled"])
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

        print("2. arming the probe gate BEFORE anything is in the cart")
        # Set it first: the attribute write is itself a cart update, and every
        # later update re-runs the transform with the gate already open.
        armed = set_probe_attribute(page)
        print("   /cart/update.js -> %s  attributes=%s"
              % (armed["status"], ascii_only(armed["attributes"])))

        print("3. choosing the bundle")
        page.evaluate("""() => {
          const i=[...document.querySelectorAll('.v10-offer-option input')]
                  .find(x=>x.value==='2');
          if (i && !i.checked) { i.click(); }
        }""")
        page.wait_for_timeout(2500)

        for card, colour in PAIRS:
            ok = page.evaluate("""([card, colour]) => {
              const b=document.querySelector(
                '.clx-alo__sw[data-clx-card="'+card+'"][data-clx-colour="'+colour+'"]');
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
        print("   offer=%s  colours=%s  active=%s"
              % (st["offer"], ascii_only(st["colours"]), ascii_only(st["active"])))
        want = {c: v for c, v in PAIRS}
        got = {k: v for k, v in st["colours"].items() if k in want}
        if got != want:
            print("   STOPPING: colours are %s, wanted %s" % (got, want))
            br.close()
            return 1
        shot(page, "pdp-configured")

        print("4. add to cart")
        page.click(".pdp-main-atc-button")
        page.wait_for_timeout(7000)
        shot(page, "cart-drawer")

        print("5. re-arming the gate, then reading the cart")
        # Re-assert it: an add-to-cart can replace the cart's attribute set.
        armed = set_probe_attribute(page)
        print("   /cart/update.js -> %s  attributes=%s"
              % (armed["status"], ascii_only(armed["attributes"])))
        page.wait_for_timeout(3000)

        page.goto("https://celestelamour.com/cart",
                  wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(6000)
        shot(page, "cart-page")

        cart = read_cart(page)
        describe(cart)
        with open(os.path.join(SHOT, "cart.json"), "w", encoding="utf-8") as fh:
            json.dump(cart, fh, indent=1)
        merged = verdict(cart)

        if not place_order:
            print("")
            print("Phase 1 only. Nothing was ordered.")
            print("Run with --order once the merge above has fired.")
            br.close()
            return 0 if merged else 1

        if not merged:
            print("")
            print("REFUSING to place an order: the merge did not fire, so the")
            print("order would answer nothing. Fix the activation first.")
            br.close()
            return 1

        print("6. checkout")
        page.goto("https://celestelamour.com/checkout",
                  wait_until="domcontentloaded", timeout=90000)
        page.wait_for_timeout(12000)
        shot(page, "checkout-landing")

        fill(page, ['input[name="email"]', "#email"], BUYER["email"])
        fill(page, ['input[name="firstName"]', "#TextField-firstName"], BUYER["first"])
        fill(page, ['input[name="lastName"]', "#TextField-lastName"], BUYER["last"])
        fill(page, ['input[name="address1"]', "#shipping-address1"], BUYER["address1"])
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

        print("7. placing the order")
        placed = pay(page)
        print("   pay clicked: %s" % placed)
        page.wait_for_timeout(25000)
        shot(page, "thank-you")
        print("   reached confirmation: %s"
              % ("thank" in page.url or "/orders/" in page.url))
        print("   page says: %s" % ascii_only(page.evaluate(
            "document.body.innerText.slice(0,220).replace(/\\n+/g,' | ')")))
        br.close()

    print("")
    print("Now read the order in Shopify and the same order in AutoDS:")
    print("  B0GYX635G9 on one line  -> AutoDS read the PARENT. Design works.")
    print("  two B0CBT9R4FM singles  -> AutoDS read the COMPONENTS. Fall back")
    print("                             to the internal order.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
