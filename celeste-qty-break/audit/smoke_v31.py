import asyncio, json, harness as H
FORCE = "() => document.querySelectorAll('.clx-pk-anim').forEach(e => e.classList.add('is-visible'))"
async def tiles_state(pg):
    return await pg.evaluate("""() => { const R = document.querySelector('.clx-pk');
      const tiles = [...R.querySelectorAll('.clx-pk__tile')];
      const imgs = [...R.querySelectorAll('.clx-pk__tile-media.is-pack img')];
      const cust = R.querySelector('.clx-pk__tile-btn.is-custom');
      const lab = cust && cust.querySelector('.clx-pk__custom-label');
      return {tiles: tiles.length, packPhotos: imgs.length, loaded: imgs.filter(i => i.complete && i.naturalWidth > 0).length,
              customImg: !!(cust && cust.classList.contains('has-img')), customLabel: lab ? getComputedStyle(lab).visibility + '/' + lab.textContent : null,
              colours: R.querySelector('[data-pk-colors-value]').textContent}; }""")
async def run(s, site, vp):
    pg = await s.open(site, vp)
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    out = {"site": site, "vp": vp}
    await H.to(pg, ".clx-pk__tiers"); await pg.wait_for_timeout(1400)
    out["hiddenAfterScroll"] = await pg.evaluate("() => [...document.querySelectorAll('.clx-pk-anim')].filter(e => { const r = e.getBoundingClientRect(); return r.top < innerHeight && r.bottom > 0 && getComputedStyle(e).opacity < 0.99 && e.offsetParent; }).map(e => e.className)")
    await pg.evaluate(FORCE)
    for tier, name in ((1, "3"), (0, "6")):
        await pg.evaluate("(i) => document.querySelectorAll('.clx-pk__tier input')[i].click()", tier); await pg.wait_for_timeout(300)
        await pg.evaluate("() => { const p = document.querySelector('.clx-pk [data-pk-plus]'); if (p) p.click(); }")
        await pg.evaluate("() => document.querySelectorAll('.clx-pk__tile-media.is-pack img, .clx-pk__tile-btn.is-custom img').forEach(i => { i.loading = 'eager'; })")
        await pg.wait_for_timeout(1800)
        out["t" + name] = await tiles_state(pg)
        await H.shot(pg, ".clx-pk__colors", "v31/tiles_%s_%s_%spack" % (site, vp, name), pad=8)
    # code row geometry (3-pack) and widget overflow
    await pg.evaluate("() => document.querySelectorAll('.clx-pk__tier input')[1].click()"); await pg.wait_for_timeout(300)
    out["coderow"] = await pg.evaluate("""() => { const R = document.querySelector('.clx-pk'), w = R.getBoundingClientRect(), b = R.querySelector('.clx-pk__dc-btn').getBoundingClientRect(), c = R.querySelector('.clx-pk__dc-content').getBoundingClientRect();
      return {widgetRight: Math.round(w.right), btnRight: Math.round(b.right), btnW: Math.round(b.width), rowH: Math.round(c.height*10)/10, inside: b.right <= w.right + 0.5}; }""")
    out["errors"] = errs
    return out
async def main():
    async with H.session() as s:
        res = [await run(s, site, vp) for site, vp in (("us", "m"), ("us", "d"), ("sc", "m"), ("sc", "d"), ("sc", "m375"))]
    print(json.dumps(res, indent=1))
asyncio.run(main())
