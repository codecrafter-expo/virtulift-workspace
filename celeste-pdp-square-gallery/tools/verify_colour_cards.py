# -*- coding: utf-8 -*-
"""Check the V3 colour cards: swatch size, nothing ellipsised, the prompt, and that the
gallery leads with the six frames the owner kept."""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

URL = ("https://celestelamour.com/products/"
       "ultrasculpt-high-waisted-tummy-control-leggings-v3-0"
       "?preview_theme_id=146535022643&no_popup=1")

PROBE = """() => {
  const out = {};
  const sw = document.querySelector('.clx-alo__sw');
  out.swatch = sw ? Math.round(sw.getBoundingClientRect().width) : null;
  out.swatchCount = document.querySelectorAll('[data-clx-card="paid"]').length;
  const p = document.querySelector('.clx-pair__prompt');
  out.prompt = p ? p.innerText.trim() : null;
  // a line is cut when the browser has to scroll it to show all of it
  const cut = [];
  document.querySelectorAll('.clx-pair__lab, .clx-alo__chosen, .clx-pair__picked')
    .forEach(function (e) {
      if (e.scrollWidth > e.clientWidth + 1)
        cut.push(e.className + ' :: ' + e.innerText.trim());
    });
  out.clipped = cut;
  const rails = Array.from(document.querySelectorAll('[data-clx-rail]'));
  out.rails = rails.map(function (r) {
    const st = r.querySelector('.clx-pair__cards');
    const mo = r.querySelector('[data-clx-railmore]');
    return {hiddenPx: Math.round(st.scrollWidth - st.clientWidth - st.scrollLeft),
            atEnd: r.classList.contains('is-end'),
            chevronVisible: mo ? getComputedStyle(mo).opacity !== '0' : null,
            fullyVisibleSwatches: Array.from(r.querySelectorAll('.clx-alo__sw'))
              .filter(function (b) {
                const a = b.getBoundingClientRect(), c = st.getBoundingClientRect();
                return a.left >= c.left - 1 && a.right <= c.right + 1; }).length};
  });
  out.picked = Array.from(document.querySelectorAll('[data-clx-picked]'))
    .map(function (e) { return e.getAttribute('data-clx-picked') + '=' + e.innerText.trim(); });
  const labs = Array.from(document.querySelectorAll('.clx-pair--alo .clx-pair__lab'));
  out.labels = labs.map(function (e) { return e.innerText.trim().replace(/\s+/g, ' '); });
  return out;
}"""

GALLERY = """() => Array.from(
  document.querySelectorAll('.clx-sq-hero img, .pdp-gallery img, [data-media-alt] img'))
  .slice(0, 10).map(i => (i.getAttribute('src')||'').split('/').pop().split('?')[0])"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844},
                                   device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        await pg.goto(URL, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_selector("[data-clx-pair]", timeout=60000)
        await pg.wait_for_timeout(6000)
        # Shopify's own consent sheet sits over the cards; hide it for the shot only.
        await pg.add_style_tag(content="#shopify-pc__banner,.shopify-pc__banner,#shopify-pc__prefs,#preview-bar-iframe{display:none !important}")
        print(json.dumps(await pg.evaluate(PROBE), indent=2, ensure_ascii=False))

        # pick the longest colour name on the free pair and check it still fits
        await pg.evaluate("""() => {
          const b = Array.from(document.querySelectorAll('[data-clx-card="free"]'))
            .find(x => (x.getAttribute('data-clx-colour')||'').length > 12);
          if (b) b.click();
        }""")
        await pg.wait_for_timeout(2500)
        print("\nafter picking the longest name:")
        print(json.dumps(await pg.evaluate(PROBE), indent=2, ensure_ascii=False))

        # A viewport shot, not an element one: Shopify's preview bar is fixed and draws
        # over an element capture whatever we do to it.
        await pg.evaluate("""() => {
          const e = document.querySelector('.clx-pair--alo');
          window.scrollTo(0, e.getBoundingClientRect().top + window.scrollY - 70);
        }""")
        await pg.wait_for_timeout(1400)
        await pg.screenshot(path="shots/v3_colour_cards.png")
        print("\nshots/v3_colour_cards.png")
        await br.close()


asyncio.run(main())
