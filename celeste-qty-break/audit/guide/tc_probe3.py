import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import harness as H  # noqa: E402
URL = "https://www.trueclassictees.com/products/classic-long-sleeve-crew-neck-tee-3-pack"
async def main():
    async with H.session() as s:
        s.browser = await s.pw.chromium.launch(headless=True)
        ctx = await s.browser.new_context(**H.VIEWPORTS["m"]); s.contexts.append(ctx)
        pg = await ctx.new_page()
        await pg.goto(URL, wait_until="domcontentloaded", timeout=90000); await pg.wait_for_timeout(7000)
        # NO sweep: decline cookies by hand only
        await pg.evaluate("() => { const b = document.querySelector('#shopify-pc__banner__btn-decline'); if (b) b.click(); }")
        loc = pg.locator('open-length-comparison[data-comparison-type="regular-tall"]').first
        await loc.scroll_into_view_if_needed(); await pg.wait_for_timeout(500)
        await loc.click(); await pg.wait_for_timeout(3000)
        info = await pg.evaluate("""() => { const m = document.querySelector('length-comparison-modal.is-open'); if (!m) return null;
          const cs = getComputedStyle(m); return {hidden: m.getAttribute('data-audit-hidden'), style: m.getAttribute('style'), disp: cs.display, pos: cs.position, z: cs.zIndex,
            rect: [m.getBoundingClientRect().x, m.getBoundingClientRect().y, m.getBoundingClientRect().width, m.getBoundingClientRect().height].map(Math.round), html: m.outerHTML.slice(0, 1500)}; }""")
        print(json.dumps(info, indent=1)[:2500])
        await pg.screenshot(path=os.path.join(H.SHOTS, "guide", "tc_m_probe3_compare.png"))
asyncio.run(main())
