# -*- coding: utf-8 -*-
"""End-to-end check of the rebuilt page: bar, headline, icons, pickers, size grid, cart.

The cart step adds to a REAL cart on the preview theme and then empties it again, so it
leaves nothing behind. Every request carries CelesteQAbot.
"""
import os, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

SHOTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "shots")
THEME = 146535022643
URL = ("https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings"
       "?preview_theme_id=%d&no_popup=1" % THEME)

PROBE = r"""() => {
  const q = s => document.querySelector(s), qa = s => Array.from(document.querySelectorAll(s));
  const vis = el => { if (!el) return false; const r = el.getBoundingClientRect();
    const c = getComputedStyle(el);
    return c.display !== 'none' && c.visibility !== 'hidden' && r.width > 0 && r.height > 0; };
  const top = el => el ? Math.round(el.getBoundingClientRect().top + scrollY) : null;
  const annc = q('.clx-annc'), h1 = q('.clx-sq-title');
  const rows = qa('.clx-sq-benefit');
  const gaps = [];
  for (let i = 1; i < rows.length; i++) {
    gaps.push(Math.round(rows[i].getBoundingClientRect().top -
                         rows[i - 1].getBoundingClientRect().bottom));
  }
  const sizeGrid = q('.pdp-size-option-block .pdp-option-button-grid');
  const sizeBtns = qa('.pdp-size-option-block .pdp-option-button-grid > *');
  const sizeRows = new Set(sizeBtns.map(b => Math.round(b.getBoundingClientRect().top)));
  return {
    annc: {present: !!annc, visible: vis(annc), top: top(annc),
           height: annc ? Math.round(annc.getBoundingClientRect().height) : null,
           wraps: annc ? annc.scrollWidth > annc.clientWidth + 1 : null,
           text: annc ? annc.textContent.replace(/\s+/g, ' ').trim() : null},
    headline: {text: h1 ? h1.textContent.replace(/\s+/g, ' ').trim() : null,
               fontSize: h1 ? getComputedStyle(h1).fontSize : null,
               lines: h1 ? Math.round(h1.getBoundingClientRect().height /
                      parseFloat(getComputedStyle(h1).lineHeight)) : null,
               overflows: h1 ? h1.scrollWidth > h1.clientWidth + 1 : null},
    benefits: rows.map(r => ({icon: !!r.querySelector('.clx-sq-ico svg, .clx-sq-ico img'),
      paths: r.querySelectorAll('.clx-sq-ico svg path, .clx-sq-ico svg circle, .clx-sq-ico svg rect').length,
      text: (r.querySelector('.clx-sq-benefit-text') || {}).textContent
        ? r.querySelector('.clx-sq-benefit-text').firstChild.textContent.trim().slice(0, 44) : null})),
    benefitGaps: gaps,
    oldSwatchVisible: vis(q('.pdp-color-option-block')),
    pair: {present: !!q('[data-clx-pair]'), visible: vis(q('[data-clx-pair]')),
           top: top(q('[data-clx-pair]')),
           paidCards: qa('[data-clx-card="paid"]').length,
           freeCards: qa('[data-clx-card="free"]').length,
           cardsWithImg: qa('[data-clx-card="paid"] img').length,
           paidPicked: (q('[data-clx-picked="paid"]') || {}).textContent || null,
           freePicked: (q('[data-clx-picked="free"]') || {}).textContent || null,
           badge: (q('.clx-pair__badge') || {}).textContent || null},
    sizeGrid: {cols: sizeGrid ? getComputedStyle(sizeGrid).gridTemplateColumns.split(' ').length : null,
               buttons: sizeBtns.length, rows: sizeRows.size,
               top: top(q('.pdp-size-option-block'))},
    lengthTop: top(q('.pdp-length-option-block')),
    galleryTop: top(q('.pdp-image-grid')),
    firstTile: (() => { const t = q('.pdp-media-item.is-visible');
      if (!t) return null; const r = t.getBoundingClientRect();
      return {w: Math.round(r.width), h: Math.round(r.height),
              ratio: +(r.width / r.height).toFixed(3),
              alt: t.getAttribute('data-media-alt')}; })(),
    errors: window.__clxErrors || [],
  };
}"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        await pg.add_init_script(
            "window.__clxErrors=[];addEventListener('error',e=>__clxErrors.push(String(e.message)));")
        await pg.goto(URL, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_selector(".pdp-image-grid .pdp-media-item", timeout=45000)
        await pg.wait_for_timeout(4000)
        for sel in ("button:has-text('Decline')",):
            try:
                b = pg.locator(sel).first
                if await b.is_visible():
                    await b.click(timeout=4000); await pg.wait_for_timeout(1000)
            except Exception:
                pass

        d = await pg.evaluate(PROBE)
        print(json.dumps(d, indent=1, ensure_ascii=False))

        # picking a paid colour must move the gallery
        await pg.locator('[data-clx-card="paid"][data-clx-colour="Evening Red"]').click()
        await pg.wait_for_timeout(2200)
        after = await pg.evaluate(
            "() => ({tile: (document.querySelector('.pdp-media-item.is-visible')||{})"
            ".getAttribute ? document.querySelector('.pdp-media-item.is-visible')"
            ".getAttribute('data-media-alt') : null,"
            " paid: (document.querySelector('[data-clx-picked=\"paid\"]')||{}).textContent,"
            " free: (document.querySelector('[data-clx-picked=\"free\"]')||{}).textContent})")
        print("\nafter picking paid=Evening Red: %s" % after)

        await pg.locator('[data-clx-card="free"][data-clx-colour="Carbon"]').click()
        await pg.wait_for_timeout(1200)
        after2 = await pg.evaluate(
            "() => ({tile: document.querySelector('.pdp-media-item.is-visible')"
            ".getAttribute('data-media-alt'),"
            " paid: document.querySelector('[data-clx-picked=\"paid\"]').textContent,"
            " free: document.querySelector('[data-clx-picked=\"free\"]').textContent})")
        print("after picking free=Carbon:     %s" % after2)

        await pg.screenshot(path=os.path.join(SHOTS, "pair_m390.png"), full_page=True)

        # choose a size, add to bag, read the cart, then empty it again
        try:
            await pg.locator('.pdp-size-option-block .pdp-size-btn:not(.is-soldout)').first.click()
            await pg.wait_for_timeout(1200)
            await pg.locator('#pdp-add-to-bag-' + await pg.evaluate(
                "() => document.querySelector('[data-clx-pair]').getAttribute('data-section-id')")
            ).click()
            await pg.wait_for_timeout(5000)
            cart = await pg.evaluate("async () => (await fetch('/cart.js')).json()")
            print("\ncart lines: %d" % len(cart["items"]))
            for it in cart["items"]:
                print("  %-52s qty=%s  %s" % (it["title"][:52], it["quantity"],
                                              {k: v for k, v in (it.get("properties") or {}).items()
                                               if k in ("_sb_pair", "_sb_free", "_sb_offer")}))
            await pg.evaluate("async () => { await fetch('/cart/clear.js', {method:'POST'}); }")
            print("cart cleared")
        except Exception as e:
            print("\ncart step failed: %s" % str(e)[:200])

        print("\njs errors: %s" % await pg.evaluate("window.__clxErrors || []"))
        await br.close()

asyncio.run(main())
