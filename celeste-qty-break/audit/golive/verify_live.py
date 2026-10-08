"""Post-push verification on the LIVE theme (no preview param), CelesteQAbot UA. Cart writes are cleared."""
import asyncio, json, sys
import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import harness as H
from playwright.async_api import async_playwright
BASE = "https://celestelamour.com"
PAGES = {"us": "/products/ultrasculpt-everyday-legging-b2g1f-49-95", "sc": "/products/lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings"}
FORCE = "() => document.querySelectorAll('.clx-pk-anim').forEach(e => e.classList.add('is-visible'))"
async def cart(ctx):
    p = await ctx.new_page(); await p.goto(BASE + "/cart.js", wait_until="domcontentloaded")
    c = await p.evaluate("() => fetch('/cart.js').then(r => r.json())"); await p.close(); return c
async def clear(ctx):
    p = await ctx.new_page(); await p.goto(BASE + "/cart.js", wait_until="domcontentloaded")
    await p.evaluate("() => fetch('/cart/clear.js', {method: 'POST'})"); await p.close()
async def run(b, site, vp, buy):
    opts = dict(H.VIEWPORTS[vp]); opts["user_agent"] += " " + H.QA_UA_TOKEN
    ctx = await b.new_context(**opts); pg = await ctx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
    await pg.goto(BASE + PAGES[site] + "?no_popup=1", wait_until="domcontentloaded"); await pg.wait_for_timeout(5000)
    await H.sweep(pg)
    out = {"site": site, "vp": vp}
    out["theme"] = await pg.evaluate("() => [Shopify.theme.id, Shopify.theme.role]")
    out["widget"] = await pg.evaluate("() => !!document.querySelector('.clx-pk') && !document.querySelector('.clx-pk').hidden")
    out["oldWidget"] = await pg.evaluate("() => !!document.querySelector('[data-clx-qb], .clx-qb')")
    out["font"] = await pg.evaluate("async () => { await document.fonts.ready; return [...document.fonts].filter(f => f.family.includes('Clx Pk') && f.status === 'loaded').length; }")
    await H.to(pg, ".clx-pk__tiers"); await pg.wait_for_timeout(1200); await pg.evaluate(FORCE)
    for tier, name in ((1, "3"), (0, "6")):
        await pg.evaluate("(i) => document.querySelectorAll('.clx-pk__tier input')[i].click()", tier); await pg.wait_for_timeout(300)
        await pg.evaluate("() => { const p = document.querySelector('.clx-pk [data-pk-plus]'); if (p) p.click(); document.querySelectorAll('.clx-pk__tile img').forEach(i => i.loading = 'eager'); }")
        await pg.wait_for_timeout(2500)
        out["t" + name] = await pg.evaluate("""() => { const R = document.querySelector('.clx-pk'); const im = [...R.querySelectorAll('.clx-pk__tile-media.is-pack img')];
          return {tiles: R.querySelectorAll('.clx-pk__tile').length, photos: im.length, loaded: im.filter(i => i.complete && i.naturalWidth).length,
                  custom: !!R.querySelector('.clx-pk__tile-btn.is-custom.has-img'), total: R.querySelector('[data-pk-total]').textContent, per: R.querySelector('[data-pk-per]').textContent}; }""")
    await H.page_shot(pg, "golive/%s_%s_tiles" % (site, vp))
    if buy:
        # pick size M via the theme's own size button, 3-Pack Top Seller, then the widget's Add To Cart
        for tier, size, expect in ((1, "M", None), (0, "L", None)):
            await clear(ctx)
            await pg.goto(BASE + PAGES[site] + "?no_popup=1", wait_until="domcontentloaded"); await pg.wait_for_timeout(4500); await H.sweep(pg)
            await pg.evaluate("(i) => document.querySelectorAll('.clx-pk__tier input')[i].click()", tier); await pg.wait_for_timeout(300)
            ok = await pg.evaluate("(z) => { const b = [...document.querySelectorAll('.pdp-option-selector')].find(e => e.getAttribute('data-option-value') === z && /size/i.test(e.closest('.pdp-size-option-block') ? 'size' : '')); if (!b) return false; b.click(); return true; }", size)
            await pg.wait_for_timeout(500)
            label = await pg.evaluate("() => document.querySelector('[data-pk-atc]').textContent")
            await pg.evaluate("() => document.querySelector('[data-pk-atc]').click()")
            await pg.wait_for_timeout(6000)
            c = await cart(ctx)
            out["buy_%s" % ("3" if tier == 1 else "6")] = {"sizeClicked": ok, "label": label, "units": c["item_count"],
                "lines": sorted({(i["variant_title"] or i["product_title"], i["quantity"]) for i in c["items"]}), "total": c["total_price"] / 100,
                "gift": any(str(i["variant_id"]) in ("44925205282867", "44925205315635") for i in c["items"])}
        await clear(ctx)
    out["errors"] = errs
    await ctx.close()
    return out
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(headless=True)
        res = [await run(b, "us", "m", True), await run(b, "sc", "m", True), await run(b, "us", "d", False), await run(b, "sc", "d", False)]
        await b.close()
    print(json.dumps(res, indent=1))
asyncio.run(main())
