"""Diagnostic 2: why does elementFromPoint miss Celeste's slots at 1440? Check CSS zoom / transforms on
ancestors, then try a real mouse click at the raw and zoom-corrected centre. Read-only."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pk_common as C
H = C.H


async def main():
    async with H.session() as s:
        pg = await s.open("us", "d")
        await pg.route("**/cart/add*", lambda r: r.abort())
        await pg.evaluate("""() => { const h = document.documentElement; h.classList.remove('clc-modal-open'); h.style.scrollBehavior = 'auto';
            ['position','top','left','right','width','overflow'].forEach(p => document.body.style.removeProperty(p)); }""")
        await pg.evaluate("""() => document.querySelector('label[for^="clx-pk-t3-"]').click()""")
        await pg.wait_for_timeout(400)
        await pg.evaluate("""() => document.querySelector('[data-pk-byo]').click()""")
        await pg.wait_for_timeout(800)
        await H.to(pg, ".clx-pk__slot--empty")
        await pg.wait_for_timeout(800)
        info = await pg.evaluate("""() => { const el = document.querySelector('.clx-pk__slot--empty'); const r = el.getBoundingClientRect();
          const anc = []; let p = el; while (p) { const cs = getComputedStyle(p); const z = cs.zoom; if ((z && z !== '1') || cs.transform !== 'none' || cs.contentVisibility !== 'visible' || cs.contain !== 'none' || cs.willChange !== 'auto' || cs.overflow !== 'visible') anc.push({el: p.tagName + '.' + String(p.className).slice(0, 70), zoom: z, tf: cs.transform.slice(0, 50), cv: cs.contentVisibility, contain: cs.contain, wc: cs.willChange, ov: cs.overflow, pos: cs.position, top: cs.top}); p = p.parentElement; }
          const pts = []; for (const fx of [0.5]) for (const fy of [0.2, 0.5, 0.8]) { const x = r.x + r.width * fx, y = r.y + r.height * fy; const h = document.elementFromPoint(x, y); pts.push({x: Math.round(x), y: Math.round(y), hit: h ? h.tagName + '.' + String(h.className).slice(0, 50) : null}); }
          // walk the elementsFromPoint stack at centre
          const stack = document.elementsFromPoint(r.x + r.width / 2, r.y + r.height / 2).slice(0, 8).map(h => h.tagName + '.' + String(h.className).slice(0, 50));
          return {rect: [r.x, r.y, r.width, r.height], dpr: devicePixelRatio, vv: [visualViewport.scale, visualViewport.offsetLeft, visualViewport.offsetTop], sy: scrollY, anc, pts, stack,
                  htmlZoom: getComputedStyle(document.documentElement).zoom, bodyZoom: getComputedStyle(document.body).zoom}; }""")
        print(json.dumps(info, indent=1))
        r = info["rect"]
        await pg.mouse.click(r[0] + r[2] / 2, r[1] + r[3] / 2)
        await pg.wait_for_timeout(600)
        opened = await pg.evaluate("() => document.querySelector('.clx-pk-sheet').getAttribute('data-open')")
        print("real click at rect centre opened:", opened)
        await H.page_shot(pg, "popup/diag_zoom_us_d")
        C.save_json({"info": info, "opened": opened}, "diag_zoom_us_d")

asyncio.run(main())
