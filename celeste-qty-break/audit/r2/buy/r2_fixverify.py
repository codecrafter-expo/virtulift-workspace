"""Round-2: verify the proposed fixes in a throwaway headless page (CSS injected into this page only, never saved anywhere)
and capture Celeste type blocks for the composites.  python r2_fixverify.py us m   (1 page load)."""
import asyncio, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2lib as L
H = L.H

# F1: the code row's single grid track may not grow past the column; the button gives way down to "Apply Code" + 2x8px
FIX_DC = ".clx-pk__dc{grid-template-columns:minmax(0,1fr)}.clx-pk__dc-btn{min-width:92px;padding-left:8px;padding-right:8px}"
# F2: TC's 12px between the button and the next module (the theme adds 14/16px under the custom_liquid block)
FIX_GAP = "body.hl-pdp-page #MainContent .shopdev [data-hl-block=\"custom_liquid\"]:has(> .clx-pk){margin-bottom:0!important}"


async def main(site, vp):
    res = {"site": site, "vp": vp}
    name = lambda st: "cl_%s_%s_%s" % (site, vp, st)
    async with H.session() as s:
        pg = await s.open(site, vp)

        async def _abort(r):
            await r.abort()
        await pg.context.route(re.compile(r"/cart/(add|change|update|clear)"), _abort)

        async def js(code, wait=800):
            r = await pg.evaluate(code); await pg.wait_for_timeout(wait); return r
        tier = lambda n: js("() => { const i = document.querySelector('.clx-pk [data-pk-tier][value=\"%d\"]'); i.closest('label').click(); return i.checked; }" % n, 900)
        dcmap = {k: L.CL[k] for k in ("row", "dc", "dc_content", "dc_details", "dc_offer", "dc_btn", "dc_btn_text", "dc_price")}

        async def dcrow(tag):
            out = {}
            for q in (1, 3, 6):
                await tier(q)
                await H.to(pg, ".clx-pk .clx-pk__dc"); await pg.wait_for_timeout(300)
                m = await L.measure(pg, dcmap)
                out["t%d" % q] = {k: (v["x"], v["w"], v["h"], v.get("lines")) for k, v in m.items() if v}
                out["t%d" % q]["btnRight"] = round(m["dc_btn"]["x"] + m["dc_btn"]["w"], 1)
                out["t%d" % q]["colRight"] = round(m["row"]["x"] + m["row"]["w"], 1)
                out["t%d" % q]["textFits"] = await pg.evaluate("() => { const b = document.querySelector('.clx-pk [data-pk-dc-btn]'); const t = b.querySelector('[data-pk-dc-btn-text]'); const r = document.createRange(); r.selectNodeContents(t); const tr = r.getBoundingClientRect(), br = b.getBoundingClientRect(); return tr.left >= br.left - 0.5 && tr.right <= br.right + 0.5; }")
                out["t%d_shot" % q] = await L.region(pg, [".clx-pk .clx-pk__price-row"], name("%s_t%d" % (tag, q)))
            out["docSW"] = await pg.evaluate("() => document.documentElement.scrollWidth")
            return out

        res["before"] = await dcrow("dc_before")
        await pg.evaluate("css => { const st = document.createElement('style'); st.id = 'r2-fix'; st.textContent = css; document.head.appendChild(st); }", FIX_DC)
        res["after"] = await dcrow("dc_after")
        await pg.evaluate("() => document.getElementById('r2-fix').remove()")

        # the band under the main button: before / after F2, and what sits there
        band_js = """() => { const atc = document.querySelector('.clx-pk [data-pk-atc]').getBoundingClientRect(); const top = atc.bottom + scrollY;
            const panel = document.querySelector('.clx-pk').closest('.m-product-info--wrapper') || document.body; const out = [];
            for (const e of panel.children) { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e);
              if (r.top + scrollY < top - 2 || r.top + scrollY > top + 140) continue;
              out.push({hlb: e.getAttribute('data-hl-block'), cls: String(e.className).slice(0, 60), y: Math.round(r.top + scrollY), h: Math.round(r.height), mar: cs.margin, pad: cs.padding, disp: cs.display, vis: cs.visibility}); }
            let nxt = null; const all = [...document.querySelectorAll('body *')]; const R = document.querySelector('.clx-pk'); const i = all.indexOf(R);
            for (let k = i + 1; k < all.length; k++) { const e = all[k]; if (R.contains(e) || e.closest('.clx-pk-sheet')) continue; const cs = getComputedStyle(e); const r = e.getBoundingClientRect();
              if (cs.visibility === 'hidden' || cs.display === 'none' || r.height < 2 || r.width < 2 || cs.position === 'fixed') continue; if (r.bottom < atc.bottom + 1) continue; if (r.top + scrollY < top - 1) continue; nxt = {cls: String(e.className).slice(0, 60), top: Math.round(r.top + scrollY), gap: Math.round((r.top + scrollY - top) * 10) / 10}; break; }
            return {blocks: out, next: nxt}; }"""
        await tier(3)
        res["band_before"] = await pg.evaluate(band_js)
        await pg.evaluate("css => { const st = document.createElement('style'); st.id = 'r2-fix2'; st.textContent = css; document.head.appendChild(st); }", FIX_GAP)
        await pg.wait_for_timeout(400)
        res["band_after"] = await pg.evaluate(band_js)
        await pg.evaluate("() => document.getElementById('r2-fix2').remove()")

        # Celeste type blocks for the composites (states that match TC's round-1 block captures)
        blocks = {}
        async def blockshots(state):
            for i, sel in enumerate([".clx-pk__qty", ".clx-pk__colors", ".clx-pk__bundle", ".clx-pk__price-row", ".clx-pk__ship", ".clx-pk__buy"]):
                loc = pg.locator(".clx-pk " + sel).first
                try:
                    if await loc.count() and await loc.is_visible():
                        await loc.scroll_into_view_if_needed(); await pg.wait_for_timeout(700)
                        path = os.path.join(L.RAW, "blocks", "%s_%s_%s_%d.png" % (site, state, vp, i))
                        os.makedirs(os.path.dirname(path), exist_ok=True)
                        await loc.screenshot(path=path, timeout=60000); blocks["%s_%d" % (state, i)] = path
                except Exception as e:
                    blocks["%s_%d" % (state, i)] = "FAILED %r" % str(e)[:80]
        await tier(1); await blockshots("default1")
        await tier(3); await blockshots("default3")
        hit = await pg.evaluate("""() => { for (const b of document.querySelectorAll('.pdp-option-selector[data-option-value]')) { const r = b.getBoundingClientRect(); if (r.width < 4) continue;
              if (/^(m|medium)$/i.test(b.getAttribute('data-option-value').trim())) { b.scrollIntoView({block: 'center'}); b.click(); return true; } } return false; }""")
        await pg.wait_for_timeout(1300)
        await js("() => { const b = document.querySelector('.clx-pk__tile-btn[aria-checked=\"true\"] [data-pk-edit]') || document.querySelector('.clx-pk [data-pk-edit]'); if (b) b.click(); }", 1300)
        await blockshots("customize3_M")
        await tier(6); await js("() => { const b = document.querySelector('.clx-pk [data-pk-edit]'); if (b) b.click(); }", 1300)
        await blockshots("customize6_M")
        await js("() => { const b = document.querySelector('.clx-pk [data-pk-slot-filled]'); if (b) b.click(); }", 1500)
        res["popup_edit_shot"] = await L.vshot(pg, name("popup_edit_M_v"))
        res["blocks"] = blocks
    L.dump(res, "fixverify_%s_%s" % (site, vp))
    for k in ("before", "after"):
        for q in ("t1", "t3", "t6"):
            v = res[k][q]; print(k, q, "btn", v["dc_btn"], "details", v["dc_details"], "offer lines", v["dc_offer"][3], "btnRight", v["btnRight"], "col", v["colRight"], "textFits", v["textFits"])
        print(k, "docSW", res[k]["docSW"])
    print("band before", res["band_before"]["next"], "after", res["band_after"]["next"])
    for b in res["band_before"]["blocks"]:
        print("  ", b)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2]))
