# -*- coding: utf-8 -*-
"""Live PDP check: main benefits 2x2 and the under-ATC assurances, no cart writes."""
import json, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

URL = ("https://celestelamour.com/products/"
       "ultrasculpt-high-waisted-tummy-control-leggings-v10-0?no_popup=1")
PROBE = """() => {
  const t = window.Shopify && window.Shopify.theme;
  const vis = el => !!(el.offsetParent || el.getClientRects().length) &&
                    getComputedStyle(el).visibility !== 'hidden';
  const pickList = sel => { const lists = [...document.querySelectorAll(sel)]
      .filter(vis); return lists.length ? [...lists[0].children].filter(vis) : []; };
  const ben = pickList('.clx-v10 .v10-product-benefits');
  const ass = pickList('.clx-v10 .v10-atc-assurances');
  const dupes = {benefitLists: document.querySelectorAll('.clx-v10 .v10-product-benefits').length,
                 visibleBenefitLists: [...document.querySelectorAll('.clx-v10 .v10-product-benefits')].filter(vis).length,
                 assuranceLists: document.querySelectorAll('.clx-v10 .v10-atc-assurances').length,
                 visibleAssuranceLists: [...document.querySelectorAll('.clx-v10 .v10-atc-assurances')].filter(vis).length};
  const box = e => { const r = e.getBoundingClientRect();
    return {t: Math.round(r.top), l: Math.round(r.left),
            w: Math.round(r.width), h: Math.round(r.height)}; };
  const clipped = e => e.scrollWidth > e.clientWidth + 1 ||
                       e.scrollHeight > e.clientHeight + 1;
  const txt = e => (e.innerText || '').replace(/\s+/g, ' ').trim();
  const rowsOf = els => new Set(els.map(e => box(e).t)).size;
  const benTextEl = ben.map(l => l.querySelector('.clx-sq-benefit-text') || l);
  return {
    themeId: t && t.id, role: t && t.role,
    benefits: ben.map(txt), benefitRows: rowsOf(ben),
    benefitCols: ben.length ? new Set(ben.map(e => box(e).l)).size : 0,
    benefitClipped: benTextEl.some(clipped),
    benefitFont: ben.length ? getComputedStyle(
      benTextEl[0]).fontSize : null,
    benefitIcon: ben.length ? getComputedStyle(
      ben[0].querySelector('svg') || ben[0]).color : null,
    assurances: ass.map(txt), assuranceRows: rowsOf(ass),
    assuranceCols: ass.length ? new Set(ass.map(e => box(e).l)).size : 0,
    assuranceClipped: ass.some(clipped),
    assuranceIcon: ass.length ? getComputedStyle(
      ass[0].querySelector('svg') || ass[0]).color : null,
    dupes,
    pageOverflow: document.documentElement.scrollWidth > innerWidth + 1,
    galleryImgs: document.querySelectorAll('.pdp-media-panel img').length
  };
}"""
WANT_B = ["Tummy Control Waistband", "Anti-Slip Waistband",
          "Ultra-Stretch Comfort", "Perfect Fit For All"]
WANT_A = ["Secure Payments", "Customer Support", "30-Day Guarantee", "Free Shipping"]
out, ok = {}, True
with sync_playwright() as p:
    br = p.chromium.launch()
    for w, h, mob in ((320, 720, True), (393, 852, True), (430, 932, True),
                      (1440, 1000, False)):
        ctx = br.new_context(viewport={"width": w, "height": h},
                             is_mobile=mob, has_touch=mob)
        pg = ctx.new_page()
        pg.goto(URL, wait_until="domcontentloaded", timeout=90000)
        pg.wait_for_selector(".clx-v10 .v10-product-benefits >> visible=true", timeout=45000)
        pg.wait_for_timeout(2500)
        r = pg.evaluate(PROBE)
        assert str(r["themeId"]) == "146022301747" and r["role"] == "main", r
        bn = [b.replace("\u2011", "-") for b in r["benefits"]]
        an = [a.replace("\n", " ") for a in r["assurances"]]
        good = (bn == WANT_B and an == WANT_A and r["benefitRows"] == 2
                and r["benefitCols"] == 2 and r["assuranceRows"] == 1
                and r["assuranceCols"] == 4 and not r["benefitClipped"]
                and not r["assuranceClipped"] and not r["pageOverflow"])
        ok = ok and good
        out["%dx%d" % (w, h)] = r
        print("  %-10s benefits=%d in %dx%d clip=%-5s font=%-7s | assurances=%d in %d col "
              "clip=%-5s | overflow=%-5s gallery=%d  %s"
              % ("%dx%d" % (w, h), len(bn), r["benefitRows"], r["benefitCols"],
                 r["benefitClipped"], r["benefitFont"], len(an), r["assuranceCols"],
                 r["assuranceClipped"], r["pageOverflow"], r["galleryImgs"],
                 "PASS" if good else "FAIL"))
        if not good:
            print("      benefits=%s" % bn)
            print("      assurances=%s" % an)
        pg.screenshot(path="sbqa-pdp-%dx%d.png" % (w, h))
        ctx.close()
    br.close()
json.dump(out, open("sbqa-pdp.json", "w", encoding="utf-8"), indent=2)
print("\n%s" % ("PASS - PDP benefits and assurances correct at all widths"
                if ok else "FAIL"))
sys.exit(0 if ok else 1)
