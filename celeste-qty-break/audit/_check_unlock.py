import asyncio, harness as H
async def main():
    async with H.session() as s:
        pg = await s.open("us", "m")
        st = await pg.evaluate("""() => ({pos: getComputedStyle(document.body).position, inert: document.querySelectorAll('[inert]').length,
          html: document.documentElement.className.includes('clc-modal-open'), y: scrollY})""")
        print("after open:", st)
        await H.to(pg, ".clx-pk__tiers")
        box = await pg.locator(".clx-pk__tier").nth(1).bounding_box()
        hit = await pg.evaluate("([x,y]) => { const e = document.elementFromPoint(x,y); return e ? (e.className || e.tagName) : null; }", [box["x"]+box["width"]/2, box["y"]+box["height"]/2])
        print("hit at 3-pack centre:", hit)
        await pg.locator(".clx-pk__tier").nth(1).click()
        await pg.wait_for_timeout(500)
        print("mode:", await pg.evaluate("() => document.querySelector('.clx-pk').dataset.mode"), "scrollY", await pg.evaluate("() => scrollY"))
asyncio.run(main())
