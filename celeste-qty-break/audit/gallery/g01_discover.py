"""First-load discovery for one TC PDP: PDP context JSON, tiers, tiles, style selectors, gallery DOM."""
import asyncio, json, sys
from gal import *


async def main(handle, vp, query):
    async with H.session() as s:
        pg = await gopen(s, TC + handle + query, vp)
        ctx = await pg.evaluate(CTX_JS)
        save(ctx, "raw/ctx_%s" % handle)
        page = await pg.evaluate(PAGE_JS)
        g = await gal(pg)
        html = await pg.evaluate("() => { const g = [...document.querySelectorAll('product-gallery')].find(el => !el.closest('t-custom-pack')); return g ? g.outerHTML : ''; }")
        with open(os.path.join(DATA, "raw", "gallery_html_%s_%s.html" % (handle, vp)), "w", encoding="utf-8") as f:
            f.write(html)
        main_html = await pg.evaluate("() => { const m = document.querySelector('.liquid-pdp__gallery-main'); return m ? m.outerHTML.slice(0, 3000) : ''; }")
        save({"page": page, "gallery": g, "mainHtmlHead": main_html}, "g01_%s_%s" % (handle, vp))
        await H.page_shot(pg, "gallery/g01_%s_%s" % (handle, vp))
        print(json.dumps({"title": page["title"], "ntiers": len(page["tiers"]), "ntiles": len(page["tiles"]), "styles": len(page["styles"]),
                          "ctxKeys": list(ctx.keys()) if ctx else None}, indent=1))
        print(brief(g))


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else ""))
