"""QA for True Classic's gallery LOOK on the pack page (snippets/clx-pack-tcgallery.liquid).

    python audit/gallery/qa_tcgallery.py            # dev
    python audit/gallery/qa_tcgallery.py --live     # live (read-only)

Desktop 1440: TC's two 608 px columns, a 69 x 87 thumbnail rail (gap 12) beside ONE 4:5 photo (527 px), 20 x 60 arrows
8 px in that loop, hover zoom x3, no lightbox. Phone 390: full-bleed, the first two photos paired (195 px each, the strip
244 px tall), 488 px from the next slide, a 4 px progress bar, no thumbnails, a tap opens nothing.
"""
import celeste_qa_ua  # noqa: F401  (CelesteQAbot on every store request)
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import harness as H  # noqa: E402

LIVE = "--live" in sys.argv
PK = "pk_live" if LIVE else "pk"
DATA = os.path.join(os.path.dirname(HERE), "data", "gallery")

DESK_JS = """() => {
  const sid = document.querySelector('[data-clx-pk]').dataset.sectionId; const g = document.getElementById('pdp-media-grid-' + sid);
  const r = e => { if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.x), Math.round(b.y), Math.round(b.width), Math.round(b.height)]; };
  const shell = g.closest('.pdp-product-shell'); const cols = shell ? getComputedStyle(shell).gridTemplateColumns : '';
  const thumbs = [...document.querySelectorAll('.clx-tcg-rail .clx-tcg-thumb')];
  const shown = [...g.children].filter(e => e.classList.contains('pdp-media-item') && getComputedStyle(e).display !== 'none');
  const act = thumbs.find(t => t.getAttribute('aria-current') === 'true');
  return {cols, grid: r(g), thumb: r(thumbs[0]), gap: thumbs.length > 1 ? Math.round(thumbs[1].getBoundingClientRect().y - thumbs[0].getBoundingClientRect().bottom) : null,
          n: thumbs.length, shown: shown.map(e => e.dataset.mediaId), act: act ? +act.dataset.k : -1,
          ring: act ? getComputedStyle(act, '::after').borderTopWidth + ' ' + getComputedStyle(act, '::after').borderTopColor : null,
          prev: r(document.querySelector('.clx-tcg-arrow--prev')), next: r(document.querySelector('.clx-tcg-arrow--next')),
          vis: [...g.children].filter(e => e.classList.contains('is-visible')).map(e => e.dataset.mediaId)};
}"""
PHONE_JS = """() => {
  const sid = document.querySelector('[data-clx-pk]').dataset.sectionId; const g = document.getElementById('pdp-media-grid-' + sid);
  const v = [...g.children].filter(e => e.classList.contains('is-visible'));
  const bar = document.querySelector('.clx-tcg-bar > i'); const rail = document.getElementById('pdp-mobile-media-thumbs-' + sid);
  return {gw: Math.round(g.getBoundingClientRect().width), gh: Math.round(g.getBoundingClientRect().height), n: v.length,
          w0: Math.round(v[0].getBoundingClientRect().width), w1: Math.round(v[1].getBoundingClientRect().width), w2: v[2] ? Math.round(v[2].getBoundingClientRect().width) : null,
          bar: bar ? Math.round(bar.getBoundingClientRect().width) : null, railShown: rail ? getComputedStyle(rail).display !== 'none' : false};
}"""
OVERLAY_JS = "() => { const o = document.querySelector('.pdp-zoom-overlay'); return !!(o && o.classList.contains('is-open')); }"


async def main():
    report, fails = {}, []
    def ok(name, cond, info=None):
        report[name] = {"pass": bool(cond), "info": info}
        if not cond: fails.append(name)
        print(("  PASS " if cond else "  FAIL ") + name + ("" if cond else "  " + json.dumps(info)[:600]))
    async with H.session() as s:
        # ------------------------------------------------------------------ desktop
        pg = await s.open(PK, "d")
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.evaluate("() => window.scrollTo(0, 0)"); await pg.wait_for_timeout(600)
        d = await pg.evaluate(DESK_JS)
        ok("d TC's two 608 px columns", d["cols"].startswith("608px 608px"), d["cols"])
        ok("d one 4:5 photo, 527 px wide", len(d["shown"]) == 1 and d["grid"][2] == 527 and abs(d["grid"][3] - 659) <= 1, {"grid": d["grid"], "shown": d["shown"]})
        ok("d rail: one 69x87 thumbnail per photo, 12 px apart, the first ringed", d["n"] == len(d["vis"]) and d["thumb"][2:] == [69, 87] and d["gap"] == 12
           and d["act"] == 0 and d["ring"] and d["ring"].startswith("2px"), d)
        ok("d arrows 20x60, 8 px in, vertically centred", d["prev"][2:] == [20, 60] and d["prev"][0] - d["grid"][0] == 8
           and (d["grid"][0] + d["grid"][2]) - (d["next"][0] + d["next"][2]) == 8 and abs((d["prev"][1] + 30) - (d["grid"][1] + d["grid"][3] / 2)) <= 1, d)
        await pg.click(".clx-tcg-arrow--next"); await pg.wait_for_timeout(200)
        d2 = await pg.evaluate(DESK_JS)
        await pg.click(".clx-tcg-arrow--prev"); await pg.click(".clx-tcg-arrow--prev"); await pg.wait_for_timeout(200)
        d3 = await pg.evaluate(DESK_JS)
        ok("d next shows photo 2, prev from photo 1 loops to the last", d2["shown"] == [d["vis"][1]] and d2["act"] == 1 and d3["shown"] == [d["vis"][-1]] and d3["act"] == d["n"] - 1,
           {"next": d2["shown"], "loop": d3["shown"], "last": d["vis"][-1]})
        await pg.click(".clx-tcg-rail .clx-tcg-thumb >> nth=2"); await pg.wait_for_timeout(200)
        d4 = await pg.evaluate(DESK_JS)
        ok("d a thumbnail click shows its photo", d4["shown"] == [d["vis"][2]] and d4["act"] == 2, d4["shown"])
        g = d4["grid"]
        await pg.mouse.move(g[0] + g[2] * 0.3, g[1] + g[3] * 0.4); await pg.wait_for_timeout(250)
        z = await pg.evaluate("""() => { const g = document.querySelector('.clx-tcg-stage .pdp-image-grid'); const im = g.querySelector('.clx-tcg-cur img');
          return {cls: g.classList.contains('clx-tcg-zoom'), tf: getComputedStyle(im).transform, origin: getComputedStyle(im).transformOrigin}; }""")
        ok("d hover zooms x3 at the pointer", z["cls"] and z["tf"].startswith("matrix(3, 0, 0, 3"), z)
        await pg.mouse.click(g[0] + g[2] * 0.5, g[1] + g[3] * 0.5); await pg.wait_for_timeout(400)
        ok("d a click opens no lightbox", not await pg.evaluate(OVERLAY_JS))
        await pg.mouse.move(5, 5)
        # a pack switch resets to photo 1 and rebuilds the rail
        await pg.evaluate("() => { const r = document.querySelector('[data-pk-tier][value=\"3\"]'); if (r) r.click(); }"); await pg.wait_for_timeout(900)
        d5 = await pg.evaluate(DESK_JS)
        ok("d a pack switch shows the new pack's photo first, rail rebuilt", d5["shown"] == [d5["vis"][0]] and d5["vis"][0].startswith("pk-hero-3") and d5["n"] == len(d5["vis"]) and d5["act"] == 0, d5)
        await H.page_shot(pg, "gallery/tc_look_%s_d" % ("live" if LIVE else "dev"))
        ok("d no page errors", not errs, errs[:4])
        # ------------------------------------------------------------------ phone
        pg = await s.open(PK, "m")
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.evaluate("() => window.scrollTo(0, 0)"); await pg.wait_for_timeout(500)
        m = await pg.evaluate(PHONE_JS)
        ok("m full-bleed, first two photos paired (195 + 195), strip 244 tall", m["gw"] == 390 and m["w0"] == 195 and m["w1"] == 195 and m["w2"] == 390 and abs(m["gh"] - 244) <= 1, m)
        ok("m 4 px progress bar at 1/%d, no thumbnails" % (m["n"] - 1), m["bar"] == round(390 / (m["n"] - 1)) and not m["railShown"], m)
        # a swipe starts with a touch: the gallery holds the strip on photo 1 until the shopper moves it
        await pg.evaluate("() => { const g = document.querySelector('.clx-tcg-stage .pdp-image-grid'); g.dispatchEvent(new Event('touchstart', {bubbles: true})); g.scrollLeft = g.clientWidth; }"); await pg.wait_for_timeout(700)
        m2 = await pg.evaluate(PHONE_JS)
        ok("m next slide: strip 488 tall, bar at 2/%d" % (m["n"] - 1), abs(m2["gh"] - 488) <= 1 and m2["bar"] == round(390 * 2 / (m["n"] - 1)), m2)
        await pg.evaluate("() => { const g = document.querySelector('.clx-tcg-stage .pdp-image-grid'); g.scrollLeft = 0; }"); await pg.wait_for_timeout(700)
        m3 = await pg.evaluate(PHONE_JS)
        ok("m back on the first slide: 244 tall again", abs(m3["gh"] - 244) <= 1, m3)
        await pg.evaluate("() => { const i = document.querySelector('.clx-tcg-stage .pdp-media-item.is-visible img'); i.click(); }"); await pg.wait_for_timeout(400)
        ok("m a tap opens nothing", not await pg.evaluate(OVERLAY_JS))
        await H.shot(pg, ".pdp-media-panel", "gallery/tc_look_%s_m" % ("live" if LIVE else "dev"))
        ok("m no page errors", not errs, errs[:4])
    json.dump(report, open(os.path.join(DATA, "qa_tcgallery_live.json" if LIVE else "qa_tcgallery.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("\n%d checks, %d failed%s" % (len(report), len(fails), (": " + ", ".join(fails)) if fails else ""))
    return not fails


if __name__ == "__main__":
    sys.exit(0 if asyncio.run(main()) else 1)
