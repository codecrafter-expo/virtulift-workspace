"""Click / snapshot helpers shared by the later gallery runs (g06+). Re-sweeps late promo overlays
(TC's FALL SALE takeover locks <body> with position:fixed) before every click and snapshot, unless the
custom-pack sheet is open. Clicks resolve VISIBLE elements; off-screen targets fall back to element.click()."""
import json, os
from gal import H, gal, brief, save

PICK_JS = r"""([sel0, frac, doScroll]) => {
  const [sel, txt] = sel0.split('@@');
  const vis = e => { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return r.width > 2 && r.height > 2 && cs.visibility !== 'hidden' && cs.display !== 'none'; };
  const els = [...document.querySelectorAll(sel)].filter(e => !txt || (e.innerText || '').replace(/\s+/g, ' ').trim() === txt).filter(vis);
  if (!els.length) return {n: 0, all: document.querySelectorAll(sel).length};
  const e = els[0];
  if (doScroll) e.scrollIntoView({block: 'center', inline: 'center', behavior: 'instant'});
  const r = e.getBoundingClientRect();
  return {n: els.length, all: document.querySelectorAll(sel).length, x: r.x + r.width / 2, y: r.y + r.height * frac, vh: innerHeight, tag: e.tagName, cls: String(e.className).slice(0, 80), text: (e.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 60)};
}"""

JSCLICK = r"""([sel, txt]) => { const els = [...document.querySelectorAll(sel)].filter(e => !txt || (e.innerText || '').replace(/\s+/g, ' ').trim() === txt).filter(e => e.getBoundingClientRect().width > 2); if (els[0]) { els[0].click(); return true; } return false; }"""

NOSMOOTH = "() => { const s = document.createElement('style'); s.textContent = 'html, body, * { scroll-behavior: auto !important; }'; document.head.appendChild(s); }"

SHEET_OPEN = "() => { const o = document.querySelector('t-custom-pack [data-fs-overlay]'); return !!(o && o.dataset.open === 'true'); }"


class Run:
    def __init__(self, tag, vp):
        self.tag, self.vp, self.log = tag, vp, []

    async def desweep(self, pg):
        if not await pg.evaluate(SHEET_OPEN):
            await H.sweep(pg)

    async def click(self, pg, name, sel, frac=0.5, wait=3000):
        await self.desweep(pg)
        p = await pg.evaluate(PICK_JS, [sel, frac, True])
        if not p.get("n"):
            print("!! %s: no visible match for %s (all=%s)" % (name, sel, p.get("all")))
            self.log.append({"step": name, "error": "no visible match", "sel": sel, "all": p.get("all")})
            return False
        await pg.wait_for_timeout(350)
        p = await pg.evaluate(PICK_JS, [sel, frac, False])
        hit = await pg.evaluate(r"""([x, y, sel0]) => { const [sel, txt] = sel0.split('@@'); const e = document.elementFromPoint(x, y); if (!e) return {ok: false, top: null};
            const t = [...document.querySelectorAll(sel)].filter(z => !txt || (z.innerText || '').replace(/\s+/g, ' ').trim() === txt).find(z => z.getBoundingClientRect().width > 2);
            return {ok: !!(t && (t === e || t.contains(e) || e.contains(t))), top: e.tagName + '.' + String(e.className).slice(0, 60) + '#' + e.id}; }""", [p["x"], p["y"], sel]) if 0 <= p["y"] <= p["vh"] else {"ok": False, "top": "offscreen"}
        p["hit"] = hit
        if hit["ok"]:
            await pg.mouse.click(p["x"], p["y"])
            p["how"] = "mouse"
        else:
            sel1, txt = (sel.split("@@") + [None])[:2]
            await pg.evaluate(JSCLICK, [sel1, txt])
            p["how"] = "js"
            print("   (%s: js click, y=%s, top=%s)" % (name, round(p["y"]), hit.get("top")))
        self.log.append({"step": name + "_click", "pick": p})
        await pg.wait_for_timeout(wait)
        return True

    async def gshot(self, pg, tag):
        await pg.evaluate("() => { const m = document.querySelector('.liquid-pdp__gallery-main'); if (m) m.scrollIntoView({block: 'start', behavior: 'instant'}); }")
        await pg.wait_for_timeout(500)
        r = await pg.evaluate("() => { const m = document.querySelector('.liquid-pdp__gallery-main'); const r = m.getBoundingClientRect(); return {x: r.x, y: r.y, w: r.width, h: r.height}; }")
        y0 = max(0, r["y"] - 2)
        path = os.path.join(H.SHOTS, "gallery", "%s_%s_%s.png" % (self.tag, self.vp, tag))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        w = pg.viewport_size["width"]
        if self.vp == "d":   # gallery column only (+ thumbs)
            await pg.screenshot(path=path, clip={"x": 0, "y": y0, "width": min(w, r["x"] + r["w"] + 8), "height": max(40, min(r["h"] + 6, pg.viewport_size["height"] - y0))})
        else:
            await pg.screenshot(path=path, clip={"x": 0, "y": y0, "width": w, "height": max(40, min(r["h"] + 6, pg.viewport_size["height"] - y0))})
        return path

    async def snap(self, pg, tag, note="", shot=True, sel=None, full=False):
        await pg.wait_for_timeout(300)
        await self.desweep(pg)
        g = await gal(pg, sel)
        entry = {"step": tag, "note": note, "gallery": g}
        self.log.append(entry)
        print("\n### %s  %s" % (tag, note))
        print(brief(g))
        if shot and "error" not in g:
            try:
                entry["shot"] = await (H.page_shot(pg, "gallery/%s_%s_%s" % (self.tag, self.vp, tag)) if full else self.gshot(pg, tag))
            except Exception as e:
                entry["shotErr"] = str(e)
        return g

    def save(self, name):
        return save(self.log, name)
