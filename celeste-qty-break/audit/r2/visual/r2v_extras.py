"""Celeste-only extras (one page load, read-only; never confirms the popup, never adds to cart):
  1. sold-out pack tiles (.is-off, new in v3 / BH-08): try each size in the PDP's picker, shoot the first state with a struck tile
  2. z-order: the theme's sticky add-to-cart bar vs the popup, with the bar showing while the popup opens

    python r2v_extras.py us m
"""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2common as C
H = C.H
SITE, VP = sys.argv[1], sys.argv[2]
TAG = "%s_%s" % (SITE, VP)
OUT = {}


async def main():
    async with H.session() as s:
        pg = await C.open_init(s, SITE, VP, init_js=None)

        async def block(route):
            await route.abort()
        await pg.route("**/cart/add*", block)
        await C.unlock(pg)
        await pg.evaluate("() => { const l = document.querySelector('label[for^=\"clx-pk-t3-\"]'); l && l.click(); }")
        await pg.wait_for_timeout(600)
        await C.visible(pg, force=True)
        # ---- 1. sold-out tiles per size (tiles expanded so every pack is visible)
        await pg.evaluate("() => { const p = document.querySelector('[data-pk-plus]'); if (p) p.click(); }")
        sizes = await pg.evaluate("""() => [...document.querySelectorAll('.pdp-option-selector')].filter(b => !b.closest('.clx-pk-sheet') && b.getBoundingClientRect().width > 0 && /size/i.test((b.closest('.pdp-size-option-block') || {}).className || '')).map(b => b.getAttribute('data-option-value'))""")
        OUT["sizes"] = sizes
        OUT["off"] = {}
        shot = None
        for q in (3, 6):
            await pg.evaluate("(q) => { const l = document.querySelector('label[for^=\"clx-pk-t' + q + '-\"]'); l && l.click(); }", q)
            await pg.wait_for_timeout(500)
            await pg.evaluate("() => { const p = document.querySelector('[data-pk-plus]'); if (p && getComputedStyle(p).display !== 'none') p.click(); }")
            for z in sizes:
                await pg.evaluate("(z) => { const b = [...document.querySelectorAll('.pdp-option-selector[data-option-value=\"' + z + '\"]')].find(b => !b.closest('.clx-pk-sheet') && b.getBoundingClientRect().width > 0); b && b.click(); }", z)
                await pg.wait_for_timeout(450)
                r = await pg.evaluate("""() => ({mode: document.querySelector('.clx-pk').dataset.mode, off: [...document.querySelectorAll('.clx-pk__tile.is-off .clx-pk__tile-btn')].map(t => t.getAttribute('data-pk-preset')),
                    atc: document.querySelector('[data-pk-atc]').textContent})""")
                OUT["off"]["%d-%s" % (q, z)] = r
                if r["off"] and not shot and r["mode"] == "preset":
                    await C.visible(pg, force=True)
                    shot = await C.region_shot(pg, [".clx-pk__qty", ".clx-pk__colors"], "%s/x-soldout-tile-%d-%s" % (TAG, q, z))
                    OUT["offStyles"] = await C.measure(pg, {"tile": ".clx-pk__tile.is-off .clx-pk__tile-btn", "media": ".clx-pk__tile.is-off .clx-pk__tile-media",
                                                             "edit": ".clx-pk__tile.is-off .clx-pk__tile-edit", "pill": ".clx-pk__tile.is-off .clx-pk__badge"})
                    OUT["offAfter"] = await pg.evaluate("() => { const t = document.querySelector('.clx-pk__tile.is-off .clx-pk__tile-btn'); const cs = getComputedStyle(t, '::after'); return {content: cs.content, w: cs.width, h: cs.height, z: cs.zIndex, bg: cs.backgroundImage.slice(0, 120)}; }")
        print(json.dumps(OUT["off"], indent=0)[:1500])
        # ---- 2. sticky bar vs popup: Custom Pack, park the slots near the bottom so the hidden native ATC is below the fold
        await pg.evaluate("() => { const l = document.querySelector('label[for^=\"clx-pk-t3-\"]'); l && l.click(); }")
        await pg.wait_for_timeout(400)
        await pg.evaluate("() => { const b = document.querySelector('[data-pk-byo]'); b && b.click(); }")
        await pg.wait_for_timeout(1200)
        await C.visible(pg, force=True)
        res = {}
        for frac in (0.62, 0.72, 0.82):
            await pg.evaluate("(f) => { const s = document.querySelector('.clx-pk__slot--empty'); const r = s.getBoundingClientRect(); window.scrollBy({top: r.top - innerHeight * f, behavior: 'instant'}); }", frac)
            await pg.wait_for_timeout(900)
            bar = await pg.evaluate("""() => { const b = document.querySelector('[id^="pp-sticky-atc-"]:not([id*="btn"])') || document.querySelector('.pp-sticky-atc'); if (!b) return null;
                const cs = getComputedStyle(b), r = b.getBoundingClientRect(); return {cls: String(b.className).slice(0, 80), z: cs.zIndex, display: cs.display, vis: cs.visibility, op: cs.opacity, rect: [r.x, r.y, r.width, r.height].map(Math.round)}; }""")
            res["bar_%s" % frac] = bar
            if bar and bar["display"] != "none" and bar["vis"] != "hidden" and float(bar["op"]) > 0.5 and bar["rect"][1] < 900:
                break
        OUT["barBefore"] = res
        try:
            await pg.locator(".clx-pk__slot--empty").first.click(timeout=6000)
        except Exception:
            await pg.evaluate("() => document.querySelector('.clx-pk__slot--empty').click()")
        await pg.wait_for_timeout(1500)
        OUT["withPopup"] = await pg.evaluate("""() => { const b = document.querySelector('[id^="pp-sticky-atc-"]:not([id*="btn"])') || document.querySelector('.pp-sticky-atc'); const sh = document.querySelector('.clx-pk-sheet');
            const r = b ? b.getBoundingClientRect() : null; const pt = r ? [r.x + r.width / 2, r.y + r.height / 2] : [innerWidth / 2, innerHeight - 20];
            const hit = document.elementFromPoint(pt[0], pt[1]);
            return {bar: b ? {z: getComputedStyle(b).zIndex, display: getComputedStyle(b).display, op: getComputedStyle(b).opacity, rect: r && [r.x, r.y, r.width, r.height].map(Math.round)} : null,
                    sheetZ: getComputedStyle(sh).zIndex, open: sh.dataset.open, hitAtBar: hit ? (hit.tagName + '.' + String(hit.className).slice(0, 60)) : null, hitInSheet: !!(hit && hit.closest('.clx-pk-sheet'))}; }""")
        await C.vp_shot(pg, "%s/x-popup-over-sticky" % TAG)
        print(json.dumps({k: OUT[k] for k in ("barBefore", "withPopup")}, indent=1))
        await pg.keyboard.press("Escape")
        C.dump(OUT, "%s_extras" % TAG)

asyncio.run(main())
