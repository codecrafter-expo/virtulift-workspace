"""Row 11 on desktop, frame by frame: a requestAnimationFrame loop (installed before any page script) logs the rendered
opacity of the tier block and colours block, their classes and whether they are on screen, plus first-contentful-paint;
a filmstrip of the buy column is captured while it happens.   usage: python t_anim.py us d"""
import asyncio, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2b
from r2b import H
from PIL import Image, ImageDraw

SITE = sys.argv[1] if len(sys.argv) > 1 else "us"
VP = sys.argv[2] if len(sys.argv) > 2 else "d"
HERE = os.path.dirname(os.path.abspath(__file__))

RAF_JS = r"""
(() => {
  window.__op = {}; window.__opLast = {};
  const SEL = {qty: '.clx-pk__qty', colors: '.clx-pk__colors', price: '.clx-pk__price-row'};
  const tick = () => {
    const now = Math.round(performance.now());
    for (const k in SEL) {
      const el = document.querySelector(SEL[k]); if (!el) continue;
      const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
      const st = (Math.round(parseFloat(cs.opacity) * 10) / 10) + '|' + (el.classList.contains('clx-pk-anim') ? 'A' : '-') + (el.classList.contains('is-visible') ? 'V' : '-') + '|' + (r.top < innerHeight && r.bottom > 0 && r.height > 0 ? 'in' : 'out');
      if (st !== window.__opLast[k]) { (window.__op[k] = window.__op[k] || []).push(now + ' ' + st); window.__opLast[k] = st; }
    }
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
  document.addEventListener('DOMContentLoaded', () => { window.__dcl = Math.round(performance.now()); });
})();
"""


async def main():
    out = {"site": SITE, "vp": VP}
    frames = []
    async with H.session() as s:
        if s.browser is None:
            s.browser = await s.pw.chromium.launch(headless=True)
        ctx = await s.browser.new_context(**dict(H.VIEWPORTS[VP], user_agent=H.VIEWPORTS[VP]["user_agent"] + " " + H.QA_UA_TOKEN))   # QA bot token
        s.contexts.append(ctx)
        await ctx.add_init_script(RAF_JS)

        async def _v(route):
            if r2b.VENDOR_RE.search(route.request.url):
                await route.abort()
            else:
                await route.continue_()
        await ctx.route(r2b.VENDOR_ROUTE, _v)
        pg = await ctx.new_page()
        t0 = time.time()
        await pg.goto(H.URLS[SITE], wait_until="commit", timeout=90000)
        # filmstrip: every ~350ms once the widget exists, until 2s after the tiers are visible (cap 40 frames / 40s)
        seen_vis = None
        while time.time() - t0 < 40 and len(frames) < 40:
            try:
                st = await pg.evaluate("""() => { const q = document.querySelector('.clx-pk__qty'); if (!q) return null; const r = document.querySelector('.clx-pk').getBoundingClientRect();
                    return {t: Math.round(performance.now()), op: getComputedStyle(q).opacity, cls: q.className, top: Math.round(r.top), dcl: window.__dcl || null}; }""")
            except Exception:
                st = None
            if st:
                if st["top"] < 900:
                    p = os.path.join(r2b.SHOTS, "anim_%s_%s_%02d.png" % (SITE, VP, len(frames)))
                    os.makedirs(r2b.SHOTS, exist_ok=True)
                    try:
                        await pg.screenshot(path=p, clip={"x": 820, "y": 0, "width": 620, "height": 900} if VP == "d" else None)
                        frames.append({"path": p, **st})
                    except Exception:
                        pass
                if "is-visible" in st["cls"] and seen_vis is None:
                    seen_vis = time.time()
                if seen_vis and time.time() - seen_vis > 2.0:
                    break
            await pg.wait_for_timeout(350)
        await pg.wait_for_timeout(1500)
        out["op"] = await pg.evaluate("() => window.__op")
        out["dcl"] = await pg.evaluate("() => window.__dcl")
        out["paint"] = await pg.evaluate("() => performance.getEntriesByType('paint').map(p => p.name + ' ' + Math.round(p.startTime))")
        out["theme"] = await pg.evaluate("() => window.Shopify && Shopify.theme && Shopify.theme.id")
        await ctx.close()
    if out["theme"] != H.DEV_THEME:
        print("WRONG THEME", out["theme"])
    out["frames"] = [{k: v for k, v in f.items() if k != "path"} | {"file": os.path.basename(f["path"])} for f in frames]
    r2b.dump(out, "anim_%s_%s" % (SITE, VP))
    print("FCP", out["paint"], "DCL", out["dcl"])
    for k, v in (out["op"] or {}).items():
        print(k, v[:14], "...", v[-3:])
    # composite: up to 8 frames that show the change (first visible, fading out, hidden, fading in, final)
    pick, last = [], None
    for f in frames:
        key = (round(float(f["op"]), 1), "clx-pk-anim" in f["cls"], "is-visible" in f["cls"])
        if key != last:
            pick.append(f)
            last = key
    pick = pick[:8]
    if pick:
        ims = [Image.open(f["path"]) for f in pick]
        w = sum(i.width // 2 for i in ims) + 10 * (len(ims) + 1)
        h = max(i.height // 2 for i in ims) + 50
        comp = Image.new("RGB", (w, h), "white")
        d = ImageDraw.Draw(comp)
        x = 10
        for f, im in zip(pick, ims):
            sm = im.resize((im.width // 2, im.height // 2))
            comp.paste(sm, (x, 40))
            d.text((x, 6), "t=%dms op=%s" % (f["t"], f["op"]), fill="black")
            d.text((x, 20), ("anim " if "clx-pk-anim" in f["cls"] else "") + ("visible" if "is-visible" in f["cls"] else ""), fill="black")
            x += sm.width + 10
        cp = os.path.join(HERE, "film_anim_%s_%s.png" % (SITE, VP))
        comp.save(cp)
        print("composite", cp, len(pick), "frames")


asyncio.run(main())
