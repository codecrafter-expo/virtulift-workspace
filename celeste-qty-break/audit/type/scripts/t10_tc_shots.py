"""TC per-block element screenshots for the side-by-side composites (1 page load per run).
Usage: python t10_tc_shots.py tc3 m. Never adds to cart, never clicks Apply Code / the main button."""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tinv as T
H = T.H
BLOCKS = ["product-pack-selector", "product-colors", "t-custom-pack .t-custom-pack__inner", ".liquid-pdp__price-row",
          ".cart-summary__expected-shipping", ".liquid-pdp__builder-button-wrapper"]


async def main(site, vp):
    log = []
    async with H.session() as s:
        pg = await s.open(site, vp)

        async def shot(state, sels=BLOCKS):
            n = 0
            for i, sel in enumerate(sels):
                loc = pg.locator(sel)
                try:
                    k = await loc.count()
                    for j in range(k):
                        el = loc.nth(j)
                        if await el.is_visible() and (await el.bounding_box() or {}).get("height", 0) > 4:
                            path = os.path.join(H.SHOTS, "type", "blocks", "%s_%s_%s_%d.png" % (site, state, vp, i))
                            os.makedirs(os.path.dirname(path), exist_ok=True)
                            await el.screenshot(path=path); n += 1
                            break
                except Exception as e:
                    log.append("shot fail %s %s %s" % (state, sel, str(e)[:80]))
            log.append("shot %s: %d blocks" % (state, n))

        await H.to(pg, "product-pack-selector")
        await shot("default")
        if site in ("tc3", "tc6"):
            hit = await T.click_text(pg, "product-info", "M", exclude_sel="t-custom-pack", tags="label,button")
            await pg.wait_for_timeout(2600)
            c = await pg.evaluate("""() => { const ws = [...document.querySelectorAll('product-colors .liquid-pdp__product-colors-button-wrapper:not(.liquid-pdp__custom-pack-button-wrapper)')];
              let w = ws.find(x => x.querySelector('input:checked')) || ws[0]; if (!w) return null;
              const b = w.querySelector('.liquid-pdp__color-button-edit'); if (!b) return null; b.scrollIntoView({block:'center'}); b.click(); return true; }""")
            await pg.wait_for_timeout(1800)
            log.append("size %s customize %s url %s" % (hit, c, pg.url[-60:]))
            await shot("customize_M")
            if site == "tc3" and await pg.evaluate("() => { const b = document.querySelector('t-custom-pack .t-custom-pack__slot:not(.t-custom-pack__slot--empty)'); if (b) { b.click(); return true; } return false; }"):
                await pg.wait_for_timeout(1600)
                await shot("popup_edit_M", [".t-custom-pack__fs-sheet"])
                await pg.evaluate("() => { const b = document.querySelector('.t-custom-pack__fs-close'); if (b) b.click(); }")
        else:
            hit = await T.click_text(pg, "product-info", "M", exclude_sel="t-custom-pack", tags="label,button")
            await pg.wait_for_timeout(2600)
            await H.to(pg, "product-pack-selector")
            await shot("size_M")
    print("\n".join(log))

if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2]))
