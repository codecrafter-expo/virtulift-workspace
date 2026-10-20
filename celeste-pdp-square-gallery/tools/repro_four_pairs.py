# -*- coding: utf-8 -*-
"""Reproduce the bag that showed four leggings for $49.95 and read what checkout charges.

Nothing is ordered. The cart is cleared at the start and at the end.
"""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json, time  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

URL = ("https://celestelamour.com/products/"
       "ultrasculpt-high-waisted-tummy-control-leggings-v3-0?no_popup=1&cb=%d")

CART = """async () => {
  var c = await (await fetch('/cart.js')).json();
  return {count: c.item_count, total: c.total_price, discount: c.total_discount,
          lines: c.items.map(function (i) {
            var p = i.properties || {};
            return {title: (i.variant_title || ''), qty: i.quantity,
                    line: i.final_line_price, orig: i.original_line_price,
                    set: p._sb_set || '', pair: p._sb_pair || '', free: p._sb_free || '',
                    disc: (i.discounts || []).map(function (d) { return d.title; })};
          })};
}"""

PICK = """(c) => {
  var b = Array.from(document.querySelectorAll('[data-clx-card="paid"]'))
    .find(function (x) { return x.getAttribute('data-clx-colour') === c; });
  if (b) b.click();
}"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        await pg.goto(URL % int(time.time()), wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_selector("[data-clx-atc]", timeout=60000)
        await pg.wait_for_timeout(7000)
        await pg.evaluate('async () => { await fetch("/cart/clear.js", {method:"POST"}); }')
        await pg.evaluate("""() => { var b = document.querySelector(
            '.pdp-size-option-block .pdp-size-btn:not([disabled])'); if (b) b.click(); }""")
        await pg.wait_for_timeout(2000)

        # The shopper adds, lands on /cart, goes back, changes colour, adds again.
        # That round trip is the point: Add to Bag NAVIGATES, so every repeat visit
        # starts a fresh page with a fresh pair.
        for n, colour in enumerate(("Black", "Volcanic Ash", "Carbon")):
            if n:
                await pg.goto(URL % int(time.time()),
                              wait_until="domcontentloaded", timeout=120000)
                await pg.wait_for_selector("[data-clx-atc]", timeout=60000)
                await pg.wait_for_timeout(6000)
                await pg.evaluate("""() => { var b = document.querySelector(
                    '.pdp-size-option-block .pdp-size-btn:not([disabled])');
                    if (b) b.click(); }""")
                await pg.wait_for_timeout(2000)
            await pg.evaluate(PICK, colour)
            await pg.wait_for_timeout(2500)
            btn = await pg.query_selector("[data-clx-atc]")
            if not btn:
                print("   (no add button on this page - already on %s)" % pg.url)
                continue
            await btn.scroll_into_view_if_needed()
            await btn.click()
            await pg.wait_for_timeout(7000)
            c = await pg.evaluate(CART)
            print("after adding %-13s items %d  total $%.2f"
                  % (colour, c["count"], c["total"] / 100.0))

        c = await pg.evaluate(CART)
        print("\nfinal bag: %d items, cart.js total $%.2f, discount $%.2f"
              % (c["count"], c["total"] / 100.0, c["discount"] / 100.0))
        for l in c["lines"]:
            print("   %-28s x%d  $%6.2f (was $%6.2f)  set=%s pair=%s free=%s  %s"
                  % (l["title"][:28], l["qty"], l["line"] / 100.0, l["orig"] / 100.0,
                     l["set"][:10], l["pair"], l["free"], ", ".join(l["disc"]) or "-"))

        await pg.goto("https://celestelamour.com/checkout",
                      wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_timeout(9000)
        t = (await pg.evaluate("() => document.body.innerText")).split("\n")
        keep = [s.strip() for s in t if s.strip() and
                ("Total" in s or "Subtotal" in s or "$" in s or "Discount" in s)]
        print("\ncheckout says:")
        for s in keep[:14]:
            print("   ", s)
        await pg.evaluate('async () => { await fetch("/cart/clear.js", {method:"POST"}); }')
        await br.close()


asyncio.run(main())
