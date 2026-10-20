# -*- coding: utf-8 -*-
"""Confirm on the PUBLISHED store that an orphan free pair no longer costs nothing, and
that an ordinary two-line offer cart is unchanged.

Uses this session's own cart and clears it at both ends. CelesteQAbot on every request.
"""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

LIVE_PDP = "https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95?no_popup=1"
CART = "https://celestelamour.com/cart"

BAG = ("() => {"
       " var t = document.body.innerText.split(String.fromCharCode(10)).join(' ');"
       " var i = t.indexOf('Total');"
       " var co = document.querySelector('.sb-cart__go, [data-sb-go]');"
       " return {isSbBag: !!document.querySelector('.sb-cart, [data-sb-cart]'),"
       "         totalArea: i > -1 ? t.slice(i, i + 30) : null,"
       "         checkout: co ? co.textContent.trim() : null}; }")


async def add(pg, items):
    try:
        await pg.evaluate(
            "async (items) => { await fetch('/cart/add.js', {method:'POST',"
            " headers:{'Content-Type':'application/json'},"
            " body: JSON.stringify({items: items})}); }", items)
    except Exception:
        pass
    await pg.wait_for_timeout(4500)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        await pg.goto(LIVE_PDP, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_timeout(5000)
        await pg.evaluate('async () => { await fetch("/cart/clear.js", {method:"POST"}); }')
        vid = await pg.evaluate(
            "async () => { const r = await fetch(location.pathname + '.js');"
            " const p = await r.json(); return p.variants.filter(v => v.available)[0].id; }")

        print("--- orphan free pair only (the broken state) ---")
        await add(pg, [{"id": vid, "quantity": 1,
                        "properties": {"_sb_pair": "2", "_sb_free": "1",
                                       "_sb_set": "liveguardtest", "_sb_offer": "b1g1f"}}])
        await pg.goto(CART, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_timeout(5500)
        print(json.dumps(await pg.evaluate(BAG), ensure_ascii=False))

        print("\n--- an ordinary two-line offer cart (must be unchanged) ---")
        await pg.evaluate('async () => { await fetch("/cart/clear.js", {method:"POST"}); }')
        await pg.goto(LIVE_PDP, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_timeout(4000)
        await add(pg, [
            {"id": vid, "quantity": 1,
             "properties": {"_sb_pair": "1", "_sb_set": "liveguardtest2", "_sb_offer": "b1g1f"}},
            {"id": vid, "quantity": 1,
             "properties": {"_sb_pair": "2", "_sb_free": "1",
                            "_sb_set": "liveguardtest2", "_sb_offer": "b1g1f"}}])
        await pg.goto(CART, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_timeout(5500)
        print(json.dumps(await pg.evaluate(BAG), ensure_ascii=False))

        await pg.evaluate('async () => { await fetch("/cart/clear.js", {method:"POST"}); }')
        print("\ncart cleared")
        await br.close()

asyncio.run(main())
