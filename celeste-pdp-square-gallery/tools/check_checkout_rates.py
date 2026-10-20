# -*- coding: utf-8 -*-
"""What rates does a real cart actually get offered? Asks the storefront, not the admin.

Builds a one-pair cart (under $75, the case the old $4.99 rate used to catch) and a
two-pair cart, and reads /cart/shipping_rates.json for a US address. Clears the cart after.
"""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

URL = ("https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0"
       "?preview_theme_id=146535022643&no_popup=1")
ADDR = ("shipping_address%5Bzip%5D=10451&shipping_address%5Bcountry%5D=United+States"
        "&shipping_address%5Bprovince%5D=New+York")


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        await pg.goto(URL, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_selector("[data-clx-pair]", timeout=45000)
        await pg.wait_for_timeout(4000)
        vid = await pg.evaluate(
            "() => { const sid = document.querySelector('[data-clx-pair]')"
            ".getAttribute('data-section-id');"
            " return JSON.parse(document.getElementById('ProductJson-' + sid).textContent)"
            ".find(v => v.available).id; }")

        for label, qty in (("one pair  (was $4.99 territory)", 1), ("two pairs (over $75)", 2)):
            await pg.evaluate('async () => { await fetch("/cart/clear.js", {method:"POST"}); }')
            try:
                await pg.evaluate(
                    "async ({id, qty}) => { await fetch('/cart/add.js', {method:'POST',"
                    " headers:{'Content-Type':'application/json'},"
                    " body: JSON.stringify({items:[{id:id, quantity:qty}]})}); }",
                    {"id": vid, "qty": qty})
            except Exception:
                pass          # the store-wide router sends the page to /cart mid-call
            await pg.wait_for_timeout(5000)
            cart = await pg.evaluate('async () => (await fetch("/cart.js")).json()')
            rates = await pg.evaluate(
                "async (q) => (await fetch('/cart/shipping_rates.json?' + q)).json()", ADDR)
            print("\n== %s   cart total $%.2f" % (label, cart["total_price"] / 100.0))
            for r in (rates.get("shipping_rates") or []):
                print("   %-34s $%s" % (r["name"][:34], r["price"]))
            if not rates.get("shipping_rates"):
                print("   %s" % json.dumps(rates)[:200])

        await pg.evaluate('async () => { await fetch("/cart/clear.js", {method:"POST"}); }')
        await br.close()

asyncio.run(main())
