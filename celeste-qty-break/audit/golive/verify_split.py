"""Live check after the split: the pack page has the TC widget, the two original PDPs do not."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import harness as H
from playwright.async_api import async_playwright
BASE = "https://celestelamour.com"
PAGES = {"pack": "/products/ultrasculpt-high-rise-pocket-legging-packs", "us": "/products/ultrasculpt-everyday-legging-b2g1f-49-95",
         "sc": "/products/lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings"}
async def main():
    out = []
    async with async_playwright() as pw:
        b = await pw.chromium.launch(headless=True)
        for key, path in PAGES.items():
            for vp in ("m", "d"):
                opts = dict(H.VIEWPORTS[vp]); opts["user_agent"] += " " + H.QA_UA_TOKEN
                ctx = await b.new_context(**opts); pg = await ctx.new_page(); errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)[:140]))
                resp = await pg.goto(BASE + path + "?no_popup=1", wait_until="domcontentloaded"); await pg.wait_for_timeout(5000); await H.sweep(pg)
                r = await pg.evaluate("""() => ({theme: [Shopify.theme.id, Shopify.theme.role], title: document.title.slice(0, 60),
                  tcWidget: !!document.querySelector('.clx-pk'), originalWidget: !!document.querySelector('volume-tiers, [id^="clx-qb-"]'),
                  arrives: (document.querySelector('[data-pk-ship-date]') || {}).textContent || null,
                  noindex: !!document.querySelector('meta[name="robots"][content*="noindex"]')})""")
                r.update(page=key, vp=vp, status=resp.status if resp else None, errors=errs)
                if key == "pack":
                    await H.to(pg, ".clx-pk__tiers"); await pg.wait_for_timeout(1000)
                    await pg.evaluate("() => { document.querySelectorAll('.clx-pk-anim').forEach(e => e.classList.add('is-visible')); document.querySelectorAll('.clx-pk__tier input')[1].click(); }")
                    await pg.wait_for_timeout(2500)
                    r["packTiles"] = await pg.evaluate("() => [...document.querySelectorAll('.clx-pk__tile-media.is-pack img')].filter(i => i.complete && i.naturalWidth).length")
                    await H.page_shot(pg, "golive/split_pack_%s" % vp)
                out.append(r); await ctx.close()
        await b.close()
    for r in out: print(json.dumps(r))
asyncio.run(main())
