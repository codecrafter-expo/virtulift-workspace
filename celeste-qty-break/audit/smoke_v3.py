import asyncio, json, harness as H
async def run(s, site, vp):
    pg = await s.open(site, vp)
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    out = await pg.evaluate("""async () => {
      const R = document.querySelector('.clx-pk'); const cfg = JSON.parse(R.querySelector('[data-pk-config]').textContent);
      await document.fonts.ready;
      const fonts = [...document.fonts].filter(f => f.family.includes('Clx Pk')).map(f => f.weight + ':' + f.status);
      const ff = getComputedStyle(R.querySelector('.clx-pk__tier-name')).fontFamily;
      return {theme: Shopify.theme.id, defaults: cfg.defaults ? {p3: cfg.defaults.presets.length, p6: cfg.defaults.presets6.length} : null,
              fonts, ff, atc: R.querySelector('[data-pk-atc]').textContent, atcAria: R.querySelector('[data-pk-atc]').getAttribute('aria-disabled'),
              atcOpacity: getComputedStyle(R.querySelector('[data-pk-atc]')).opacity, anim: [...R.querySelectorAll('.clx-pk-anim')].length};
    }""")
    # 3-pack
    await H.to(pg, ".clx-pk__tiers")
    await pg.locator(".clx-pk__tier").nth(1).click(); await pg.wait_for_timeout(600)
    t3 = await pg.evaluate("""() => { const R = document.querySelector('.clx-pk');
      return {url: location.search.includes('pack=3'), tiles: R.querySelectorAll('.clx-pk__tile').length,
              colours: R.querySelector('[data-pk-colors-value]').textContent + ' ' + (R.querySelector('[data-pk-colors-toggle]').hidden ? '' : R.querySelector('[data-pk-colors-toggle]').textContent),
              badge: R.querySelector('.clx-pk__badge') && R.querySelector('.clx-pk__badge').textContent,
              total: R.querySelector('[data-pk-total]').textContent, per: R.querySelector('[data-pk-per]').textContent, save3: R.querySelector('[data-pk-save3]').textContent}; }""")
    await pg.locator(".clx-pk__tier").nth(0).click(); await pg.wait_for_timeout(600)
    t6 = await pg.evaluate("""() => { const R = document.querySelector('.clx-pk');
      return {tiles: R.querySelectorAll('.clx-pk__tile').length, colours: R.querySelector('[data-pk-colors-value]').textContent + ' ' + (R.querySelector('[data-pk-colors-toggle]').hidden ? '' : R.querySelector('[data-pk-colors-toggle]').textContent),
              total: R.querySelector('[data-pk-total]').textContent, per: R.querySelector('[data-pk-per]').textContent}; }""")
    # mono 6-pack tile -> colours line "6x Black"
    await pg.evaluate("() => document.querySelector('.clx-pk__tile-btn[data-pk-preset=\"b2\"]') && document.querySelector('.clx-pk__tile-btn[data-pk-preset=\"b2\"]').scrollIntoView({block:'center'})")
    await pg.evaluate("() => { const p = document.querySelector('.clx-pk [data-pk-plus]'); if (p) p.click(); }"); await pg.wait_for_timeout(300)
    await pg.evaluate("() => document.querySelector('.clx-pk__tile-btn[data-pk-preset=\"b2\"]').click()"); await pg.wait_for_timeout(400)
    mono = await pg.evaluate("() => document.querySelector('.clx-pk [data-pk-colors-value]').textContent")
    # Customize top seller (6) -> bundle + scroll
    y0 = await pg.evaluate("() => scrollY")
    await pg.evaluate("() => document.querySelector('.clx-pk [data-pk-edit=\"b0\"]').click()"); await pg.wait_for_timeout(1200)
    cust = await pg.evaluate("""() => { const R = document.querySelector('.clx-pk'); const b = R.querySelector('[data-pk-bundle]').getBoundingClientRect();
      return {mode: R.dataset.mode, count: R.querySelector('[data-pk-count]').textContent, slots: R.querySelectorAll('.clx-pk__slot--filled').length,
              names: [...R.querySelectorAll('.clx-pk__slot-text > pk-t:first-child')].map(e => e.textContent), bundleTop: Math.round(b.top), bundleBottom: Math.round(b.bottom), vh: innerHeight,
              cols: getComputedStyle(R.querySelector('.clx-pk__slots')).gridTemplateColumns.split(' ').length, atc: R.querySelector('[data-pk-atc]').textContent}; }""")
    cust["scrolled"] = (await pg.evaluate("() => scrollY")) != y0
    # open popup on slot 0
    await pg.evaluate("() => document.querySelector('.clx-pk [data-pk-slot=\"0\"]').click()"); await pg.wait_for_timeout(900)
    pop = await pg.evaluate("""() => { const O = document.querySelector('.clx-pk-sheet'); const sl = O.querySelectorAll('.clx-pk-sheet__slide');
      const a = O.querySelector('.clx-pk-sheet__arrows'); const c = O.querySelector('[data-pk-confirm]');
      return {open: O.dataset.open, slides: sl.length, slideW: sl[0] && Math.round(sl[0].getBoundingClientRect().width*10)/10, slideH: sl[0] && Math.round(sl[0].getBoundingClientRect().height*10)/10,
              arrows: a ? getComputedStyle(a).display : null, size: O.querySelector('[data-pk-size-display]').textContent, cta: c.textContent, ctaH: Math.round(c.getBoundingClientRect().height),
              ctaTT: getComputedStyle(c).textTransform}; }""")
    await pg.keyboard.press("Escape"); await pg.wait_for_timeout(500)
    await H.page_shot(pg, "v3/smoke_%s_%s_bundle" % (site, vp))
    return {"site": site, "vp": vp, "boot": out, "t3": t3, "t6": t6, "mono6": mono, "customize": cust, "popup": pop, "errors": errs}
async def main():
    async with H.session() as s:
        res = []
        for site, vp in [("us", "m"), ("us", "d"), ("sc", "m")]:
            res.append(await run(s, site, vp))
        print(json.dumps(res, indent=1))
asyncio.run(main())
