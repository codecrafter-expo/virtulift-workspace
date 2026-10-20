# -*- coding: utf-8 -*-
"""Re-run the handler's variant lookup in the page, without clicking anything."""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

URL = ("https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings"
       "?preview_theme_id=146535022643&no_popup=1")

PROBE = r"""() => {
  const root = document.querySelector('[data-clx-pair]');
  const sid = root.getAttribute('data-section-id');
  const section = root.closest('[data-section-id="' + sid + '"].pp-section-' + sid) ||
                  document.querySelector('.pp-section-' + sid) || document;
  const variants = JSON.parse(document.getElementById('ProductJson-' + sid).textContent);
  const colourPos = parseInt(root.getAttribute('data-colour-position'), 10) || 1;
  const chosen = n => { const el = section.querySelector(
      '.pdp-option-selector.active[data-option-position="' + n + '"]');
    return el ? el.getAttribute('data-option-value') : null; };
  const find = colour => {
    for (const v of variants) { let ok = true;
      for (let p = 1; p <= 3; p++) {
        const want = p === colourPos ? colour : chosen(String(p));
        if (want == null) continue;
        if (String(v['option' + p]) !== String(want)) { ok = false; break; } }
      if (ok) return v; }
    return null; };
  const paid = root.querySelector('[data-clx-picked="paid"]').textContent;
  const free = root.querySelector('[data-clx-picked="free"]').textContent;
  return {sid, colourPos, sectionIsDoc: section === document,
          chosen: [chosen('1'), chosen('2'), chosen('3')],
          paid, free, v1: find(paid), v2: find(free),
          log: window.__clxPair || null};
}"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        await pg.goto(URL, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_selector("[data-clx-pair]", timeout=45000)
        await pg.wait_for_timeout(4000)
        await pg.locator('[data-clx-card="paid"][data-clx-colour="Evening Red"]').click()
        await pg.wait_for_timeout(1800)
        await pg.locator('[data-clx-card="free"][data-clx-colour="Carbon"]').click()
        await pg.wait_for_timeout(600)
        await pg.locator('.pdp-size-option-block .pdp-size-btn').nth(1).click()
        await pg.wait_for_timeout(1500)
        synth = await pg.evaluate(
            "() => { const r=document.querySelector('[data-clx-pair]');"
            " const sid=r.getAttribute('data-section-id');"
            " const b=document.getElementById('pdp-add-to-bag-'+sid);"
            " const before=(window.__clxPair||[]).length;"
            " b.click();"
            " return {before: before, after: (window.__clxPair||[]).slice()}; }")
        print("synthetic click log:", synth)
        await pg.wait_for_timeout(500)
        d = await pg.evaluate(PROBE)
        for k in ("sid", "colourPos", "sectionIsDoc", "chosen", "paid", "free", "log"):
            print("%-13s %s" % (k, d[k]))
        for k in ("v1", "v2"):
            v = d[k]
            print("%-13s %s" % (k, None if not v else
                  {"id": v["id"], "title": v["title"], "available": v["available"]}))
        await br.close()

asyncio.run(main())
