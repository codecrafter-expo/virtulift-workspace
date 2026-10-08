"""Round-2: preview F2 (band), F4 (sticky trigger lined up with TC's) and F5 (TC's .5s fade) in a throwaway headless page.
Nothing is saved anywhere; 1 page load.  python r2_fixverify3.py us"""
import asyncio, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2lib as L
H = L.H


async def main(site="us"):
    res = {"site": site}
    async with H.session() as s:
        pg = await s.open(site, "m")

        async def _abort(r):
            await r.abort()
        await pg.context.route(re.compile(r"/cart/(add|change|update|clear)"), _abort)
        sid = await pg.evaluate("() => document.querySelector('.clx-pk').dataset.sectionId")
        SK, SKB = '[id="pp-sticky-atc-%s"]' % sid, '[id="pp-sticky-atc-btn-%s"]' % sid
        res["sheet_parent"] = await pg.evaluate("() => document.querySelector('.clx-pk-sheet').parentElement.tagName")
        geom = lambda: pg.evaluate("""() => { const a = document.querySelector('.clx-pk [data-pk-atc]').getBoundingClientRect(); const n = document.querySelector('[id^="pdp-add-to-bag-"]').getBoundingClientRect();
            return {atcBottom: a.bottom + scrollY, nativeBottom: n.bottom + scrollY, vh: innerHeight}; }""")
        g = await geom(); res["before"] = g
        # F2 + F5 (CSS, appended after the widget so it has an in-place edit's cascade position) and F4 (JS)
        F2 = 'body.hl-pdp-page #MainContent .shopdev [data-hl-block="custom_liquid"]:has(> #clx-pk-%s){margin-bottom:0!important}' % sid
        SB = 'body.hl-pdp-page #MainContent #pp-sticky-atc-%s' % sid
        F5 = (SB + '.pp-sticky-atc{opacity:0;transition:opacity .5s,display .5s allow-discrete}' + SB + '.pp-sticky-atc.visible{opacity:1}'
              + '@starting-style{' + SB + '.pp-sticky-atc.visible{opacity:0}}')
        await pg.evaluate("css => { const st = document.createElement('style'); st.id = 'r2-fix'; st.textContent = css; document.body.appendChild(st); }", F2 + F5)
        await pg.wait_for_timeout(400)
        res["F4_offset"] = await pg.evaluate("""(sid) => { const n = document.getElementById('pdp-add-to-bag-' + sid), a = document.querySelector('.clx-pk [data-pk-atc]');
            n.style.setProperty('position', 'relative', 'important'); n.style.setProperty('top', '0px', 'important');
            const d = n.getBoundingClientRect().bottom - a.getBoundingClientRect().bottom; n.style.setProperty('top', (-Math.round(d)) + 'px', 'important'); return d; }""", sid)
        g = await geom(); res["after"] = g
        res["band"] = await pg.evaluate("""() => { const a = document.querySelector('.clx-pk [data-pk-atc]').getBoundingClientRect(); const x = document.querySelector('.pdp-cross-sell-tabs-section').getBoundingClientRect(); return Math.round((x.top - a.bottom) * 10) / 10; }""")
        res["threshold"] = await L.sticky_threshold(pg, SK, SKB, int(g["atcBottom"] - g["vh"] + 40), int(g["atcBottom"] + 300), wait=900)
        if res["threshold"].get("threshold"):
            res["threshold"]["atc_bottom_vs_viewport_top"] = round(res["threshold"]["threshold"] - g["atcBottom"], 1)
        # fade timeline: hidden -> shown -> hidden
        tl_js = """async (sel) => { const el = document.querySelector(sel); const out = []; const t0 = performance.now();
            for (let i = 0; i < 14; i++) { const cs = getComputedStyle(el); out.push([Math.round(performance.now() - t0), cs.display, Math.round(parseFloat(cs.opacity) * 100) / 100]); await new Promise(r => setTimeout(r, 60)); }
            return out; }"""
        await L.scroll_to(pg, int(g["atcBottom"] - g["vh"] / 2)); await pg.wait_for_timeout(1200)
        await L.scroll_to(pg, int(g["atcBottom"] + 300)); res["fade_in"] = await pg.evaluate(tl_js, SK)
        await L.scroll_to(pg, int(g["atcBottom"] - g["vh"] / 2)); res["fade_out"] = await pg.evaluate(tl_js, SK)
        await L.scroll_to(pg, int(g["atcBottom"] + 300)); res["shown"] = await L.sticky_state(pg, SK, SKB, 900)
    L.dump(res, "fixverify3_%s" % site)
    print(json.dumps(res, indent=0)[:3000])


if __name__ == "__main__":
    asyncio.run(main(*(sys.argv[1:] or [])))
