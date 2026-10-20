# -*- coding: utf-8 -*-
"""The second round of changes, checked on all three versions."""
import os, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

PAGES = [("V1", "ultrasculpt-high-waisted-tummy-control-leggings"),
         ("V2", "ultrasculpt-high-waisted-tummy-control-leggings-v2-0"),
         ("V3", "ultrasculpt-high-waisted-tummy-control-leggings-v3-0")]

PROBE = r"""() => {
  const q = s => document.querySelector(s), qa = s => Array.from(document.querySelectorAll(s));
  const vis = el => { if (!el) return false; const r = el.getBoundingClientRect();
    const c = getComputedStyle(el);
    return c.display !== 'none' && c.visibility !== 'hidden' && r.width > 0 && r.height > 0; };
  const annc = q('.clx-annc');
  const grid = q('.pdp-size-option-block .pdp-option-button-grid');
  const btns = qa('.pdp-size-option-block .pdp-option-button-grid > *');
  const rows = {};
  btns.forEach(b => { const t = Math.round(b.getBoundingClientRect().top);
    (rows[t] = rows[t] || []).push(b.textContent.replace(/\s+/g, ' ').trim()); });
  const cards = qa('.clx-pair__cards');
  const atc = q('[data-clx-atc]');
  return {
    annc: {text: annc ? annc.textContent.replace(/\s+/g, ' ').trim() : null,
           lines: annc ? Math.round(annc.getBoundingClientRect().height) : null,
           flag: !!q('.clx-annc__flag')},
    priceAboveVisible: vis(q('.pdp-info-panel .pdp-block-price')),
    priceOnButton: q('.clx-atc-price') ? q('.clx-atc-price').textContent.trim() : null,
    atcText: atc ? atc.textContent.replace(/\s+/g, ' ').trim() : null,
    sizeCols: grid ? getComputedStyle(grid).gridTemplateColumns.split(' ').length : null,
    sizeRows: Object.keys(rows).sort((a, b) => a - b).map(k => rows[k]),
    lengthValues: qa('.pdp-length-option-block .pdp-option-button-grid > *')
      .map(b => b.textContent.replace(/\s+/g, ' ').trim()),
    pickerRow: cards.length ? {
      scrollable: cards[0].scrollWidth > cards[0].clientWidth + 2,
      visibleFraction: +(cards[0].clientWidth / (cards[0].scrollWidth || 1)).toFixed(2),
      itemCount: cards[0].children.length,
      oneRow: new Set(Array.from(cards[0].children)
        .map(c => Math.round(c.getBoundingClientRect().top))).size === 1} : null,
    previews: qa('[data-clx-preview-img]').map(i => !!i.getAttribute('src')),
    stickyCart: (() => { const b = q('.hl-check-cart');
      return b ? {inDom: true, opacity: getComputedStyle(b).opacity} : {inDom: false}; })(),
    pastAtcFlag: document.body.classList.contains('clx-past-atc'),
    errors: window.__clxErrors || [],
  };
}"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for label, handle in PAGES:
            ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                       device_scale_factor=2, is_mobile=True, has_touch=True)
            pg = await ctx.new_page()
            await pg.add_init_script("window.__clxErrors=[];addEventListener('error',"
                                     "e=>__clxErrors.push(String(e.message)));")
            await pg.goto("https://celestelamour.com/products/%s?preview_theme_id=146535022643"
                          "&no_popup=1" % handle, wait_until="domcontentloaded", timeout=120000)
            await pg.wait_for_selector("[data-clx-pair]", timeout=45000)
            await pg.wait_for_timeout(4500)
            for sel in ("button:has-text('Decline')",):
                try:
                    b = pg.locator(sel).first
                    if await b.is_visible():
                        await b.click(timeout=4000); await pg.wait_for_timeout(900)
                except Exception:
                    pass
            print("\n=== %s" % label)
            print(json.dumps(await pg.evaluate(PROBE), indent=1, ensure_ascii=False))
            await pg.screenshot(path=os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                "shots", "r2_%s.png" % label.lower()), full_page=True)
            await ctx.close()
        await br.close()

asyncio.run(main())
