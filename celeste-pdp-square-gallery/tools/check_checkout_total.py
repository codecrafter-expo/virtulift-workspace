# -*- coding: utf-8 -*-
"""Take a two-pair cart to the checkout's FIRST step and read the order summary.

Reads only. Nothing is typed into the checkout - no email, no address, no payment - and no
order is placed; the page is left as an abandoned checkout, which is what any shopper who
closes the tab leaves behind. The cart is cleared afterwards. CelesteQAbot on every request.

    python tools/check_checkout_total.py
"""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

CASES = [
    ("V3 preview duplicate", "ultrasculpt-high-waisted-tummy-control-leggings-v3-0"),
    ("live everyday legging", "ultrasculpt-everyday-legging-b2g1f-49-95"),
]

SUMMARY = ("() => {"
           " var pick = function (re) { var m = document.body.innerText.match(re);"
           "   return m ? m[0].replace(/\s+/g, ' ').trim() : null; };"
           " var t = document.body.innerText.split(String.fromCharCode(10))"
           "   .map(function (x) { return x.trim(); }).filter(Boolean);"
           " var keep = t.filter(function (l) {"
           "   return /subtotal|discount|shipping|total|free|saving/i.test(l) && l.length < 60; });"
           " return {url: location.href.slice(0, 70), lines: keep.slice(0, 18)}; }")


async def run(pg, label, handle):
    await pg.goto("https://celestelamour.com/products/%s?no_popup=1" % handle,
                  wait_until="domcontentloaded", timeout=120000)
    await pg.wait_for_timeout(5000)
    await pg.evaluate('async () => { await fetch("/cart/clear.js", {method:"POST"}); }')
    vid = await pg.evaluate(
        "async () => { const r = await fetch(location.pathname + '.js');"
        " const p = await r.json(); return p.variants.filter(v => v.available)[0].id; }")
    try:
        await pg.evaluate(
            "async (id) => { await fetch('/cart/add.js', {method:'POST',"
            " headers:{'Content-Type':'application/json'}, body: JSON.stringify({items:["
            " {id:id, quantity:1, properties:{_sb_pair:'1', _sb_set:'checktotal',"
            "  _sb_offer:'b1g1f'}},"
            " {id:id, quantity:1, properties:{_sb_pair:'2', _sb_free:'1',"
            "  _sb_set:'checktotal', _sb_offer:'b1g1f'}}]})}); }", vid)
    except Exception:
        pass
    await pg.wait_for_timeout(4500)
    cart = await pg.evaluate('async () => (await fetch("/cart.js")).json()')
    print("\n=== %s" % label)
    print("  cart.js : $%.2f over %d lines, total_discount $%.2f"
          % (cart["total_price"] / 100.0, len(cart["items"]),
             cart.get("total_discount", 0) / 100.0))

    await pg.goto("https://celestelamour.com/checkout", wait_until="domcontentloaded",
                  timeout=120000)
    await pg.wait_for_timeout(9000)
    print("  checkout:", json.dumps(await pg.evaluate(SUMMARY), ensure_ascii=False))
    await pg.goto("https://celestelamour.com/cart", wait_until="domcontentloaded",
                  timeout=120000)
    await pg.evaluate('async () => { await fetch("/cart/clear.js", {method:"POST"}); }')


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 420, "height": 900})
        pg = await ctx.new_page()
        for label, handle in CASES:
            try:
                await run(pg, label, handle)
            except Exception as e:
                print("\n=== %s FAILED: %s" % (label, str(e)[:180]))
        await br.close()

asyncio.run(main())
