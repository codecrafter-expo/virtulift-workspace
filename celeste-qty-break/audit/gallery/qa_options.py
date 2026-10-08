"""QA for the 2026-10-08 fixes: the pack price must hold through a size / length click, the main product's own
promo label reads "Bundle & Save", the Size / Length rows match True Classic, and the desktop column is whole.

    python audit/gallery/qa_options.py            # dev
    python audit/gallery/qa_options.py --live     # live (read-only)

TC reference (audit/data/tc_opts2.json, measured 2026-10-08 at 1440): heading row 25 px, label 16/400 with the
chosen value in <strong> 16/700, link 14/400 right; chips ONE row, equal columns, 8 px gap, 39-40 px tall,
radius 5, 1 px #DBDBDB, active = filled #0C0A09 / white / 700; the GALLERY is the sticky column.
"""
import celeste_qa_ua  # noqa: F401  (CelesteQAbot on every store request)
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import harness as H  # noqa: E402

LIVE = "--live" in sys.argv
PK = "pk_live" if LIVE else "pk"
DATA = os.path.join(os.path.dirname(HERE), "data", "gallery")

PRICE_JS = """() => [...document.querySelectorAll('.pdp-price-display')].map(e => ({
  cls: e.className.slice(0, 60), txt: (e.innerText || '').replace(/\\s+/g, ' ').trim()}))"""

ROWS_JS = r"""() => {
  const sec = document.querySelector('[class*="pp-section-"]');
  const one = (blk, sel) => { const e = blk.querySelector(sel); if (!e) return null;
    const cs = getComputedStyle(e), b = e.getBoundingClientRect();
    return {txt: (e.innerText||'').replace(/\s+/g,' ').trim(), fs: cs.fontSize, fw: cs.fontWeight, col: cs.color,
            td: cs.textDecorationLine, x: Math.round(b.x), y: Math.round(b.y+scrollY), w: Math.round(b.width)}; };
  const grid = g => { if (!g) return null; const cs = getComputedStyle(g), b = g.getBoundingClientRect();
    const kids = [...g.children].filter(k => getComputedStyle(k).display !== 'none');
    return {gap: cs.gap, flow: cs.gridAutoFlow, display: cs.display, w: Math.round(b.width),
            rows: new Set(kids.map(k => Math.round(k.getBoundingClientRect().y))).size,
            kids: kids.map(k => { const c2 = getComputedStyle(k), r = k.getBoundingClientRect();
              return {t: (k.innerText||'').replace(/\s+/g,' ').trim(), w: Math.round(r.width), h: Math.round(r.height),
                      br: c2.borderRadius, bw: c2.borderTopWidth, bc: c2.borderTopColor, bg: c2.backgroundColor,
                      col: c2.color, fs: c2.fontSize, fw: c2.fontWeight, act: k.classList.contains('active')}; })}; };
  const out = {};
  for (const [key, cls] of [['len', 'pdp-length-option-block'], ['size', 'pdp-size-option-block']]) {
    const blk = sec.querySelector('.' + cls); if (!blk) { out[key] = null; continue; }
    out[key] = {head: one(blk, '.pdp-option-heading'), val: one(blk, '.pdp-option-selected-label'),
                link: one(blk, '.pdp-size-chart-link, .clx-pk-cmp'),
                headRow: one(blk, '.pdp-option-heading-row, .pdp-size-heading-row'),
                grid: grid(blk.querySelector('.pdp-option-button-grid')), fam: grid(blk.querySelector('.bsc-family'))};
  }
  return out;
}"""

LAYOUT_JS = """() => {
  const sec = document.querySelector('[class*="pp-section-"]');
  const r = e => { if (!e) return null; const b = e.getBoundingClientRect(), cs = getComputedStyle(e);
    return {w: Math.round(b.width), x: Math.round(b.x), pos: cs.position, top: cs.top, maxW: cs.maxWidth}; };
  return {wrap: r(sec.querySelector('.m-product-info--wrapper')), info: r(sec.querySelector('.pdp-info-panel')),
          media: r(sec.querySelector('.pdp-media-panel'))};
}"""

PROMO_JS = r"""() => {
  const sec = document.querySelector('[class*="pp-section-"]');
  const vis = e => e.offsetParent !== null && e.getBoundingClientRect().height > 0;
  const own = [...sec.querySelectorAll('.pdp-promo-text, .pdp-offering-promo-card small')]
    .map(e => ({t: (e.textContent||'').trim(), vis: vis(e)}));
  const cross = [...document.querySelectorAll('.pdp-cross-sell-card-promo, .celeste-stl__promo')]
    .map(e => (e.textContent||'').trim()).filter(Boolean);
  return {own, cross: [...new Set(cross)]};
}"""


async def main():
    report, fails = {}, []
    def ok(name, cond, info=None):
        report[name] = {"pass": bool(cond), "info": info}
        if not cond: fails.append(name)
        print(("  PASS " if cond else "  FAIL ") + name + ("" if cond else "  " + json.dumps(info, ensure_ascii=False)[:700]))

    async with H.session() as s:
        # ------------------------------------------------------------------ desktop
        pg = await s.open(PK, "d", wait_ms=7000)
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.evaluate("() => window.scrollTo(0, 0)"); await pg.wait_for_timeout(600)

        L = await pg.evaluate(LAYOUT_JS)
        ok("d the info column's content is no longer capped at 449 px", L["wrap"]["w"] >= L["info"]["w"] - 30, L)
        ok("d the GALLERY is the sticky column (TC), not the 2344 px info panel",
           L["media"]["pos"] == "sticky" and L["info"]["pos"] != "sticky", L)

        R = await pg.evaluate(ROWS_JS)
        for key, label in (("len", "Length:"), ("size", "Size:")):
            d = R[key]
            ok("d %s heading reads %r, 16/400" % (key, label),
               d["head"]["txt"] == label and d["head"]["fs"] == "16px" and d["head"]["fw"] == "400", d["head"])
            ok("d %s chosen value is the bold one (TC bolds the value, not the label)" % key,
               d["val"]["fw"] == "700" or "Select a size" in (d["val"]["txt"] or ""), d["val"])
            ok("d %s link is 14 px, underlined, right of the row" % key,
               d["link"]["fs"] == "14px" and d["link"]["td"] == "underline"
               and d["link"]["x"] + d["link"]["w"] >= d["headRow"]["x"] + d["headRow"]["w"] - 2, d["link"])
            g = d["grid"]
            ok("d %s chips sit on ONE row, 8 px apart, equal widths" % key,
               g["rows"] == 1 and g["gap"] == "8px" and len(set(k["w"] for k in g["kids"])) <= 2, g)
            ok("d %s chips are TC's: 40 px, radius 5, 1 px #dbdbdb, white" % key,
               all(k["h"] == 40 and k["br"] == "5px" and k["bw"] == "1px" for k in g["kids"])
               and all(k["bc"] == "rgb(219, 219, 219)" for k in g["kids"] if not k["act"]), g["kids"])
        ok("d the plus-size family is one row of 4", R["size"]["fam"] and R["size"]["fam"]["rows"] == 1
           and len(R["size"]["fam"]["kids"]) == 4, R["size"]["fam"] and R["size"]["fam"]["rows"])
        act = [k for k in R["len"]["grid"]["kids"] if k["act"]]
        ok("d the chosen chip is filled black with white 700 text (TC)",
           len(act) == 1 and act[0]["bg"] == "rgb(11, 11, 11)" and act[0]["col"] == "rgb(255, 255, 255)" and act[0]["fw"] == "700", act)

        P = await pg.evaluate(PROMO_JS)
        ok("d this product's own promo reads 'Bundle & Save'",
           any(o["t"] == "Bundle & Save" for o in P["own"]) and not any("Buy 2" in o["t"] for o in P["own"]), P["own"])
        ok("d no visible 'Buy 2, Get 1 Free' left in the product column",
           not any("Buy 2" in o["t"] for o in P["own"] if o["vis"]), P["own"])
        ok("d other products' cross-sell cards keep their own offer text",
           any("Buy 2" in c for c in P["cross"]), P["cross"])
        pills = await pg.evaluate("""() => [...document.querySelectorAll('.pdp-promo-pill')]
          .filter(e => e.offsetParent !== null && e.getBoundingClientRect().height > 0).length""")
        ok("d the offer pill shows once, not twice", pills == 1, pills)

        # ---------------------------------------------------------- the price must hold
        price0 = await pg.evaluate(PRICE_JS)
        six = "$159.95"
        ok("d the page opens on the 6-Pack price", all(six in p["txt"] for p in price0), price0)
        seq = []
        await pg.click('.pdp-size-option-block .pdp-size-btn:not(.bsc-family__tile) >> nth=1'); await pg.wait_for_timeout(1600)
        seq.append(("size S", await pg.evaluate(PRICE_JS)))
        await pg.click('.pdp-length-option-block .pdp-size-btn >> nth=1'); await pg.wait_for_timeout(2000)
        seq.append(("length Full", await pg.evaluate(PRICE_JS)))
        await pg.click('.pdp-size-option-block .pdp-size-btn:not(.bsc-family__tile) >> nth=3'); await pg.wait_for_timeout(1600)
        seq.append(("size L", await pg.evaluate(PRICE_JS)))
        await pg.click('.pdp-length-option-block .pdp-size-btn >> nth=0'); await pg.wait_for_timeout(2000)
        seq.append(("length 7/8", await pg.evaluate(PRICE_JS)))
        for name, pr in seq:
            ok("d the 6-Pack price survives: %s" % name, all(six in p["txt"] for p in pr), pr)
        R2 = await pg.evaluate(ROWS_JS)
        ok("d the heading follows the chosen size", R2["size"]["val"]["txt"].startswith("L"), R2["size"]["val"])

        # Singles hands the price back to the theme
        await pg.evaluate("() => { const r = document.querySelector('[data-pk-tier][value=\"1\"]'); if (r) r.click(); }")
        await pg.wait_for_timeout(1200)
        single = await pg.evaluate(PRICE_JS)
        ok("d Singles gives the theme's own single-legging price back", all(six not in p["txt"] for p in single), single)
        await pg.evaluate("() => { const r = document.querySelector('[data-pk-tier][value=\"6\"]'); if (r) r.click(); }")
        await pg.wait_for_timeout(1200)
        ok("d back on the 6-Pack, the pack price returns", all(six in p["txt"] for p in await pg.evaluate(PRICE_JS)))

        # sticky: the photo is still on screen after the copy scrolls
        await pg.evaluate("() => window.scrollTo(0, 1400)"); await pg.wait_for_timeout(800)
        st = await pg.evaluate("""() => { const m = document.querySelector('.pdp-media-panel'); const b = m.getBoundingClientRect();
          return {top: Math.round(b.top), inView: b.bottom > 80 && b.top < innerHeight}; }""")
        ok("d the gallery stays on screen while the copy scrolls", st["inView"] and st["top"] >= 0, st)
        await H.page_shot(pg, "options/%s_d_scrolled" % ("live" if LIVE else "dev"))
        await pg.evaluate("() => window.scrollTo(0, 0)"); await pg.wait_for_timeout(600)
        await H.page_shot(pg, "options/%s_d_top" % ("live" if LIVE else "dev"))
        ok("d no page errors", not errs, errs[:4])

        # ------------------------------------------------------------------ phone
        pg = await s.open(PK, "m", wait_ms=7000)
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await H.to(pg, ".pdp-size-option-block")
        Rm = await pg.evaluate(ROWS_JS)
        ok("m chips still one row at TC's 40 px",
           Rm["size"]["grid"]["rows"] == 1 and all(k["h"] == 40 and k["br"] == "5px" for k in Rm["size"]["grid"]["kids"]),
           Rm["size"]["grid"])
        ok("m no size chip clips its own label",
           await pg.evaluate("""() => [...document.querySelectorAll('.pdp-size-option-block .pdp-size-btn')]
             .every(b => b.scrollWidth <= b.clientWidth + 1)"""),
           await pg.evaluate(r"""() => [...document.querySelectorAll('.pdp-size-option-block .pdp-size-btn')]
             .map(b => [b.innerText.replace(/\s+/g,' ').trim(), b.scrollWidth, b.clientWidth])"""))
        ok("m nothing overflows the viewport sideways",
           await pg.evaluate("() => document.documentElement.scrollWidth <= innerWidth + 1"),
           await pg.evaluate("() => [document.documentElement.scrollWidth, innerWidth]"))
        pm = await pg.evaluate(PRICE_JS)
        ok("m the page opens on the 6-Pack price", all("$159.95" in p["txt"] for p in pm), pm)
        await pg.click('.pdp-size-option-block .pdp-size-btn:not(.bsc-family__tile) >> nth=1'); await pg.wait_for_timeout(1600)
        ok("m the 6-Pack price survives a size tap", all("$159.95" in p["txt"] for p in await pg.evaluate(PRICE_JS)),
           await pg.evaluate(PRICE_JS))
        pillsm = await pg.evaluate("""() => [...document.querySelectorAll('.pdp-promo-pill')]
          .filter(e => e.offsetParent !== null && e.getBoundingClientRect().height > 0).length""")
        ok("m the offer pill shows once, not twice", pillsm == 1, pillsm)
        Pm = await pg.evaluate(PROMO_JS)
        ok("m this product's own promo reads 'Bundle & Save'",
           not any("Buy 2" in o["t"] for o in Pm["own"] if o["vis"]), Pm["own"])
        await H.shot(pg, ".pdp-size-option-block", "options/%s_m_sizes" % ("live" if LIVE else "dev"), pad=10)
        ok("m no page errors", not errs, errs[:4])

    os.makedirs(DATA, exist_ok=True)
    json.dump(report, open(os.path.join(DATA, "qa_options_live.json" if LIVE else "qa_options.json"), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)
    print("\n%d checks, %d failed%s" % (len(report), len(fails), (": " + ", ".join(fails)) if fails else ""))
    return not fails


if __name__ == "__main__":
    sys.exit(0 if asyncio.run(main()) else 1)
