"""Celeste: true hover frame at 1440 (scroll first, then hover, then shoot without scrolling)."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import lib as L
H = L.H
async def main():
    async with H.session() as s:
        pg = await s.open("us", "d")
        await L.inject(pg); await L.unlock(pg); await L.no_smooth(pg)
        await H.to(pg, ".clx-pk__tiers")
        await pg.wait_for_timeout(400)
        r = await pg.evaluate("() => { const e = document.querySelector('.clx-pk__tiers'); const b = e.getBoundingClientRect(); return {x: b.x, y: b.y, w: b.width, h: b.height}; }")
        lb = await pg.evaluate("() => { const e = document.querySelector('.clx-pk__tier:has(input[value=\"3\"])'); const b = e.getBoundingClientRect(); return {x: b.x, y: b.y, w: b.width, h: b.height}; }")
        await pg.mouse.move(lb["x"] + lb["w"] / 2, lb["y"] + lb["h"] / 2)
        await pg.wait_for_timeout(300)
        st = await pg.evaluate("() => { const cs = getComputedStyle(document.querySelector('.clx-pk__tier:has(input[value=\"3\"])')); return [cs.borderTopColor, document.querySelector('.clx-pk__tier:has(input[value=\"3\"])').matches(':hover')]; }")
        path = os.path.join(H.SHOTS, "tiers", "cl_us_d_hover3.png")
        await pg.screenshot(path=path, clip={"x": r["x"] - 12, "y": r["y"] - 12, "w": 0, "width": r["w"] + 24, "height": r["h"] + 24} if False else {"x": r["x"] - 12, "y": r["y"] - 12, "width": r["w"] + 24, "height": r["h"] + 24})
        print("hover", st, path)
asyncio.run(main())
