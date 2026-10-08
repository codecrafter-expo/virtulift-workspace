"""Live/dev gift probe with a CelesteQAbot UA: build a US 6-Pack cart, open the bag and the review step, report
whether a free gift line appears; optionally plant a gift and check the review step sweeps it. Clears the cart."""
import asyncio, json, sys, harness as H
from playwright.async_api import async_playwright
THEME = sys.argv[1] if len(sys.argv) > 1 else "live"
BASE = "https://celestelamour.com"
Q = "" if THEME == "live" else "?preview_theme_id=%s" % THEME
SIX = [44945499914291, 44945500897331, 44945501552691, 44945500241971, 44945500569651, 44945499586611]  # US 6-Pack Top Seller @ L
GIFTS = {"44925205282867": "Belt Bag", "44925205315635": "Tote Bag"}
async def cart(pg):
    # read from the bare /cart.js document: theme pages run the bag router, which navigates away after cart writes
    await pg.goto(BASE + "/cart.js", wait_until="domcontentloaded")
    return await pg.evaluate("() => fetch('/cart.js', {headers: {Accept: 'application/json'}}).then(r => r.json())")
async def post(pg, path, body=None):
    await pg.goto(BASE + "/cart.js", wait_until="domcontentloaded")
    return await pg.evaluate("([p, b]) => fetch(p, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: b ? JSON.stringify(b) : undefined}).then(r => r.status)", [path, body])
def summ(c):
    return {"items": [(i["variant_id"], i["quantity"], i["final_line_price"]) for i in c["items"]], "total": c["total_price"],
            "gifts": [GIFTS[str(i["variant_id"])] for i in c["items"] if str(i["variant_id"]) in GIFTS]}
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(headless=True)
        opts = dict(H.VIEWPORTS["m"]); opts["user_agent"] += " " + H.QA_UA_TOKEN
        ctx = await b.new_context(**opts); pg = await ctx.new_page()
        await pg.goto(BASE + "/products/ultrasculpt-everyday-legging-b2g1f-49-95" + (Q + ("&" if Q else "?") + "no_popup=1"), wait_until="domcontentloaded")
        await pg.wait_for_timeout(2500)
        theme = await pg.evaluate("() => [Shopify.theme.id, Shopify.theme.role, navigator.userAgent.includes('CelesteQAbot')]")
        await post(pg, "/cart/clear.js")
        await post(pg, "/cart/add.js", {"items": [{"id": i, "quantity": 1} for i in SIX]})
        out = {"theme": theme, "after_add": summ(await cart(pg))}
        for view in ("halara", "review"):
            await pg.goto(BASE + "/cart" + (Q + "&" if Q else "?") + "view=" + view, wait_until="domcontentloaded")
            await pg.wait_for_timeout(12000)
            out["after_" + view] = summ(await cart(pg))
        if "--sweep" in sys.argv:   # plant a gift, then the review step should remove it
            await post(pg, "/cart/add.js", {"items": [{"id": 44925205282867, "quantity": 1}]})
            out["planted"] = summ(await cart(pg))
            await pg.goto(BASE + "/cart" + (Q + "&" if Q else "?") + "view=review", wait_until="domcontentloaded")
            await pg.wait_for_timeout(12000)
            out["after_review_sweep"] = summ(await cart(pg))
        await post(pg, "/cart/clear.js")
        out["cleared"] = (await cart(pg))["item_count"]
        print(json.dumps(out, indent=1))
        await b.close()
asyncio.run(main())
