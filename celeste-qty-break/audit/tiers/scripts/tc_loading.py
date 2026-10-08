"""TC: hold the section fetch for 4s so the tier's loading state can be photographed; also count the
Singles page's colours for the "28 colors" check.

usage: python tc_loading.py tc1 m 3       (site, viewport, tier data-size to tap)
"""
import asyncio, json, os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
import lib as L
H = L.H

STATE = """(sz) => { const l = document.querySelector('product-pack-selector label:has(input[data-size="' + sz + '"])'); if (!l) return null;
  const T = window.__tm; const sp = l.querySelector('.loading__spinner'); const svg = l.querySelector('.loading__spinner svg, .loading__spinner .spinner');
  const all = [...document.querySelectorAll('product-pack-selector label')].map(x => x.className + (x.querySelector('input').checked ? '*' : ''));
  return {cls: l.className, all, label: T.m(l), name: T.m(l.querySelector(':scope > div:not(.best-deal-badge):not(.loading__spinner), :scope > span')),
          small: T.m(l.querySelector('small')), badge: T.m(l.querySelector('.best-deal-badge')), spinner: T.m(sp), svg: T.m(svg),
          svgPseudo: svg ? T.pick(svg) : null, qty: (document.querySelector('.liquid-pdp__pack-selector-current-value') || {}).textContent,
          url: location.pathname, marker: window.__marker || 0}; }"""

COLOURS = """() => { const pc = document.querySelector('product-colors'); if (!pc) return null;
  const ins = [...pc.querySelectorAll('input[type=radio]')];
  const names = ins.map(i => i.value || i.getAttribute('data-color') || i.getAttribute('aria-label') || '');
  const vis = ins.filter(i => { const l = pc.querySelector('label[for="' + i.id + '"]'); return l && l.getClientRects().length; });
  return {inputs: ins.length, uniqueValues: new Set(names).size, visibleNow: vis.length, disabled: ins.filter(i => i.disabled).length,
          soldOutCls: pc.querySelectorAll('.sold-out, .is-sold-out, [data-sold-out="true"], .liquid-pdp__product-color-swatch--sold-out').length,
          sample: ins.slice(0, 3).map(i => i.outerHTML.slice(0, 220)), heading: (pc.querySelector('p') || {}).innerText,
          singles: (document.querySelector('.liquid-pdp__shop-singles-label small') || {}).textContent}; }"""


async def main():
    site, vp, target = sys.argv[1], sys.argv[2], sys.argv[3]
    out = {"site": site, "vp": vp, "target": target}
    async with H.session() as s:
        pg = await s.open(site, vp)
        await L.inject(pg)
        await L.no_smooth(pg)
        await H.to(pg, "product-pack-selector")
        await L.wait_visible(pg, "product-pack-selector")
        await L.settle_anims(pg)
        out["colours"] = await pg.evaluate(COLOURS)
        print("COLOURS", json.dumps(out["colours"])[:1500])
        held = []

        async def hold(route):
            held.append(route.request.url[:150])
            await asyncio.sleep(4.0)
            await route.continue_()
        await pg.route("**/*section_id=*", hold)
        await pg.evaluate("() => { window.__marker = 1; }")
        loc = pg.locator('product-pack-selector label:has(input[data-size="%s"])' % target)
        await loc.scroll_into_view_if_needed()
        await pg.wait_for_timeout(300)
        box = await loc.bounding_box()
        t0 = time.time()
        if vp.startswith("m"):
            await pg.touchscreen.tap(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
        else:
            await pg.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
        frames = []
        for i, wait in enumerate((150, 600, 1200)):
            await pg.wait_for_timeout(wait)
            await L.el_shot(pg, ".liquid-pdp__pack-selector-buttons", "tiers/tc_%s_%s_loading%d" % (site, vp, i), pad=12)
            st = await pg.evaluate(STATE, target)
            st["t"] = round(time.time() - t0, 2)
            frames.append(st)
        out["frames"] = frames
        await pg.wait_for_timeout(6000)
        await L.settle_anims(pg)
        await L.inject(pg)
        out["final"] = await pg.evaluate(STATE, target)
        await L.el_shot(pg, "product-pack-selector", "tiers/tc_%s_%s_after_tap%s" % (site, vp, target), pad=8)
        out["held"] = held
        H.dump(out, "tiers/tc_%s_%s_loading" % (site, vp))
        for f in frames:
            print("FRAME t=%s cls=%r all=%s qty=%r url=%s marker=%s" % (f["t"], f["cls"], f["all"], f["qty"], f["url"], f["marker"]))
            print("   label color", f["label"]["cs"]["color"], "fw", f["label"]["cs"]["fontWeight"], "border", f["label"]["cs"]["borderTopColor"], "outline", f["label"]["cs"]["outlineStyle"], f["label"]["cs"]["outlineWidth"])
            print("   name color", f["name"] and f["name"]["cs"]["color"], "| small color", f["small"] and f["small"]["cs"]["color"], "| badge", f["badge"] and (f["badge"]["cs"]["color"], f["badge"]["cs"]["backgroundColor"]))
            print("   spinner", f["spinner"] and (f["spinner"]["cls"], f["spinner"]["rect"], f["spinner"]["cs"]["display"], f["spinner"]["cs"]["color"]), "| label rect", f["label"]["rect"])
            print("   svg", f["svg"] and (f["svg"]["cls"], f["svg"]["rect"], f["svg"]["cs"]["animationName"], f["svg"]["cs"]["borderTopWidth"], f["svg"]["cs"]["borderTopColor"], f["svg"]["cs"]["borderRightColor"]))
        print("FINAL", out["final"]["cls"], out["final"]["all"], out["final"]["qty"], out["final"]["url"], "marker", out["final"]["marker"])
        print("HELD", held)

asyncio.run(main())
