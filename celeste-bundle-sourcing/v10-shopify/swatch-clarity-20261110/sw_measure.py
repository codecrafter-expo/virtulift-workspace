# -*- coding: utf-8 -*-
"""Measure the V10 bundle swatches on the LIVE page. Run before and after the change.

The point is box-sizing: on a 7-10px dot a 1px border is a big fraction. With border-box
the outer size is unchanged when the border goes; with content-box the dot would SHRINK by
2px, which the brief forbids. So this records outer geometry, not just the border value.

Usage: python sw_measure.py <label>
"""
import json, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

LABEL = sys.argv[1] if len(sys.argv) > 1 else "before"
URL = ("https://celestelamour.com/products/"
       "ultrasculpt-high-waisted-tummy-control-leggings-v10-0?no_popup=1")
PROBE = """() => {
  const theme = window.Shopify && window.Shopify.theme;
  const cards = [...document.querySelectorAll('.clx-v10 .v10-presets-grid > *')];
  const host  = document.querySelector('.clx-v10 .v10-presets-grid');
  const rows  = new Set(cards.map(c => Math.round(c.getBoundingClientRect().top)));
  const dots  = [...document.querySelectorAll('.clx-v10 .v10-preset-swatches i')];
  const d = dots.map(i => {
    const cs = getComputedStyle(i), r = i.getBoundingClientRect();
    return { w: +r.width.toFixed(2), h: +r.height.toFixed(2),
             borderTop: cs.borderTopWidth, borderStyle: cs.borderTopStyle,
             boxSizing: cs.boxSizing, radius: cs.borderRadius,
             bg: cs.backgroundColor, opacity: cs.opacity };
  });
  const uniq = a => [...new Set(a)];
  return {
    themeId: theme && theme.id, role: theme && theme.role,
    cardCount: cards.length, cardRows: rows.size,
    cardSizes: uniq(cards.map(c => { const r = c.getBoundingClientRect();
      return Math.round(r.width) + 'x' + Math.round(r.height); })),
    hostOverflow: host ? host.scrollWidth > host.clientWidth + 1 : null,
    pageOverflow: document.documentElement.scrollWidth > innerWidth + 1,
    dotCount: d.length,
    dotOuter: uniq(d.map(x => x.w + 'x' + x.h)),
    dotBorder: uniq(d.map(x => x.borderTop + ' ' + x.borderStyle)),
    boxSizing: uniq(d.map(x => x.boxSizing)),
    radius: uniq(d.map(x => x.radius)),
    swatchGap: (() => { const s = document.querySelector('.clx-v10 .v10-preset-swatches');
                        return s ? getComputedStyle(s).gap : null; })(),
    colours: d.map(x => x.bg)
  };
}"""
out = {}
with sync_playwright() as p:
    br = p.chromium.launch()
    for w, h, mob in ((393, 852, True), (430, 932, True), (1440, 1000, False)):
        ctx = br.new_context(viewport={"width": w, "height": h},
                             is_mobile=mob, has_touch=mob)
        pg = ctx.new_page()
        pg.goto(URL, wait_until="domcontentloaded", timeout=90000)
        pg.wait_for_selector(".clx-v10 .v10-preset-swatches i", timeout=45000)
        pg.wait_for_timeout(2500)
        r = pg.evaluate(PROBE)
        assert str(r["themeId"]) == "146022301747" and r["role"] == "main", r
        out["%dx%d" % (w, h)] = r
        print("  %-10s dots=%-2d outer=%-14s border=%-14s boxSizing=%-12s cards=%d in %d row(s) overflow=%s"
              % ("%dx%d" % (w, h), r["dotCount"], ",".join(r["dotOuter"]),
                 ",".join(r["dotBorder"]), ",".join(r["boxSizing"]),
                 r["cardCount"], r["cardRows"], r["pageOverflow"]))
        pg.screenshot(path="sw-%s-%dx%d.png" % (LABEL, w, h))
        ctx.close()
    br.close()
with open("sw-%s.json" % LABEL, "w", encoding="utf-8", newline="\n") as f:
    f.write(json.dumps(out, indent=2) + "\n")
print("saved sw-%s.json" % LABEL)
