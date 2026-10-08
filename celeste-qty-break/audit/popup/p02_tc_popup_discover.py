"""TC 3-Pack @390: CSSOM rules for builder/popup, builder tree, popup tree (add mode, no size), and
popup outerHTML. Logs any cart request (there must be none)."""
import asyncio, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pk_common as C
H = C.H

PAT = r"t-custom-pack|tcp|liquid-pdp__gallery|liquid-pdp__variant-selector|liquid-pdp__product-color-swatch|liquid-pdp__size|swiper-pagination|product-gallery|size-chart|open-size-chart|variant-selector|Modernist|modernist|liquid-pdp__color-swatch|liquid-pdp__product-colors-heading|liquid-pdp__option"


async def main():
    async with H.session() as s:
        pg = await s.open("tc3", "m")
        carts = []
        pg.on("request", lambda r: carts.append(r.method + " " + r.url) if "/cart" in r.url else None)

        rules = await C.cssom(pg, PAT)
        C.save_text(C.fmt_cssom(rules), "tc_cssom_popup_rules.txt")
        print("cssom rules:", len(rules))
        env = await pg.evaluate("""() => {
          const cs = getComputedStyle(document.documentElement), b = getComputedStyle(document.body);
          const v = n => cs.getPropertyValue(n).trim();
          return {rootFont: cs.fontSize, bodyFont: b.fontFamily, bodySize: b.fontSize, bodyLH: b.lineHeight,
            vars: Object.fromEntries(['--font-modernist','--brand-gray-img-bg-3','--brand-gray-dark','--light-gray-border','--pdp-variant-selector-gap','--brand-black','--brand-gray-light','--brand-gray-medium','--brand-gray-medium-dark','--brand-gray','--brand-gray-slate','--brand-green','--pdp-ui-gap'].map(n => [n, v(n)])),
            wrapper: (() => { const w = document.querySelector('t-custom-pack').closest('[class*="t-custom-pack-wrapper"]'); return w ? {cls: w.className, display: getComputedStyle(w).display} : null; })(),
            fonts: [...document.fonts].filter(f => /modernist/i.test(f.family)).map(f => f.family + ' ' + f.weight + ' ' + f.style + ' ' + f.status)};
        }""")
        print(json.dumps(env, indent=1))
        C.save_json(env, "tc3_m_env")

        # ---- Custom Pack tile -> empty slots
        await H.to(pg, "product-colors")
        await pg.evaluate("() => document.querySelector('[data-tcp-byo]').click()")
        await pg.wait_for_timeout(1200)
        st = await pg.evaluate("""() => { const w = document.querySelector('t-custom-pack').closest('[class*="t-custom-pack-wrapper"]');
           return {wrapper: w && w.className, display: w && getComputedStyle(w).display, count: document.querySelector('[data-slot-count-display]').textContent.trim(),
                   atc: [...document.querySelectorAll('.liquid-pdp__builder-button-wrapper button, product-form button[type=submit]')].map(b => b.textContent.trim().replace(/\\s+/g,' ')).slice(0,3)}; }""")
        print("after byo:", st)
        await H.to(pg, "t-custom-pack .t-custom-pack__inner")
        tb = await C.tree(pg, "t-custom-pack .t-custom-pack__inner", 120)
        C.save_json(tb, "tc3_m_builder_empty_tree")
        await H.shot(pg, "t-custom-pack .t-custom-pack__inner", "popup/disc_tc3_m_builder_empty", pad=8)

        # ---- open popup from first empty slot (no size chosen)
        sy0 = await pg.evaluate("() => scrollY")
        await pg.evaluate("() => document.querySelector('[data-slot-empty]').click()")
        await pg.wait_for_timeout(300)
        await C.wait_anim(pg, "[data-fs-overlay]")
        await pg.wait_for_timeout(1200)
        ov = await pg.evaluate("""() => { const o = document.querySelector('[data-fs-overlay]');
          let h = o.outerHTML.replace(/<svg[\\s\\S]*?<\\/svg>/g, '<svg/>').replace(/<li class="swiper-slide[\\s\\S]*?<\\/li>/g, (m, i) => m.length > 300 ? m.slice(0, 300) + '...</li>' : m).replace(/\\n\\s*\\n+/g, '\\n');
          return {open: o.getAttribute('data-open'), len: h.length, html: h.slice(0, 60000),
                  body: {overflow: getComputedStyle(document.body).overflow, htmlOverflow: getComputedStyle(document.documentElement).overflow,
                         bodyStyle: document.body.getAttribute('style'), htmlStyle: document.documentElement.getAttribute('style'), bodyCls: document.body.className.slice(0, 200)}}; }""")
        C.save_text(ov["html"], "tc3_m_overlay_add_nosize.html")
        print("overlay open:", ov["open"], "html len", ov["len"], json.dumps(ov["body"]))
        tp = await C.tree(pg, "[data-fs-overlay]", 500, 18)
        C.save_json(tp, "tc3_m_popup_add_nosize_tree")
        await H.page_shot(pg, "popup/disc_tc3_m_popup_add_nosize")
        # scroll lock check (visual): wheel over the backdrop, then a touch-style scroll
        await pg.mouse.move(195, 60)
        await pg.mouse.wheel(0, 500)
        await pg.wait_for_timeout(600)
        sy1 = await pg.evaluate("() => scrollY")
        print("scrollY before/after wheel on backdrop:", sy0, sy1)
        C.save_json({"sy0": sy0, "sy_after_wheel": sy1, "carts": carts}, "tc3_m_disc_misc")
        print("cart requests:", carts)

asyncio.run(main())
