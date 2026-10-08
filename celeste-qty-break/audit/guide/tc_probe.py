"""Read-only: find TC's Length 'Compare' and 'Size Guide' triggers, click them like a shopper, report the visible layer."""
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import harness as H  # noqa: E402
URL = "https://www.trueclassictees.com/products/classic-long-sleeve-crew-neck-tee-3-pack"
FIND = """(label) => {
  const els = [...document.querySelectorAll('body *')].filter(e => e.offsetParent && [...e.childNodes].some(c => c.nodeType === 3 && c.textContent.trim() === label));
  return els.map(e => { const r = e.getBoundingClientRect(); return {tag: e.tagName, cls: String(e.className).slice(0, 100), x: r.x + r.width / 2, y: r.y + r.height / 2 + scrollY,
     html: e.outerHTML.slice(0, 300), parent: e.parentElement.outerHTML.slice(0, 500)}; });
}"""
LAYER = """() => [...document.querySelectorAll('body *')].filter(e => { const cs = getComputedStyle(e); const r = e.getBoundingClientRect();
   return (cs.position === 'fixed' || e.tagName === 'DIALOG') && cs.display !== 'none' && cs.visibility !== 'hidden' && +cs.opacity > 0.05 && r.width > 200 && r.height > 200; })
   .map(e => ({tag: e.tagName, cls: String(e.className).slice(0, 120), id: e.id, z: getComputedStyle(e).zIndex, rect: [...Object.values(e.getBoundingClientRect().toJSON())].slice(0, 4).map(Math.round), text: (e.innerText || '').slice(0, 160).replace(/\s+/g, ' ')}))"""
async def main():
    async with H.session() as s:
        s.browser = await s.pw.chromium.launch(headless=True)
        ctx = await s.browser.new_context(**H.VIEWPORTS["m"]); s.contexts.append(ctx)
        pg = await ctx.new_page()
        await pg.goto(URL, wait_until="domcontentloaded", timeout=90000); await pg.wait_for_timeout(6000)
        await H.sweep(pg); await pg.wait_for_timeout(1000); await H.sweep(pg)
        for label in ("Compare", "Size Guide"):
            hits = await pg.evaluate(FIND, label)
            print("==", label, len(hits))
            for h in hits[:4]: print(json.dumps(h)[:900])
        before = await pg.evaluate(LAYER)
        print("layers before:", json.dumps(before)[:600])
        # click Compare (the one near 'Length:')
        hits = await pg.evaluate(FIND, "Compare")
        tgt = [h for h in hits if 'ength' in h["parent"]] or hits
        if tgt:
            await pg.evaluate("(y) => window.scrollTo(0, y - 300)", tgt[0]["y"]); await pg.wait_for_timeout(600)
            y = await pg.evaluate("(y) => y - scrollY", tgt[0]["y"])
            await pg.mouse.click(tgt[0]["x"], y); await pg.wait_for_timeout(2500)
            print("layers after Compare:", json.dumps(await pg.evaluate(LAYER))[:1500])
            await H.page_shot(pg, "guide/tc_m_probe_compare")
asyncio.run(main())
