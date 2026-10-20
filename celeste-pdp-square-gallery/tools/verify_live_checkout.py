# -*- coding: utf-8 -*-
"""Two pairs through the LIVE V3 page, the way a shopper does it, as far as the
checkout's first step. Reads totals. Places no order and types nothing.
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
  return {total: c.total_price, discount: c.total_discount, count: c.item_count,
          lines: c.items.map(function (i) {
            return {title: i.product_title.slice(0, 34), qty: i.quantity,
                    line: i.final_line_price,
                    disc: (i.discounts || []).map(function (d) { return d.title; })};
          })};
}"""

SUMMARY = """() => {
  var t = (document.body.innerText || '').split(String.fromCharCode(10));
  var keep = [];
  for (var i = 0; i < t.length; i++) {
    var s = t[i].trim();
    if (!s) continue;
    if (/Subtotal|Total|Discount|Shipping|Free|\$/.test(s)) keep.push(s);
  }
  return keep.slice(0, 26);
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
        btn = await pg.query_selector("[data-clx-atc]")
        print("button reads:", (await btn.inner_text()).replace("\n", " "))
        await btn.scroll_into_view_if_needed()
        await btn.click()
        await pg.wait_for_timeout(7000)

        c = await pg.evaluate(CART)
        print("\ncart after Add to Bag:")
        print("  %d item(s), total $%.2f, discount $%.2f"
              % (c["count"], c["total"] / 100.0, c["discount"] / 100.0))
        for l in c["lines"]:
            print("    %-34s x%d  $%.2f   %s"
                  % (l["title"], l["qty"], l["line"] / 100.0, ", ".join(l["disc"]) or "-"))

        await pg.goto("https://celestelamour.com/checkout",
                      wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_timeout(9000)
        print("\ncheckout first step:")
        for s in await pg.evaluate(SUMMARY):
            print("   ", s)
        await pg.screenshot(path="shots/live_checkout.png", full_page=False)
        await pg.evaluate('async () => { await fetch("/cart/clear.js", {method:"POST"}); }')
        await br.close()


asyncio.run(main())
