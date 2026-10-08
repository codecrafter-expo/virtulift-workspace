import celeste_qa_ua  # noqa: F401
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import harness as H  # noqa: E402

JS = r"""(want) => {
  const hits = [];
  for (const sh of document.styleSheets) {
    let rules; try { rules = sh.cssRules; } catch (e) { continue; }
    const scan = (list, media) => {
      for (const r of Array.from(list || [])) {
        if (r.cssRules && !r.selectorText) { scan(r.cssRules, (r.conditionText || (r.media && r.media.mediaText) || media)); continue; }
        if (!r.selectorText) continue;
        if (!want.some(w => r.selectorText.includes(w))) continue;
        const t = r.style.cssText;
        if (!/height|border-radius|font-size|font-weight|gap|max-width|padding/.test(t)) continue;
        hits.push({href: (sh.href||'inline').split('/').pop().split('?')[0], media: media||'', sel: r.selectorText.slice(0,180), css: t.slice(0,300)});
      }
    };
    scan(rules, '');
  }
  return hits;
}"""

async def main():
    async with H.session() as s:
        pg = await s.open("pk", "d", wait_ms=7000)
        hits = await pg.evaluate(JS, [".pdp-size-btn", ".pdp-option-selector", ".pdp-option-heading", ".pdp-option-selected-label", "hl-size-grid", "m-product-info--wrapper"])
    H.dump(hits, "css_hits")
    for h in hits:
        print("[%s] %s\n    %s\n      %s" % (h["href"][:28], ("@media "+h["media"]) if h["media"] else "", h["sel"], h["css"][:230]))
asyncio.run(main())
