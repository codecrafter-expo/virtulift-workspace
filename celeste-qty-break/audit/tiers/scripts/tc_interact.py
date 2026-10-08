"""TC tiers interaction feel: hover / :active / focus-visible on an unselected tier, then click it and
capture what shows while the next pack product loads (network throttled so the state is visible).

usage: python tc_interact.py tc3 d 6      (site, viewport, tier data-size to click: 6 | 3 | Single)
"""
import asyncio, json, os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
import lib as L
H = L.H

STY = """(s) => { const el = document.querySelector(s); if (!el) return null; const cs = getComputedStyle(el);
  const sm = el.querySelector('small'); const sp = el.querySelector('.loading__spinner'); const nm = el.querySelector(':scope > div:not(.best-deal-badge):not(.loading__spinner), :scope > span');
  return {cls: el.className, border: cs.borderTopColor, bw: cs.borderTopWidth, outline: cs.outlineStyle + ' ' + cs.outlineWidth + ' ' + cs.outlineColor, off: cs.outlineOffset,
          bg: cs.backgroundColor, color: cs.color, cursor: cs.cursor, shadow: cs.boxShadow, transition: cs.transitionProperty + ' ' + cs.transitionDuration,
          transform: cs.transform, fw: cs.fontWeight, opacity: cs.opacity, pe: cs.pointerEvents,
          nameColor: nm ? getComputedStyle(nm).color : null, smallColor: sm ? getComputedStyle(sm).color : null,
          spinner: sp ? {cls: sp.className, display: getComputedStyle(sp).display, w: getComputedStyle(sp).width, color: getComputedStyle(sp).color,
                         rect: (r => ({x: r.x, y: r.y, w: r.width, h: r.height}))(sp.getBoundingClientRect())} : null}; }"""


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
        T = 'product-pack-selector label:has(input[data-size="%s"])' % target
        out["fonts"] = await pg.evaluate("""() => [...document.fonts].filter(f => /modernist/i.test(f.family)).map(f => f.family + ' ' + f.weight + ' ' + f.style + ' ' + f.status)""")
        out["rest"] = await pg.evaluate(STY, T)
        hover_ok = True
        try:
            await pg.hover(T, timeout=5000)
        except Exception as e:
            hover_ok = str(e)[:200]
        await pg.wait_for_timeout(250)
        out["hover"] = await pg.evaluate(STY, T)
        out["hover_ok"] = hover_ok
        await L.el_shot(pg, ".liquid-pdp__pack-selector-buttons", "tiers/tc_%s_%s_hover%s" % (site, vp, target), pad=12)
        await pg.mouse.move(2, 2)
        # keyboard focus into the radiogroup
        await pg.evaluate("""() => { const r = document.querySelector('.liquid-pdp__pack-selector-buttons'); const all = [...document.querySelectorAll('a[href], button, input, select, [tabindex]')]
            .filter(e => !e.disabled && e.tabIndex >= 0 && (e.offsetParent || e.getClientRects().length));
          const firstIn = all.findIndex(e => r.contains(e)); const before = all[firstIn - 1]; if (before) before.focus(); return before && before.outerHTML.slice(0, 100); }""")
        await pg.keyboard.press("Tab")
        await pg.wait_for_timeout(200)
        out["focus"] = await pg.evaluate("""() => { const a = document.activeElement; const l = a && a.closest('label');
            const cs = l ? getComputedStyle(l) : null; const ics = a ? getComputedStyle(a) : null;
            return {active: a ? a.outerHTML.slice(0, 200) : null, focusVisible: a ? a.matches(':focus-visible') : null,
                    labelOutline: cs ? cs.outlineStyle + ' ' + cs.outlineWidth + ' ' + cs.outlineColor + ' off ' + cs.outlineOffset : null,
                    labelShadow: cs ? cs.boxShadow : null,
                    inputOutline: ics ? ics.outlineStyle + ' ' + ics.outlineWidth + ' ' + ics.outlineColor : null, inputClip: ics ? ics.clip + ' ' + ics.width + 'x' + ics.height : null}; }""")
        await L.el_shot(pg, ".liquid-pdp__pack-selector-buttons", "tiers/tc_%s_%s_focus" % (site, vp), pad=12)
        await pg.evaluate("() => document.activeElement && document.activeElement.blur()")
        # :active (mouse held) - then release = the real click
        box = await pg.locator(T).bounding_box()
        await pg.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
        await pg.wait_for_timeout(150)
        # throttle so the loading state lasts long enough to photograph
        cdp = await pg.context.new_cdp_session(pg)
        await cdp.send("Network.enable")
        await cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 1200, "downloadThroughput": 400 * 1024, "uploadThroughput": 200 * 1024})
        await pg.evaluate("""() => { window.__marker = 1; window.__log = []; const t0 = performance.now(); window.__t0 = t0;
            const pps = document.querySelector('product-pack-selector');
            new MutationObserver(ms => ms.forEach(m => window.__log.push([Math.round(performance.now() - t0), m.type, (m.target.className || m.target.tagName || '').toString().slice(0, 60), m.attributeName || ''])))
              .observe(document.querySelector('product-info') || document.body, {attributes: true, attributeFilter: ['class', 'style', 'hidden'], subtree: true, childList: true});
            window.addEventListener('pagehide', () => { try { sessionStorage.setItem('__audit_log', JSON.stringify(window.__log)); } catch (e) {} }); }""")
        reqs = []
        pg.on("request", lambda r: reqs.append([round(time.time(), 3), r.resource_type, r.method, r.url[:140]]))
        navs = []
        pg.on("framenavigated", lambda f: navs.append([round(time.time(), 3), f.url[:140]]) if f == pg.main_frame else None)
        await pg.mouse.down()
        await pg.wait_for_timeout(120)
        out["active"] = await pg.evaluate(STY, T)
        await L.el_shot(pg, ".liquid-pdp__pack-selector-buttons", "tiers/tc_%s_%s_active%s" % (site, vp, target), pad=12)
        t_click = time.time()
        await pg.mouse.up()
        frames = []
        for i in range(8):
            await pg.wait_for_timeout(120 if i < 4 else 350)
            try:
                st = await pg.evaluate(STY, T)
                url = await pg.evaluate("() => location.pathname + ' marker=' + (window.__marker || 0)")
                frames.append({"t": round(time.time() - t_click, 3), "url": url, "style": st})
                if i in (0, 2, 5):
                    await L.el_shot(pg, ".liquid-pdp__pack-selector-buttons", "tiers/tc_%s_%s_loading_%d" % (site, vp, i), pad=12)
            except Exception as e:
                frames.append({"t": round(time.time() - t_click, 3), "err": str(e)[:160]})
        await cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 0, "downloadThroughput": -1, "uploadThroughput": -1})
        await pg.wait_for_timeout(4000)
        out["frames"] = frames
        out["after"] = await pg.evaluate("""() => ({url: location.pathname, marker: window.__marker || 0, log: (window.__log || []).slice(0, 80),
            stored: sessionStorage.getItem('__audit_log'), checked: [...document.querySelectorAll('product-pack-selector input')].map(i => i.dataset.size + (i.checked ? '*' : '')),
            qty: (document.querySelector('.liquid-pdp__pack-selector-current-value') || {}).textContent, scrollY})""")
        out["requests"] = [[round(r[0] - t_click, 3)] + r[1:] for r in reqs if r[1] in ("document", "fetch", "xhr")][:40]
        out["navs"] = [[round(n[0] - t_click, 3), n[1]] for n in navs]
        H.dump(out, "tiers/tc_%s_%s_interact" % (site, vp))
        print(json.dumps({k: out[k] for k in ("fonts", "rest", "hover", "hover_ok", "focus", "active")}, indent=0)[:5000])
        print("FRAMES", json.dumps(out["frames"])[:3000])
        print("AFTER", json.dumps(out["after"])[:2500])
        print("REQ", json.dumps(out["requests"])[:2000])
        print("NAVS", out["navs"])

asyncio.run(main())
