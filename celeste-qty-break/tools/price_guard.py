"""Price guard: build REAL carts on the LIVE store (CelesteQAbot UA, cleared after each case, never checks out) and
compare each total with what the pack pages advertise. Exit 1 on any mismatch.

Why it exists: on 2026-10-06 the Buy 2 Get 1 became a combining Shopify Function and the 6-Pack Bundle stacked with
it ($60.19 six-packs). Prices on this store are made by several discounts interacting, so check the CART, not the admin.

Covers BOTH pack pages (2026-10-08):
  pk   ultrasculpt-high-rise-pocket-legging-packs        XS-XL   $49.95/unit   6-Pack $159.95 via a fixed automatic
  pkp  ultrasculpt-plus-pocket-legging-packs             1X-4X   $34.95/unit   6-Pack $139.80 via B2G1F ALONE

Expected totals are DERIVED at run time, never typed in. For every page: that product's live unit price
(/products/<handle>.js) and the 6-Pack price the page itself shows (the widget root's data-six-price). So a store-wide
price change (10/06: $49.90 -> $49.95) does not raise false alarms, while a 6-Pack that no longer rings up at the
page's own price still fails - which is what happened that day: the 6-Pack Bundle was sized for $49.90 and the cart
charged $160.19 against $159.99.

The plus page is the interesting case: 6 units x $34.95 under Buy-2-Get-1-Free already costs 4 x $34.95 = $139.80, so
its advertised 6-Pack needs NO plus-specific discount object. That makes the expectation self-checking - the bundle
term (4 x unit - six) comes out at zero - and the plus cases additionally assert that no "Bundle"/"Pack" discount
title appears in the cart. If somebody later creates a deeper plus bundle, these cases fail until the page's
data-six-price and this model are brought back into agreement.

    python tools/price_guard.py            # all cases
    python tools/price_guard.py --quick    # the two pack pages' tiers only
"""
import celeste_qa_ua  # noqa: F401  (CelesteQAbot on every store request)
import asyncio, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "audit"))
import harness as H                                     # noqa: E402  (UA token + viewports + theme ids)
from playwright.async_api import async_playwright       # noqa: E402

BASE = "https://celestelamour.com"

# --- the two pack pages (the only products a pack-page bundle can apply to) -----------------------------------
# six colours at one size/length each, so a cart of N units is N real lines the way a shopper would build it.
PK = [44977043898419, 44977045700659, 44977046356019, 44977045045299, 44977045372979, 44977044717619]   # XS-XL copy @ L
PKP = [44996929224755, 44996930142259, 44996930371635, 44996930601011, 44996929912883, 44996928995379]   # plus copy @ 2X, 7/8
PACK_PAGES = {
    "pk":  {"handle": "ultrasculpt-high-rise-pocket-legging-packs", "label": "Pack page", "variants": PK},
    "pkp": {"handle": "ultrasculpt-plus-pocket-legging-packs", "label": "Plus pack page", "variants": PKP},
}
# --- the original listed PDPs: their own pricing, Buy 2 Get 1 only, no pack bundle ----------------------------
US = [44945499914291, 44945500897331, 44945501552691, 44945500241971, 44945500569651, 44945499586611]   # UltraSculpt @ L
SC = [44935878377523, 44935879098419, 44935878836275]                                                   # Sculpt Scrunch
PLAIN = {
    "us": {"handle": "ultrasculpt-everyday-legging-b2g1f-49-95", "variants": US},
    "sc": {"handle": "lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings",
           "variants": SC},
}
HANDLES = dict([(k, v["handle"]) for k, v in PACK_PAGES.items()] + [(k, v["handle"]) for k, v in PLAIN.items()])
VARIANTS = dict([(k, v["variants"]) for k, v in PACK_PAGES.items()] + [(k, v["variants"]) for k, v in PLAIN.items()])
PCT = 20
NO_PACK_DISCOUNT = ("bundle", "pack")   # discount titles that must NOT appear on a plus-only cart


def lines(*pairs):
    out = {}
    for ids, n in pairs:
        for k in range(n):
            vid = ids[k % len(ids)]
            out[vid] = out.get(vid, 0) + 1
    return [{"id": v, "quantity": q} for v, q in out.items()]


# Each case: (name, cart lines, code, units per product key, discount titles that must be absent).
CASES = [
    # ---- the XS-XL pack page: Buy 2 Get 1 plus a fixed 6-Pack Bundle automatic scoped to that product
    ("Pack page 3-Pack", lines((PK, 3)), None, {"pk": 3}, ()),
    ("Pack page 6-Pack", lines((PK, 6)), None, {"pk": 6}, ()),
    ("Pack page 6-Pack + FALLSALE", lines((PK, 6)), "FALLSALE", {"pk": 6}, ()),
    ("Pack page 3-Pack + FALLSALE", lines((PK, 3)), "FALLSALE", {"pk": 3}, ()),
    ("Pack page 4", lines((PK, 4)), None, {"pk": 4}, ()),
    ("Pack page 5", lines((PK, 5)), None, {"pk": 5}, ()),
    ("Pack page 7", lines((PK, 7)), None, {"pk": 7}, ()),
    ("Pack page 6 + Scrunch 3", lines((PK, 6), (SC, 3)), None, {"pk": 6, "sc": 3}, ()),
    ("Pack page 12 (6-Pack price once per order - known limit)", lines((PK, 12)), None, {"pk": 12}, ()),
    # ---- the 1X-4X plus pack page: the SAME advertised ladder, paid by Buy 2 Get 1 with no bundle at all
    ("Plus pack 2 (no discount yet - B2G1F needs three)", lines((PKP, 2)), None, {"pkp": 2}, NO_PACK_DISCOUNT),
    ("Plus pack 3-Pack", lines((PKP, 3)), None, {"pkp": 3}, NO_PACK_DISCOUNT),
    ("Plus pack 6-Pack (B2G1F alone must reach the page's price)", lines((PKP, 6)), None, {"pkp": 6}, NO_PACK_DISCOUNT),
    ("Plus pack 6-Pack + FALLSALE", lines((PKP, 6)), "FALLSALE", {"pkp": 6}, NO_PACK_DISCOUNT),
    ("Plus pack 3-Pack + FALLSALE", lines((PKP, 3)), "FALLSALE", {"pkp": 3}, NO_PACK_DISCOUNT),
    ("Plus pack 4", lines((PKP, 4)), None, {"pkp": 4}, NO_PACK_DISCOUNT),
    ("Plus pack 5", lines((PKP, 5)), None, {"pkp": 5}, NO_PACK_DISCOUNT),
    ("Plus pack 7", lines((PKP, 7)), None, {"pkp": 7}, NO_PACK_DISCOUNT),
    ("Plus pack 12 (B2G1F only, so no once-per-order limit)", lines((PKP, 12)), None, {"pkp": 12}, NO_PACK_DISCOUNT),
    ("Plus pack 6 + Scrunch 3", lines((PKP, 6), (SC, 3)), None, {"pkp": 6, "sc": 3}, NO_PACK_DISCOUNT),
    # both pack pages in one cart: the XS-XL bundle must apply to its own product and not reach the plus lines
    ("Pack page 6 + Plus pack 6", lines((PK, 6), (PKP, 6)), None, {"pk": 6, "pkp": 6}, ()),
    # ---- the ORIGINAL UltraSculpt and Sculpt Scrunch: original pricing, Buy 2 Get 1 only (no 6-Pack Bundle)
    ("Original UltraSculpt 3", lines((US, 3)), None, {"us": 3}, ()),
    ("Original UltraSculpt 6 (no 6-Pack Bundle)", lines((US, 6)), None, {"us": 6}, ()),
    ("Original UltraSculpt 6 + FALLSALE", lines((US, 6)), "FALLSALE", {"us": 6}, ()),
    ("Sculpt Scrunch 3", lines((SC, 3)), None, {"sc": 3}, ()),
    ("Sculpt Scrunch 6", lines((SC, 6)), None, {"sc": 6}, ()),
    ("Sculpt Scrunch 6 + FALLSALE", lines((SC, 6)), "FALLSALE", {"sc": 6}, ()),
    ("Original UltraSculpt 3 + Scrunch 3", lines((US, 3), (SC, 3)), None, {"us": 3, "sc": 3}, ()),
]

QUICK = {"Pack page 3-Pack", "Pack page 6-Pack", "Pack page 6-Pack + FALLSALE",
         "Plus pack 3-Pack", "Plus pack 6-Pack (B2G1F alone must reach the page's price)", "Plus pack 6-Pack + FALLSALE",
         "Pack page 6 + Plus pack 6", "Original UltraSculpt 6 (no 6-Pack Bundle)", "Sculpt Scrunch 6"}


def expected(units, code, unit, six):
    """cents. Buy 2 Get 1 Free is per product (every third unit free); each pack page's own 6-Pack price replaces
    four units' worth once per order on 6+ of that page's units - a term that is ZERO for a page whose advertised
    6-Pack is exactly what B2G1F already gives (the plus page). FALLSALE is ORDER class and comes off last, with
    the cents floored, the way Shopify applies it."""
    paid = lambda n: n - n // 3
    total = sum(paid(n) * unit[k] for k, n in units.items())
    for k in PACK_PAGES:
        if units.get(k, 0) >= 6:
            total -= 4 * unit[k] - six[k]
    if code == "FALLSALE":
        total -= total * PCT // 100
    return total


async def read_six(browser, opts, key):
    """The 6-Pack price the page itself advertises. Read from the published theme when it renders the widget, and
    otherwise from the dev theme - the plus template is not on live yet, and a guard that silently skipped the page
    would be worse than one that says where it looked. Each read gets its own context: ?preview_theme_id= pins the
    session to that theme, so it must never be reused for a cart."""
    handle = PACK_PAGES[key]["handle"]
    for where, url in (("live", "%s/products/%s?no_popup=1" % (BASE, handle)),
                       ("dev %d" % H.DEV_THEME, "%s/products/%s?preview_theme_id=%d&no_popup=1" % (BASE, handle, H.DEV_THEME))):
        ctx = await browser.new_context(**opts)
        pg = await ctx.new_page()
        try:
            await pg.goto(url, wait_until="domcontentloaded", timeout=90000)
            await pg.wait_for_timeout(2500)
            six = await pg.evaluate("""() => { const r = document.querySelector('[data-clx-pk]');
              return r ? parseInt(r.getAttribute('data-six-price'), 10) : null; }""")
            role = await pg.evaluate("() => window.Shopify && Shopify.theme && Shopify.theme.role")
        finally:
            await ctx.close()
        if six:
            return six, where, role
    return None, "nowhere", None


async def main():
    quick = "--quick" in sys.argv
    fails = 0
    async with async_playwright() as pw:
        b = await pw.chromium.launch(headless=True)
        opts = dict(H.VIEWPORTS["d"])
        opts["user_agent"] += " " + H.QA_UA_TOKEN

        ctx = await b.new_context(**opts)
        pg = await ctx.new_page()
        unit = {}
        for k, h in HANDLES.items():
            await pg.goto(BASE + "/products/%s.js" % h, wait_until="domcontentloaded")
            unit[k] = await pg.evaluate("() => JSON.parse(document.body.innerText).variants[0].price")
        await ctx.close()

        six, src = {}, {}
        for k in PACK_PAGES:
            six[k], src[k], role = await read_six(b, opts, k)
            if not six[k]:
                print("FAIL could not read the 6-Pack price from either theme's %s page" % PACK_PAGES[k]["label"])
                await b.close()
                return 1
            print("%-15s %-46s unit %s  6-Pack %s  (read from the %s theme, role %s)"
                  % (k, PACK_PAGES[k]["handle"], "$%.2f" % (unit[k] / 100), "$%.2f" % (six[k] / 100), src[k], role))
        print("%-15s %s" % ("singles", ", ".join("%s $%.2f" % (k, unit[k] / 100) for k in PLAIN)))
        for k in PACK_PAGES:
            note = "= 4 units, so Buy 2 Get 1 alone pays for it" if six[k] == 4 * unit[k] \
                else "= 4 units - $%.2f, so a fixed automatic has to pay the difference" % ((4 * unit[k] - six[k]) / 100)
            print("%-15s 6-Pack $%.2f %s" % ("", six[k] / 100, note))
        print()

        for name, items, code, units, forbid in CASES:
            if quick and name not in QUICK:
                continue
            want = expected(units, code, unit, six) / 100
            ctx = await b.new_context(**opts)        # fresh context = fresh cart, no code carried over
            pg = await ctx.new_page()
            await pg.goto(BASE + "/cart.js", wait_until="domcontentloaded")
            st = await pg.evaluate("""(it) => fetch('/cart/add.js', {method: 'POST', headers: {'Content-Type': 'application/json'},
              body: JSON.stringify({items: it})}).then(r => r.status)""", items)
            if code:
                await pg.goto(BASE + "/discount/%s?redirect=/cart.js" % code, wait_until="domcontentloaded")
            c = await pg.evaluate("() => fetch('/cart.js').then(r => r.json())")
            got = c["total_price"] / 100
            discs = sorted({a["discount_application"]["title"] for i in c["items"] for a in i.get("line_level_discount_allocations", [])}
                           | {d.get("title") for d in c.get("cart_level_discount_applications", [])})
            bad = [d for d in discs if d and any(w in d.lower() for w in forbid) and d != code]
            ok = st == 200 and abs(got - want) < 0.005 and not bad
            fails += not ok
            print("%-4s %-58s units %2d  cart $%7.2f  expected $%7.2f  [%s]%s"
                  % ("PASS" if ok else "FAIL", name, c["item_count"], got, want, ", ".join(d for d in discs if d),
                     "" if not bad else "  UNEXPECTED DISCOUNT: " + ", ".join(bad)))
            await pg.evaluate("() => fetch('/cart/clear.js', {method: 'POST'})")
            await ctx.close()
            time.sleep(1.5)
        await b.close()
    print("\n%s - %d failure(s)" % ("ALL PASS" if not fails else "PRICE MISMATCH", fails))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
