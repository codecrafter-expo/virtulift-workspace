"""Follow-up: prove the Length/Hem switch is NOT a document load (window sentinel survives),
and capture the CSS rules behind the row at both viewports.
Run:  python audit/probe_tc_switchers2.py
"""
import celeste_qa_ua  # noqa: F401
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import harness as H  # noqa: E402

H.URLS["tcp6"] = "https://www.trueclassictees.com/products/seasonal-classic-crews-neck-6-pack"
OUT = os.path.join(HERE, "data", "research")

RULES = r"""() => {
  const want = ['length-toggle', 'family-toggle', 'style-toggle-label', 'compare-lengths-link',
                'compare-link-title', 'length-comparison-modal', 'style-selector-wrapper',
                'length-toggle-heading', 'family-toggle-heading'];
  const hits = [];
  for (const sheet of document.styleSheets) {
    let rules; try { rules = sheet.cssRules; } catch (e) { continue; }
    const walk = (list, media) => {
      for (const r of list) {
        if (r.cssRules) { walk(r.cssRules, (media ? media + ' && ' : '') + (r.conditionText || r.media?.mediaText || r.name || '')); continue; }
        if (!r.selectorText) continue;
        if (want.some(w => r.selectorText.includes(w)))
          hits.push({media: media || null, sel: r.selectorText, css: r.style.cssText,
                     href: (sheet.href || 'inline').split('/').pop().slice(0, 60)});
      }
    };
    walk(rules, '');
  }
  return hits;
}"""


async def main():
    res = {}
    async with H.session() as s:
        pg = await s.open("tcp6", "d", wait_ms=7000)
        res["css_rules"] = await pg.evaluate(RULES)
        # sentinel: survives a same-document swap, dies on a real navigation
        await pg.evaluate("() => { window.__SENTINEL__ = 'alive-' + Date.now(); "
                          "window.__loads = (window.__loads || 0) + 1; "
                          "window.addEventListener('beforeunload', () => { window.__unload = 1; }); }")
        before_href = pg.url
        sel = 'product-style:has([role="radiogroup"][aria-label="Hem"]) label[data-value="Classic Curved Hem"]'
        await pg.locator(sel).first.scroll_into_view_if_needed()
        await pg.wait_for_timeout(300)
        await pg.locator(sel).first.click()
        await pg.wait_for_timeout(5500)
        res["sentinel"] = {
            "before_href": before_href,
            "after_href": pg.url,
            "sentinel_still_set": await pg.evaluate("() => window.__SENTINEL__ || null"),
            "same_document": await pg.evaluate("() => !!window.__SENTINEL__"),
            "perf_navigation_entries": await pg.evaluate(
                "() => performance.getEntriesByType('navigation').map(e => ({name: e.name.slice(0,120), type: e.type}))"),
            "document_requests_after_click": None,
        }
        # scroll position preserved?
        res["sentinel"]["scrollY_after"] = await pg.evaluate("() => scrollY")
        await pg.close()

        # phone: same CSS resolution + the row box numbers at 390
        pg = await s.open("tcp6", "m", wait_ms=7000)
        res["css_rules_m_matched"] = await pg.evaluate(r"""() => {
          const out = {};
          for (const sel of ['.liquid-pdp__style-selector-wrapper', '.liquid-pdp__length-toggle-heading',
                             '.liquid-pdp__family-toggle-heading', '.liquid-pdp__style-toggle-label',
                             '.liquid-pdp__style-toggle-label strong', '.liquid-pdp__compare-lengths-link',
                             '.liquid-pdp__length-toggle', '.liquid-pdp__length-toggle-switch',
                             '.liquid-pdp__length-toggle-option', '.liquid-pdp__family-toggle-switch',
                             '.liquid-pdp__family-toggle-option',
                             '.liquid-pdp__length-toggle-option input:checked + span',
                             '.js-your-cut-selector']) {
            const e = document.querySelector(sel); if (!e) { out[sel] = null; continue; }
            const c = getComputedStyle(e); const r = e.getBoundingClientRect();
            out[sel] = {rect: [Math.round(r.x*10)/10, Math.round(r.width*10)/10, Math.round(r.height*10)/10],
                        display: c.display, gap: c.gap, padding: c.padding, margin: c.margin,
                        fontSize: c.fontSize, fontWeight: c.fontWeight, lineHeight: c.lineHeight,
                        letterSpacing: c.letterSpacing, textTransform: c.textTransform,
                        textDecorationLine: c.textDecorationLine, color: c.color,
                        backgroundColor: c.backgroundColor, border: c.border, borderRadius: c.borderRadius,
                        flex: c.flex, flexGrow: c.flexGrow, justifyContent: c.justifyContent,
                        alignItems: c.alignItems, position: c.position, transition: c.transition,
                        boxShadow: c.boxShadow, fontFamily: c.fontFamily};
          }
          return out; }""")
        await pg.close()

    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, "tc_switchers_css.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, ensure_ascii=False)
    print("wrote", p, os.path.getsize(p))
    print("sentinel:", json.dumps(res["sentinel"], indent=1)[:900])


asyncio.run(main())
