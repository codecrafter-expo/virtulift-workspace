"""Row 11, controlled: desktop width with a SHORT viewport (1440x520) so the widget is below the fold at load; wait until the
page is idle, then scroll the tiers and colours in together and time each reveal against its own first intersection.
usage: python t_anim_delay.py us"""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2b
import r2snap as S
from r2b import H

SITE = sys.argv[1] if len(sys.argv) > 1 else "us"
H.VIEWPORTS["dshort"] = dict(H.VIEWPORTS["d"], viewport={"width": 1440, "height": 520})


async def main():
    C = S.Checks(SITE, "dshort")
    async with H.session() as s:
        pg = await r2b.open_cl(s, SITE, "dshort")
        await pg.evaluate("() => window.scrollTo({top: 0, behavior: 'instant'})")
        await pg.wait_for_timeout(9000)   # let third-party work settle
        before = await pg.evaluate("""() => ['.clx-pk__qty', '.clx-pk__colors'].map(s => { const el = document.querySelector(s); const r = el.getBoundingClientRect(); return s + ' top=' + Math.round(r.top) + ' vis=' + el.classList.contains('is-visible'); })""")
        C.info("11", "before scrolling (below the fold, still hidden)", before)
        # long-task monitor while the reveal happens
        await pg.evaluate("() => { window.__lt = []; try { new PerformanceObserver(l => l.getEntries().forEach(e => window.__lt.push(Math.round(e.startTime) + '+' + Math.round(e.duration)))).observe({type: 'longtask', buffered: false}); } catch (e) {} }")
        await pg.evaluate("() => { const q = document.querySelector('.clx-pk__qty'); window.scrollTo({top: q.getBoundingClientRect().top + scrollY - 40, behavior: 'instant'}); }")
        await pg.wait_for_timeout(2500)
        anim = await pg.evaluate("() => window.__anim")
        io = await pg.evaluate("() => window.__animIO")
        lt = await pg.evaluate("() => window.__lt")
        res = {}
        for blk in ("clx-pk__qty", "clx-pk__colors"):
            tv = next((a["t"] for a in anim if a["el"] == blk and a["cls"] == "is-visible"), None)
            ti = next((a["t"] for a in io if a["el"] == blk), None)
            res[blk] = {"intersect": ti, "isVisible": tv, "delta": (tv - ti) if tv and ti else None}
        C.info("11", "long tasks during the reveal", lt)
        dq, dc = res["clx-pk__qty"]["delta"], res["clx-pk__colors"]["delta"]
        C.check("11", "desktop, idle page: tiers reveal ~500ms after intersecting, colours at once (TC data-animate-delay=500)",
                dq is not None and dc is not None and 450 <= dq <= 650 and dc <= 120, "qty ~500ms, colours ~0", res)
        fin = await pg.evaluate("() => ['.clx-pk__qty', '.clx-pk__colors'].map(s => getComputedStyle(document.querySelector(s)).opacity)")
        C.check("11", "both end at opacity 1", fin == ["1", "1"], ["1", "1"], fin)
        r2b.dump({"rows": C.rows, "anim": anim, "io": io, "longtasks": lt, "errors": pg._rec.summary()}, "anim_delay_%s" % SITE)


asyncio.run(main())
