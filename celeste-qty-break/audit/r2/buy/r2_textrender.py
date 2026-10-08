"""TY-17 re-check: computed text-rendering on the widget, the popup (on <body>) and the sticky bar. 1 page load, read-only."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2lib as L
H = L.H


async def main():
    async with H.session() as s:
        pg = await s.open("us", "m")
        r = await pg.evaluate("""() => { const q = (s) => document.querySelector(s); const tr = (e) => e ? getComputedStyle(e).textRendering + ' / ' + getComputedStyle(e).webkitFontSmoothing : null;
            const sid = q('.clx-pk').dataset.sectionId; const all = [...document.querySelectorAll('.clx-pk *, .clx-pk-sheet *')];
            const vals = {}; all.forEach(e => { const v = getComputedStyle(e).textRendering; vals[v] = (vals[v] || 0) + 1; });
            return {root: tr(q('.clx-pk')), total: tr(q('.clx-pk [data-pk-total]')), atc: tr(q('.clx-pk [data-pk-atc]')), sheet: tr(q('.clx-pk-sheet')), chip: tr(q('.clx-pk-sheet [data-pk-confirm]')),
                    sticky: tr(document.getElementById('pp-sticky-atc-btn-' + sid)), body: tr(document.body), counts: vals}; }""")
    L.dump(r, "textrender_us_m")
    print(json.dumps(r, indent=1))


asyncio.run(main())
