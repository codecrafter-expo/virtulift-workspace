"""Celeste clx-pk typography inventory across states. Usage: python t03_cl.py us m   (1 page load per run).
Never adds to cart, never clicks Apply Code or Add To Cart."""
import asyncio, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tinv as T
H = T.H

ROOTS = [".clx-pk"]
SHEET = [".clx-pk-sheet"]

FONTS_JS = r"""() => { const faces = []; document.fonts.forEach(f => faces.push({family: f.family, weight: f.weight, style: f.style, status: f.status, unicodeRange: f.unicodeRange.slice(0, 30)}));
  const links = [...document.querySelectorAll('link[href*="fonts.googleapis"], link[href*="fonts.shopifycdn"], link[rel=preload][as=font]')].map(l => l.href);
  return {faces, links, html: getComputedStyle(document.documentElement).fontSize, body: getComputedStyle(document.body).fontFamily,
          sheetParent: (document.querySelector('.clx-pk-sheet') || {}).parentElement ? document.querySelector('.clx-pk-sheet').parentElement.tagName : null,
          inPanel: !!(document.querySelector('.clx-pk') || document.body).closest('.pdp-info-panel')}; }"""


async def main(site, vp):
    log = []
    res = {"site": site, "vp": vp, "states": {}}
    async with H.session() as s:
        pg = await s.open(site, vp)
        await H.sweep(pg)          # harness fix: undo the capture modal's scroll lock / inert
        res["lock_check"] = await pg.evaluate("""() => ({bodyPos: getComputedStyle(document.body).position, inert: document.querySelectorAll('[inert]').length,
            inertNodes: [...document.querySelectorAll('[inert]')].map(e => e.className.toString().slice(0, 40)), clc: document.documentElement.classList.contains('clc-modal-open'), scrollH: document.documentElement.scrollHeight})""")
        log.append("lock check: %s" % res["lock_check"])
        cdp = await T.cdp_for(pg)
        nid = [0]
        res["fonts"] = await pg.evaluate(FONTS_JS)
        res["font_rules"] = await pg.evaluate("""() => { const out = [];
            for (const sh of document.styleSheets) { let rs; try { rs = sh.cssRules; } catch (e) { continue; }
              for (const r of rs) if (r.type === 5 && /DM Sans|Figtree|Mukta|Karla|Jost/i.test(r.cssText)) out.push({href: sh.href, css: r.cssText.slice(0, 300)}); }
            return out.slice(0, 60); }""")

        async def inv(state, roots=ROOTS):
            items = await T.inventory(pg, cdp, roots, state, nid[0])
            nid[0] += len(items) + 1000
            res["states"][state] = items
            log.append("%s: %d" % (state, len(items)))

        async def shot(state, sels=(".clx-pk__qty", ".clx-pk__colors", ".clx-pk__bundle", ".clx-pk__price-row", ".clx-pk__ship", ".clx-pk__buy")):
            # per-block element screenshots: a full-page clip paints the closed fixed sheet over the widget
            n = 0
            for i, sel in enumerate(sels):
                loc = pg.locator(".clx-pk " + sel if not sel.startswith(".clx-pk-sheet") else sel).first
                try:
                    if await loc.count() and await loc.is_visible():
                        path = os.path.join(H.SHOTS, "type", "blocks", "%s_%s_%s_%d.png" % (site, state, vp, i))
                        os.makedirs(os.path.dirname(path), exist_ok=True)
                        await loc.screenshot(path=path); n += 1
                except Exception as e:
                    log.append("shot fail %s %s %s" % (state, sel, str(e)[:80]))
            log.append("shot %s: %d blocks" % (state, n))

        async def js(code, wait=900):
            r = await pg.evaluate(code)
            await pg.wait_for_timeout(wait)
            return r

        tier = lambda n: js("() => { const i = document.querySelector('.clx-pk [data-pk-tier][value=\"%d\"]'); if (!i) return false; i.closest('label').click(); return true; }" % n, 1200)
        byo = lambda: js("() => { const b = document.querySelector('.clx-pk [data-pk-byo]'); if (!b) return false; b.scrollIntoView({block:'center'}); b.click(); return true; }", 1000)
        empty_slot = lambda: js("() => { const b = document.querySelector('.clx-pk [data-pk-slot-empty]'); if (!b) return false; b.click(); return true; }", 1400)
        filled_slot = lambda: js("() => { const b = document.querySelector('.clx-pk [data-pk-slot-filled]'); if (!b) return false; b.click(); return true; }", 1400)
        close = lambda: js("() => { const b = document.querySelector('.clx-pk-sheet [data-pk-close]'); if (b) b.click(); return !!b; }", 900)
        customize = lambda: js("() => { const b = document.querySelector('.clx-pk [data-pk-edit]'); if (!b) return false; b.scrollIntoView({block:'center'}); b.click(); return true; }", 1000)

        await H.to(pg, ".clx-pk")
        await inv("single")
        await shot("single")
        more = await js("() => { const b = document.querySelector('.clx-pk__swatches[data-pk-swatches] [data-pk-more]'); if (b && b.getBoundingClientRect().width) { b.click(); return true; } return false; }", 700)
        if more:
            await inv("single_more", [".clx-pk__colors"])
            await shot("single_more", [".clx-pk__colors"])
            await js("() => { const b = document.querySelector('.clx-pk__swatches[data-pk-swatches] [data-pk-more]'); if (b) b.click(); }", 500)

        log.append("tier3 %s" % await tier(3))
        await inv("t3")
        await shot("t3")
        if await js("() => { const a = document.querySelector('.clx-pk [data-pk-colors-toggle]'); if (a && a.getBoundingClientRect().width) { a.click(); return true; } return false; }", 500):
            await inv("t3_colors_open", [".clx-pk__colors .clx-pk__label"])
            await js("() => { const a = document.querySelector('.clx-pk [data-pk-colors-toggle]'); if (a) a.click(); }", 400)

        log.append("tier6 %s" % await tier(6))
        await inv("t6")
        await shot("t6")
        log.append("byo6 %s" % await byo())
        await inv("t6_custom_nosize")
        await shot("t6_custom_nosize")
        if await empty_slot():
            await inv("popup_add_nosize", SHEET)
            await shot("popup_add_nosize", (".clx-pk-sheet__panel",))
            await close()

        log.append("tier3b %s" % await tier(3))
        log.append("byo3 %s" % await byo())
        await inv("t3_custom_nosize")
        await shot("t3_custom_nosize")

        # size M through the theme's own picker
        opts = await pg.evaluate("""() => [...document.querySelectorAll('.pdp-option-selector')].slice(0, 30).map(b => {
            const r = b.getBoundingClientRect(); const a = {}; for (const at of b.attributes) a[at.name] = at.value.slice(0, 40);
            return {t: (b.innerText || '').replace(/\\s+/g, ' ').trim().slice(0, 30), w: Math.round(r.width), tag: b.tagName, a}; })""")
        res["option_selectors"] = opts
        hit = await pg.evaluate("""() => { const want = /^(m|medium)$/i;
            for (const b of document.querySelectorAll('.pdp-option-selector')) {
              const r = b.getBoundingClientRect(); if (r.width < 4) continue;
              const vals = [(b.innerText || '').trim().split(/\\s+/)[0], b.getAttribute('data-value'), b.getAttribute('value'), b.getAttribute('data-option-value'), b.getAttribute('aria-label')];
              if (vals.some(v => v && want.test(String(v).trim()))) { b.scrollIntoView({block:'center'}); b.click(); return b.outerHTML.slice(0, 200); } }
            return null; }""")
        log.append("size M: %s" % hit)
        await pg.wait_for_timeout(1500)
        await H.to(pg, ".clx-pk")
        await inv("t3_size_M")
        await shot("t3_size_M")
        log.append("customize %s" % await customize())
        await inv("t3_customize_M")
        await shot("t3_customize_M")
        if await filled_slot():
            await inv("popup_edit_M", SHEET)
            await shot("popup_edit_M", (".clx-pk-sheet__panel",))
            await close()
        await byo()
        await inv("t3_custom_M")
        if await empty_slot():
            await inv("popup_add_M", SHEET)
            await shot("popup_add_M", (".clx-pk-sheet__panel",))
            await close()
        log.append("tier6b %s" % await tier(6))
        await inv("t6_M")
        await shot("t6_M")
        await customize()
        await inv("t6_customize_M")
        await shot("t6_customize_M")
        log.append("tier1 %s" % await tier(1))
        await inv("single_M")
        await shot("single_M")
        res["log"] = log
    H.dump(res, "type/cl_inv_%s_%s" % (site, vp))
    print("\n".join(log))


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2]))
