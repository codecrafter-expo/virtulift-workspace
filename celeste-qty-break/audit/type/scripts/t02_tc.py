"""TC typography inventory across states. Usage: python t02_tc.py tc3 m   (1 page load per run).
Never adds to cart, never clicks Apply Code or the main button."""
import asyncio, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tinv as T
H = T.H

ROOTS = ["product-pack-selector", "product-colors", "t-custom-pack .t-custom-pack__inner", ".liquid-pdp__price-row",
         ".cart-summary__expected-shipping", ".liquid-pdp__builder-button-wrapper"]
REGION = ["product-pack-selector", "product-colors", "t-custom-pack .t-custom-pack__inner", ".liquid-pdp__price-row",
          ".cart-summary__expected-shipping", ".liquid-pdp__builder-button-wrapper"]
OVERLAY = [".t-custom-pack__fs-overlay"]


async def main(site, vp):
    log = []
    res = {"site": site, "vp": vp, "states": {}}
    async with H.session() as s:
        pg = await s.open(site, vp)
        cdp = await T.cdp_for(pg)
        url0 = pg.url
        nid = [0]

        async def inv(state, roots=ROOTS):
            items = await T.inventory(pg, cdp, roots, state, nid[0])
            nid[0] += len(items) + 1000
            res["states"][state] = items
            log.append("%s: %d text nodes" % (state, len(items)))
            return items

        async def shot(state, sels=REGION):
            p = await T.region_shot(pg, sels, "type/%s_%s_%s" % (site, state, vp))
            log.append("shot %s -> %s" % (state, p))

        async def nav_check(what):
            if pg.url.split('?')[0] != url0.split('?')[0]:
                log.append("NAVIGATED after %s: %s" % (what, pg.url))
                return True
            return False

        await H.to(pg, "product-pack-selector")
        await inv("default")
        await shot("default")

        # colours heading expand (+N More) - pure text toggle
        tog = await pg.evaluate("() => { const a = document.querySelector('product-colors #toggle-colors'); if (a && a.getBoundingClientRect().width) { a.click(); return a.innerText; } return null; }")
        if tog:
            await pg.wait_for_timeout(600)
            await inv("colors_open", ["product-colors .liquid-pdp__product-colors-heading"])
            await pg.evaluate("() => { const a = document.querySelector('product-colors #toggle-colors'); if (a) a.click(); }")
            await pg.wait_for_timeout(400)

        # Singles swatch "More"
        if site == "tc1":
            more = await pg.evaluate("""() => { const c = document.querySelector('product-colors');
              for (const b of c.querySelectorAll('button, a, label, span, div')) { const t = (b.innerText||'').trim();
                if (/^(\\+\\s*\\d+\\s*)?more$/i.test(t) && b.getBoundingClientRect().width) { b.click(); return b.tagName + '.' + b.className + ' :: ' + t; } } return null; }""")
            log.append("singles more: %s" % more)
            if more:
                await pg.wait_for_timeout(700)
                await inv("sw_more_open", ["product-colors"])
                await shot("sw_more_open", ["product-colors"])
                await pg.evaluate("""() => { const c = document.querySelector('product-colors');
                  for (const b of c.querySelectorAll('button, a, label, span, div')) { const t = (b.innerText||'').trim();
                    if (/^(less|hide|show less)$/i.test(t) && b.getBoundingClientRect().width) { b.click(); return; } } }""")
                await pg.wait_for_timeout(500)

        is_pack = site in ("tc3", "tc6")
        if is_pack:
            # Custom Pack (no size yet)
            ok = await pg.evaluate("() => { const b = document.querySelector('product-colors .liquid-pdp__custom-pack-button-wrapper'); if (b) { b.scrollIntoView({block:'center'}); b.click(); return true; } return false; }")
            await pg.wait_for_timeout(1800)
            if ok and not await nav_check("custom pack"):
                await inv("custom_nosize")
                await shot("custom_nosize")
                # empty slot -> popup (add, no size)
                if await pg.evaluate("() => { const b = document.querySelector('t-custom-pack .t-custom-pack__slot--empty'); if (b) { b.click(); return true; } return false; }"):
                    await pg.wait_for_timeout(1500)
                    await inv("popup_add_nosize", OVERLAY)
                    await H.page_shot(pg, "type/%s_popup_add_nosize_%s" % (site, vp))
                    await pg.evaluate("() => { const b = document.querySelector('.t-custom-pack__fs-close'); if (b) b.click(); }")
                    await pg.wait_for_timeout(900)

        # pick size M in the MAIN picker (not the popup's)
        hit = await T.click_text(pg, "product-info", "M", exclude_sel="t-custom-pack", tags="label,button")
        log.append("size M click: %s" % hit)
        await pg.wait_for_timeout(2600)
        await nav_check("size M")
        await H.to(pg, "product-pack-selector")
        await inv("size_M")
        await shot("size_M")

        if is_pack:
            # Customize on the CHECKED tile (current product) -> bundle, prefilled
            c = await pg.evaluate("""() => { const ws = [...document.querySelectorAll('product-colors .liquid-pdp__product-colors-button-wrapper:not(.liquid-pdp__custom-pack-button-wrapper)')];
              let w = ws.find(x => x.querySelector('input:checked')) || ws[0]; if (!w) return null;
              const b = w.querySelector('.liquid-pdp__color-button-edit'); if (!b) return null; b.scrollIntoView({block:'center'}); b.click(); return w.querySelector('input') ? w.querySelector('input').id : 'x'; }""")
            log.append("customize: %s" % c)
            await pg.wait_for_timeout(1800)
            if c and not await nav_check("customize"):
                await inv("customize_M")
                await shot("customize_M")
                filled = await pg.evaluate("() => { const b = document.querySelector('t-custom-pack .t-custom-pack__slot:not(.t-custom-pack__slot--empty)'); if (b) { b.click(); return b.className; } return null; }")
                log.append("filled slot: %s" % filled)
                if filled:
                    await pg.wait_for_timeout(1500)
                    await inv("popup_edit_M", OVERLAY)
                    await H.page_shot(pg, "type/%s_popup_edit_M_%s" % (site, vp))
                    await pg.evaluate("() => { const b = document.querySelector('.t-custom-pack__fs-close'); if (b) b.click(); }")
                    await pg.wait_for_timeout(900)
            # Custom Pack with M -> add popup ("Add to Bundle")
            ok = await pg.evaluate("() => { const b = document.querySelector('product-colors .liquid-pdp__custom-pack-button-wrapper'); if (b) { b.scrollIntoView({block:'center'}); b.click(); return true; } return false; }")
            await pg.wait_for_timeout(1500)
            if ok and not await nav_check("custom pack M"):
                await inv("custom_M")
                if await pg.evaluate("() => { const b = document.querySelector('t-custom-pack .t-custom-pack__slot--empty'); if (b) { b.click(); return true; } return false; }"):
                    await pg.wait_for_timeout(1500)
                    await inv("popup_add_M", OVERLAY)
                    await H.page_shot(pg, "type/%s_popup_add_M_%s" % (site, vp))
                    await pg.evaluate("() => { const b = document.querySelector('.t-custom-pack__fs-close'); if (b) b.click(); }")
                    await pg.wait_for_timeout(700)
        res["log"] = log
        res["url_end"] = pg.url
    H.dump(res, "type/tc_inv_%s_%s" % (site, vp))
    print("\n".join(log))


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2]))
