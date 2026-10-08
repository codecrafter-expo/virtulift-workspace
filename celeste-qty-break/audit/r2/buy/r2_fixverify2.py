"""Round-2: the code-row fix F1 exactly as proposed (L702 track + L719 min-width/padding), previewed with the specificity an
in-place edit would have, on Scrunch (widest code price, $127.84) at 390 / 393 / 412 / 430 px. 1 page load. Read-only."""
import asyncio, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2lib as L
H = L.H
# appended to <body> so it lands AFTER the widget's own <style> - the same cascade position an edit of L702/L719 has
FIX = ".clx-pk__dc{grid-template-columns:minmax(0,1fr)}.clx-pk__dc-btn{min-width:92px;padding:6px 8px}"


async def main(site="sc"):
    res = {"site": site, "widths": {}}
    async with H.session() as s:
        pg = await s.open(site, "m")

        async def _abort(r):
            await r.abort()
        await pg.context.route(re.compile(r"/cart/(add|change|update|clear)"), _abort)
        tier = lambda n: pg.evaluate("() => { const i = document.querySelector('.clx-pk [data-pk-tier][value=\"%d\"]'); i.closest('label').click(); }" % n)
        mp = {k: L.CL[k] for k in ("row", "dc", "dc_content", "dc_details", "dc_offer", "dc_btn", "dc_btn_text")}

        async def rows(tag, shots=False):
            out = {}
            for q in (1, 3, 6):
                await tier(q); await pg.wait_for_timeout(700)
                await H.to(pg, ".clx-pk .clx-pk__dc"); await pg.wait_for_timeout(300)
                m = await L.measure(pg, mp)
                fits = await pg.evaluate("() => { const b = document.querySelector('.clx-pk [data-pk-dc-btn]'); const t = b.querySelector('[data-pk-dc-btn-text]'); const r = document.createRange(); r.selectNodeContents(t); const tr = r.getBoundingClientRect(), br = b.getBoundingClientRect(); return {padL: getComputedStyle(b).paddingLeft, textW: Math.round(tr.width * 10) / 10, inside: tr.left >= br.left + 2 && tr.right <= br.right - 2}; }")
                out["t%d" % q] = {"btn": [m["dc_btn"]["x"], m["dc_btn"]["w"], m["dc_btn"]["h"]], "details": m["dc_details"]["w"], "offerLines": m["dc_offer"]["lines"],
                                  "row": m["dc"]["h"], "btnRight": round(m["dc_btn"]["x"] + m["dc_btn"]["w"], 1), "colRight": round(m["row"]["x"] + m["row"]["w"], 1), "text": fits}
                if shots:
                    out["t%d" % q]["shot"] = await L.region(pg, [".clx-pk .clx-pk__price-row"], "cl_%s_m_dc_%s_t%d" % (site, tag, q))
            return out

        for w, h in ((390, 844), (393, 852), (412, 915), (430, 932)):
            await pg.set_viewport_size({"width": w, "height": h}); await pg.wait_for_timeout(600)
            before = await rows("before%d" % w, shots=False)
            await pg.evaluate("css => { const st = document.createElement('style'); st.id = 'r2-fix'; st.textContent = css; document.body.appendChild(st); }", FIX)
            after = await rows("after2", shots=(w == 390))
            # loading state inside the narrowest button: the spinner must fit
            await pg.evaluate("() => document.getElementById('r2-fix').remove()")
            res["widths"][w] = {"before": before, "after": after}
            print(w, "before", {q: (v["btn"][1], v["btnRight"], v["colRight"], v["offerLines"]) for q, v in before.items()})
            print(w, "after ", {q: (v["btn"][1], v["btnRight"], v["colRight"], v["offerLines"], v["text"]["inside"]) for q, v in after.items()})
    L.dump(res, "fixverify2_%s" % site)


if __name__ == "__main__":
    asyncio.run(main(*(sys.argv[1:] or [])))
