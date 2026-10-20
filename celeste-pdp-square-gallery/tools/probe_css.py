# -*- coding: utf-8 -*-
"""Why is a given element sized/hidden the way it is? Walks the real cascade in the page."""
import os, sys

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402

import asyncio, json  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

THEME = 146535022643
URL = ("https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95"
       "?preview_theme_id=%d&view=square-hero&no_popup=1" % THEME)

JS = r"""() => {
  const out = {};
  const rulesFor = (el) => {
    const hits = [];
    for (const sheet of document.styleSheets) {
      let rules; try { rules = sheet.cssRules; } catch (e) { continue; }
      const walk = (list, media) => {
        for (const r of list) {
          if (r.type === 4) { // @media
            const m = r.conditionText || r.media.mediaText;
            if (matchMedia(m).matches) walk(r.cssRules, media ? media + ' AND ' + m : m);
            continue;
          }
          if (r.type === 12 || r.type === 1 && !r.selectorText) { continue; }
          if (!r.selectorText) continue;
          for (const sel of r.selectorText.split(',')) {
            let ok = false; try { ok = el.matches(sel.trim()); } catch (e) {}
            if (!ok) continue;
            const t = r.style.cssText;
            if (/aspect-ratio|display|height|width/.test(t)) {
              hits.push({sel: sel.trim(), media: media || '', css: t.slice(0, 220),
                         href: (sheet.href || 'inline').split('/').pop().slice(0, 48)});
            }
          }
        }
      };
      walk(rules, null);
    }
    return hits;
  };
  const describe = (el, name) => {
    if (!el) { out[name] = 'MISSING'; return; }
    const c = getComputedStyle(el), r = el.getBoundingClientRect();
    out[name] = {
      cls: el.className.slice(0, 110),
      inline: el.getAttribute('style') || '',
      box: {w: Math.round(r.width), h: Math.round(r.height)},
      computed: {display: c.display, aspectRatio: c.aspectRatio, height: c.height,
                 width: c.width, paddingBottom: c.paddingBottom, objectFit: c.objectFit},
      rules: rulesFor(el),
    };
  };
  out.hasSqp = !!document.querySelector('.clx-sqp');
  out.hasStyleTag = !!document.querySelector('style[data-clx-square-pdp]');
  const tile = document.querySelector('.pdp-image-grid .pdp-media-item.is-visible');
  describe(tile, 'tile');
  describe(tile ? tile.querySelector(':scope > div') : null, 'tileInnerDiv');
  describe(tile ? tile.querySelector('img') : null, 'tileImg');
  describe(document.querySelector('.pdp-info-panel .pdp-block-price'), 'price');
  const p = document.querySelector('.pdp-info-panel .pdp-block-price');
  if (p) {
    const chain = []; let n = p;
    while (n && n !== document.body) {
      const cs = getComputedStyle(n);
      chain.push({tag: n.tagName, cls: String(n.className).slice(0, 70),
                  display: cs.display, visibility: cs.visibility,
                  h: Math.round(n.getBoundingClientRect().height)});
      n = n.parentElement;
    }
    out.priceAncestors = chain;
  }
  return out;
}"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        await pg.goto(URL, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_selector(".pdp-image-grid .pdp-media-item", timeout=45000)
        await pg.wait_for_timeout(3500)
        print(json.dumps(await pg.evaluate(JS), indent=1, ensure_ascii=False))
        await br.close()


asyncio.run(main())
