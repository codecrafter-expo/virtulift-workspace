"""Real-cart price check on the LIVE store with a CelesteQAbot UA (cleared after each case; no checkout)."""
import asyncio, json, harness as H
from playwright.async_api import async_playwright
BASE = "https://celestelamour.com"
US6 = [44945499914291, 44945500897331, 44945501552691, 44945500241971, 44945500569651, 44945499586611]
US3 = US6[:3]
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(headless=True)
        opts = dict(H.VIEWPORTS["d"]); opts["user_agent"] += " " + H.QA_UA_TOKEN
        ctx = await b.new_context(**opts); pg = await ctx.new_page()
        await pg.goto(BASE + "/cart.js", wait_until="domcontentloaded")
        async def run(name, ids, code=None):
            await pg.goto(BASE + "/cart.js", wait_until="domcontentloaded")
            await pg.evaluate("() => fetch('/cart/clear.js', {method: 'POST'})")
            await pg.evaluate("(ids) => fetch('/cart/add.js', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({items: ids.map(id => ({id, quantity: 1}))})})", ids)
            if code:
                await pg.goto(BASE + "/discount/%s?redirect=/cart.js" % code, wait_until="domcontentloaded")
            c = await pg.evaluate("() => fetch('/cart.js').then(r => r.json())")
            disc = sorted({a["discount_application"]["title"] for i in c["items"] for a in i.get("line_level_discount_allocations", [])})
            return {"case": name, "units": c["item_count"], "original": c["original_total_price"] / 100, "total": c["total_price"] / 100,
                    "line_discounts": disc, "cart_discounts": [d.get("title") for d in c.get("cart_level_discount_applications", [])]}
        res = [await run("US 6-Pack", US6), await run("US 6-Pack + FALLSALE", US6, "FALLSALE"), await run("US 3-Pack", US3)]
        await pg.goto(BASE + "/cart.js"); await pg.evaluate("() => fetch('/cart/clear.js', {method: 'POST'})")
        # drop the armed code so this session leaves nothing behind
        print(json.dumps(res, indent=1))
        await b.close()
asyncio.run(main())
