# -*- coding: utf-8 -*-
"""Why is the size grid still 3 columns, and why did the cart take only one line?"""
import os, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

URL = ("https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings"
       "?preview_theme_id=146535022643&no_popup=1")

JS = r"""() => {
  const q = s => document.querySelector(s), qa = s => Array.from(document.querySelectorAll(s));
  const root = q('[data-clx-pair]');
  const sid = root && root.getAttribute('data-section-id');
  const grid = q('.pdp-size-option-block .pdp-option-button-grid');
  const rules = [];
  if (grid) {
    for (const sheet of document.styleSheets) {
      let rs; try { rs = sheet.cssRules; } catch (e) { continue; }
      const walk = (list, media) => { for (const r of list) {
        if (r.type === 4) { const m = r.conditionText || r.media.mediaText;
          if (matchMedia(m).matches) walk(r.cssRules, m); continue; }
        if (!r.selectorText) continue;
        for (const sel of r.selectorText.split(',')) {
          let ok = false; try { ok = grid.matches(sel.trim()); } catch (e) {}
          if (ok && /grid-template-columns/.test(r.style.cssText))
            rules.push({sel: sel.trim(), media: media || '', css: r.style.cssText.slice(0,120),
                        src: (sheet.href || 'inline').split('/').pop().slice(0,36)});
        } } };
      walk(rs, null);
    }
  }
  const json = document.getElementById('ProductJson-' + sid);
  let variants = []; try { variants = JSON.parse(json.textContent); } catch (e) {}
  return {
    sid: sid,
    gridClasses: grid ? grid.className : null,
    gridParent: grid ? grid.parentElement.className : null,
    gridCols: grid ? getComputedStyle(grid).gridTemplateColumns : null,
    gridRules: rules,
    atcFound: !!document.getElementById('pdp-add-to-bag-' + sid),
    productJsonFound: !!json,
    variantCount: variants.length,
    variantSample: variants.slice(0, 2),
    activeSelectors: qa('.pdp-option-selector.active').map(e => ({
      pos: e.getAttribute('data-option-position'), val: e.getAttribute('data-option-value'),
      cls: e.className.slice(0, 50)})),
    colourPos: root && root.getAttribute('data-colour-position'),
  };
}"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        await pg.goto(URL, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_selector(".pdp-size-option-block", timeout=45000)
        await pg.wait_for_timeout(4000)
        print(json.dumps(await pg.evaluate(JS), indent=1, ensure_ascii=False)[:4000])
        await br.close()

asyncio.run(main())
