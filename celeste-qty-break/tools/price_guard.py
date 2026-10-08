"""Price guard: build REAL carts on the LIVE store (CelesteQAbot UA, cleared after each case, never checks out) and
compare each total with what the pack widget advertises. Exit 1 on any mismatch.

Why it exists: on 2026-10-06 the Buy 2 Get 1 became a combining Shopify Function and the 6-Pack Bundle stacked with
it ($60.19 six-packs). Prices on this store are made by several discounts interacting, so check the CART, not the admin.

Expected totals are DERIVED at run time, not typed in: each product's live unit price (/products/<handle>.js) and the
6-Pack price the pack page itself shows (the widget root's data-six-price). So a store-wide price change (10/06: $49.90
-> $49.95) does not raise false alarms, while a 6-Pack that no longer rings up at the page's price still fails - which
is what happened that day: the 6-Pack Bundle was sized for $49.90 and the cart charged $160.19 against $159.99.

    python tools/price_guard.py            # all cases
    python tools/price_guard.py --quick    # the pack tiers only
"""
import celeste_qa_ua  # noqa: F401  (CelesteQAbot on every store request)
import asyncio, json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "audit"))
import harness as H                                     # noqa: E402  (UA token + viewports)
from playwright.async_api import async_playwright       # noqa: E402

BASE = "https://celestelamour.com"
US = [44945499914291, 44945500897331, 44945501552691, 44945500241971, 44945500569651, 44945499586611]   # UltraSculpt, 6 colours @ L
SC = [44935878377523, 44935879098419, 44935878836275]                                                   # Sculpt Scrunch
PK = [44977043898419, 44977045700659, 44977046356019, 44977045045299, 44977045372979, 44977044717619]   # the pack page (copy of UltraSculpt), same 6 colours @ L
def lines(*pairs):
    out = {}
    for ids, n in pairs:
        for k in range(n):
            vid = ids[k % len(ids)]; out[vid] = out.get(vid, 0) + 1
    return [{"id": v, "quantity": q} for v, q in out.items()]
# expected = what the pack page promises, at today's unit prices: Buy 2 Get 1 per product (every 3rd free), the
# 6-Pack Bundle once per order on 6+ pack-page units (sized so 6 units = the page's 6-Pack price), FALLSALE 20% of the
# discounted subtotal with the cents floored. Each case: (name, cart lines, code, units per product).
CASES = [
    # the pack page (the only page with the True Classic pack widget; the only product the 6-Pack Bundle applies to)
    ("Pack page 3-Pack", lines((PK, 3)), None, {"pk": 3}),
    ("Pack page 6-Pack", lines((PK, 6)), None, {"pk": 6}),
    ("Pack page 6-Pack + FALLSALE", lines((PK, 6)), "FALLSALE", {"pk": 6}),
    ("Pack page 3-Pack + FALLSALE", lines((PK, 3)), "FALLSALE", {"pk": 3}),
    ("Pack page 4", lines((PK, 4)), None, {"pk": 4}),
    ("Pack page 5", lines((PK, 5)), None, {"pk": 5}),
    ("Pack page 7", lines((PK, 7)), None, {"pk": 7}),
    ("Pack page 6 + Scrunch 3", lines((PK, 6), (SC, 3)), None, {"pk": 6, "sc": 3}),
    ("Pack page 12 (6-Pack price once per order - known limit)", lines((PK, 12)), None, {"pk": 12}),
    # the ORIGINAL UltraSculpt and Sculpt Scrunch: original pricing, Buy 2 Get 1 only (no 6-Pack Bundle)
    ("Original UltraSculpt 3", lines((US, 3)), None, {"us": 3}),
    ("Original UltraSculpt 6 (no 6-Pack Bundle)", lines((US, 6)), None, {"us": 6}),
    ("Original UltraSculpt 6 + FALLSALE", lines((US, 6)), "FALLSALE", {"us": 6}),
    ("Sculpt Scrunch 3", lines((SC, 3)), None, {"sc": 3}),
    ("Sculpt Scrunch 6", lines((SC, 6)), None, {"sc": 6}),
    ("Sculpt Scrunch 6 + FALLSALE", lines((SC, 6)), "FALLSALE", {"sc": 6}),
    ("Original UltraSculpt 3 + Scrunch 3", lines((US, 3), (SC, 3)), None, {"us": 3, "sc": 3}),
]
HANDLES = {"pk": "ultrasculpt-high-rise-pocket-legging-packs", "us": "ultrasculpt-everyday-legging-b2g1f-49-95",
           "sc": "lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings"}
PCT = 20


def expected(units, code, unit, six):
    """cents"""
    paid = lambda n: n - n // 3
    total = sum(paid(n) * unit[k] for k, n in units.items())
    if units.get("pk", 0) >= 6:
        total -= 4 * unit["pk"] - six            # the bundle: 6 pack-page units ring up at the page's 6-Pack price
    if code == "FALLSALE":
        total -= total * PCT // 100
    return total


QUICK = {"Pack page 3-Pack", "Pack page 6-Pack", "Pack page 6-Pack + FALLSALE", "Original UltraSculpt 6 (no 6-Pack Bundle)", "Sculpt Scrunch 6"}


async def main():
    quick = "--quick" in sys.argv
    fails = 0
    async with async_playwright() as pw:
        b = await pw.chromium.launch(headless=True)
        opts = dict(H.VIEWPORTS["d"]); opts["user_agent"] += " " + H.QA_UA_TOKEN
        ctx = await b.new_context(**opts)
        pg = await ctx.new_page()
        unit = {}
        for k, h in HANDLES.items():
            await pg.goto(BASE + "/products/%s.js" % h, wait_until="domcontentloaded")
            unit[k] = await pg.evaluate("() => JSON.parse(document.body.innerText).variants[0].price")
        await pg.goto(BASE + "/products/%s?no_popup=1" % HANDLES["pk"], wait_until="domcontentloaded")
        six = await pg.evaluate("() => { const r = document.querySelector('[data-clx-pk]'); return r ? parseInt(r.getAttribute('data-six-price'), 10) : null; }")
        theme = await pg.evaluate("() => window.Shopify && Shopify.theme && Shopify.theme.role")
        await ctx.close()
        if not six:
            print("FAIL could not read the 6-Pack price from the pack page"); return 1
        print("unit prices %s | pack page 6-Pack $%.2f (theme %s)" % (", ".join("%s $%.2f" % (k, v / 100) for k, v in unit.items()), six / 100, theme))
        print()
        for name, items, code, units in CASES:
            if quick and name not in QUICK:
                continue
            want = expected(units, code, unit, six) / 100
            ctx = await b.new_context(**opts)        # fresh context = fresh cart, no code carried over
            pg = await ctx.new_page()
            await pg.goto(BASE + "/cart.js", wait_until="domcontentloaded")
            st = await pg.evaluate("(it) => fetch('/cart/add.js', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({items: it})}).then(r => r.status)", items)
            if code:
                await pg.goto(BASE + "/discount/%s?redirect=/cart.js" % code, wait_until="domcontentloaded")
            c = await pg.evaluate("() => fetch('/cart.js').then(r => r.json())")
            got = c["total_price"] / 100
            ok = st == 200 and abs(got - want) < 0.005
            fails += not ok
            discs = sorted({a["discount_application"]["title"] for i in c["items"] for a in i.get("line_level_discount_allocations", [])}
                           | {d.get("title") for d in c.get("cart_level_discount_applications", [])})
            print("%-4s %-50s units %2d  cart $%7.2f  expected $%7.2f  [%s]" % ("PASS" if ok else "FAIL", name, c["item_count"], got, want, ", ".join(discs)))
            await pg.evaluate("() => fetch('/cart/clear.js', {method: 'POST'})")
            await ctx.close()
            time.sleep(1.5)
        await b.close()
    print("\n%s - %d failure(s)" % ("ALL PASS" if not fails else "PRICE MISMATCH", fails))
    return 1 if fails else 0

if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
