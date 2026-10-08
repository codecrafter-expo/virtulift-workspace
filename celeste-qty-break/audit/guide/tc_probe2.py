import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import harness as H  # noqa: E402
URL = "https://www.trueclassictees.com/products/classic-long-sleeve-crew-neck-tee-3-pack"
DUMP = r"""() => ({body: document.body.className,
  dyn: [...document.querySelectorAll('[class*=dynamic], dialog, [role=dialog], [aria-modal]')].map(e => ({tag: e.tagName, cls: String(e.className).slice(0, 120), open: e.open, disp: getComputedStyle(e).display, vis: getComputedStyle(e).visibility, op: getComputedStyle(e).opacity, rect: [e.getBoundingClientRect().x, e.getBoundingClientRect().y, e.getBoundingClientRect().width, e.getBoundingClientRect().height].map(Math.round), imgs: [...e.querySelectorAll('img')].map(i => (i.currentSrc || i.src).slice(0, 160)), text: (e.innerText || '').slice(0, 200).replace(/\s+/g, ' ')})),
  fixed: [...document.querySelectorAll('body *')].filter(e => getComputedStyle(e).position === 'fixed' && getComputedStyle(e).display !== 'none').map(e => ({tag: e.tagName, cls: String(e.className).slice(0, 80), z: getComputedStyle(e).zIndex, rect: [e.getBoundingClientRect().width, e.getBoundingClientRect().height].map(Math.round)})).slice(0, 30)})"""
async def main():
    async with H.session() as s:
        s.browser = await s.pw.chromium.launch(headless=True)
        ctx = await s.browser.new_context(**H.VIEWPORTS["m"]); s.contexts.append(ctx)
        pg = await ctx.new_page()
        await pg.goto(URL, wait_until="domcontentloaded", timeout=90000); await pg.wait_for_timeout(7000)
        await H.sweep(pg); await pg.wait_for_timeout(800); await H.sweep(pg)
        loc = pg.locator('open-length-comparison[data-comparison-type="regular-tall"]').first
        await loc.scroll_into_view_if_needed(); await pg.wait_for_timeout(500)
        await loc.click(); await pg.wait_for_timeout(3500)
        d = await pg.evaluate(DUMP)
        json.dump(d, open(os.path.join(os.path.dirname(HERE), "data", "guide", "tc_probe2.json"), "w"), indent=1)
        print([ (x["tag"], x["cls"], x["open"], x["disp"], x["rect"], x["imgs"][:1]) for x in d["dyn"]])
        await pg.screenshot(path=os.path.join(H.SHOTS, "guide", "tc_m_probe2_compare.png"))
asyncio.run(main())
