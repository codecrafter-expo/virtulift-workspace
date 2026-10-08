"""Debug (read-only, /cart/add aborted): replay t_shots' sequence on us/m and log the theme's active size / length / colour
and the widget's mode after every step, to find where the main size is dropped.   usage: python x04_sizeloss.py"""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2b
import r2snap as S
from r2b import H

W = ".clx-pk "
OV = ".clx-pk-sheet "
TIER = {6: W + ".clx-pk__tiers > label:nth-child(1)", 3: W + ".clx-pk__tiers > label:nth-child(2)", 1: W + ".clx-pk__tiers > label:nth-child(3)"}

ST_JS = r"""(sid) => { const act = p => [...document.querySelectorAll('.pdp-option-selector[data-section-id="' + sid + '"][data-option-position="' + p + '"].active, .pdp-color-swatch[data-section-id="' + sid + '"][data-option-position="' + p + '"].active')].map(b => b.getAttribute('data-option-value'));
  const R = document.querySelector('.clx-pk'); const nid = document.getElementById('pdp-variant-id-' + sid);
  return {colour: act(1), len: act(2), size: act(3), label: document.getElementById('pdp-size-label-' + sid).textContent, mode: R.getAttribute('data-mode'), tier: (R.querySelector('[data-pk-tier]:checked') || {}).value,
          atc: R.querySelector('[data-pk-atc]').textContent, nativeId: nid && nid.value, url: location.search.replace(/preview_theme_id=\d+&?/, ''),
          slots: [...R.querySelectorAll('[data-pk-slot]')].map(b => b.hasAttribute('data-pk-slot-filled') ? [...b.querySelectorAll('.clx-pk__slot-text > pk-t')].map(x => x.textContent).join(':') : '+').join(' / ')}; }"""


async def main():
    log = []
    async with H.session() as s:
        pg = await r2b.open_cl(s, "us", "m")
        sid = await pg.evaluate("() => document.querySelector('.clx-pk').getAttribute('data-section-id')")
        opt = lambda pos, v: '.pdp-option-selector[data-section-id="%s"][data-option-position="%s"][data-option-value="%s"]' % (sid, pos, v)

        async def step(label, coro):
            if coro is not None:
                await coro
            st = await pg.evaluate(ST_JS, sid)
            log.append(dict(st, step=label))
            print("%-46s size=%s len=%s col=%s label=%r mode=%s atc=%r slots=%s" % (label, st["size"], st["len"], st["colour"][:1], st["label"], st["mode"], st["atc"], st["slots"][:90]), flush=True)

        async def edit(i, z):
            await S.mclick(pg, W + '[data-pk-slot="%d"]' % i, wait=300)
            await S.wait_popup(pg, "true")
            await S.mclick(pg, OV + '[data-pk-size="%s"]' % z, wait=250)
            await S.mclick(pg, OV + "[data-pk-confirm]", scroll=False, wait=300)
            await S.wait_popup(pg, "false")
            await pg.wait_for_timeout(300)

        async def tap_sticky():
            await S.center(pg, W + "[data-pk-atc]", wait=400)
            for _ in range(12):
                await pg.mouse.wheel(0, 260)
                await pg.wait_for_timeout(180)
                if await pg.evaluate("(sid) => { const s = document.getElementById('pp-sticky-atc-' + sid); return !!s && s.classList.contains('visible') && getComputedStyle(s).display !== 'none'; }", sid):
                    break
            await pg.wait_for_timeout(300)
            b = await S.box_of(pg, "#pp-sticky-atc-btn-" + sid)
            await pg.mouse.click(b["x"], b["y"])
            await pg.wait_for_timeout(650)

        await step("load", None)
        await step("tier 3", S.mclick(pg, TIER[3], wait=700))
        await step("Customize a0 (no size)", S.mclick(pg, W + '[data-pk-edit="a0"]', wait=1300))
        await step("sticky tap, no size (theme gate)", tap_sticky())
        await step("+2.2s", pg.wait_for_timeout(2200))
        await step("popup slot 1 -> L (seeds main size)", edit(0, "L"))
        await step("popup slot 2 -> M", edit(1, "M"))
        await step("sticky tap, size chosen (widget guard)", tap_sticky())
        await step("click main 7/8 Length (already active)", S.mclick(pg, opt(2, "7/8 Length"), wait=900))
        await step("tier 6", S.mclick(pg, TIER[6], wait=900))
        await step("'+'", S.mclick(pg, W + "[data-pk-plus]", wait=400))
        await step("tile b4 (pushes Chocolate Torte)", S.mclick(pg, W + '[data-pk-preset="b4"]', wait=900))
        await step("main Full Length", S.mclick(pg, opt(2, "Full Length"), wait=1400))
        await pg.context.close()
    r2b.dump(log, "x04_sizeloss_with_sticky")


asyncio.run(main())
