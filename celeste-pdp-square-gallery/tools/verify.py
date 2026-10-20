# -*- coding: utf-8 -*-
"""Read-only check of the square-hero template on the preview theme.

    python tools/verify.py            # mobile 390x844 + desktop 1440x900
    python tools/verify.py --live-compare

Loads nothing but the preview; every request carries CelesteQAbot so Shopify does not
count the run as a shopper (global instruction; see celeste-bronx-is-internal-traffic).
"""
import os, sys

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402  (tags every celestelamour.com request)

import argparse, asyncio, json  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(HERE, "shots")
THEME = 146535022643
HANDLE = "ultrasculpt-everyday-legging-b2g1f-49-95"
NEW = ("https://celestelamour.com/products/%s?preview_theme_id=%d&view=square-hero&no_popup=1"
       % (HANDLE, THEME))
OLD = ("https://celestelamour.com/products/%s?preview_theme_id=%d&view=buy-2-get-1-free&no_popup=1"
       % (HANDLE, THEME))

PROBE = r"""() => {
  const q  = s => document.querySelector(s);
  const qa = s => Array.from(document.querySelectorAll(s));
  const vis = el => { if (!el) return false; const r = el.getBoundingClientRect();
    const c = getComputedStyle(el);
    return c.display !== 'none' && c.visibility !== 'hidden' && r.width > 0 && r.height > 0; };
  const topOf = el => { if (!el) return null; const r = el.getBoundingClientRect();
    return Math.round(r.top + window.scrollY); };

  const grid  = q('.pdp-image-grid');
  const tiles = qa('.pdp-image-grid .pdp-media-item').filter(vis);
  const t0    = tiles[0] ? tiles[0].getBoundingClientRect() : null;
  const img0  = tiles[0] ? tiles[0].querySelector('img') : null;
  const i0    = img0 ? img0.getBoundingClientRect() : null;

  const prices = qa('.pdp-price-display').map(el => ({
    cls: el.className, top: topOf(el), visible: vis(el),
    text: (el.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 60) }));

  const hero = q('.clx-sq-hero');
  const promoM = q('.clx-sq-promo--m'), promoD = q('.clx-sq-promo--d');
  const promo = vis(promoM) ? promoM : (vis(promoD) ? promoD : (promoM || promoD));
  return {
    promoCount: qa('.clx-sq-promo').length,
    promoMobileVisible: vis(promoM), promoDesktopVisible: vis(promoD),
    promoTop: topOf(promo),
    promoText: promo ? promo.textContent.replace(/\s+/g, ' ').trim().slice(0, 150) : null,
    promoColors: promo ? (function () { const c = getComputedStyle(promo);
      const f = promo.querySelector('.clx-sq-promo-flag');
      return {bg: c.backgroundColor, fg: c.color, radius: c.borderTopLeftRadius,
              flagBg: f ? getComputedStyle(f).backgroundColor : null}; })() : null,
    theme: (window.Shopify && Shopify.theme) ? {id: Shopify.theme.id, role: Shopify.theme.role} : null,
    template: (window.Shopify && Shopify.theme) ? Shopify.theme.name : null,
    bodyClasses: document.body.className.slice(0, 120),
    docHeight: Math.round(document.documentElement.scrollHeight),
    viewport: {w: innerWidth, h: innerHeight},

    galleryTop: topOf(grid), tilesVisible: tiles.length, tilesTotal: qa('.pdp-media-item').length,
    tile0: t0 ? {w: Math.round(t0.width), h: Math.round(t0.height),
                 ratio: +(t0.width / t0.height).toFixed(3)} : null,
    img0:  i0 ? {w: Math.round(i0.width), h: Math.round(i0.height),
                 ratio: +(i0.width / i0.height).toFixed(3),
                 fit: img0 ? getComputedStyle(img0).objectFit : null} : null,
    swatches: qa('.pdp-color-swatch-grid .pdp-color-swatch, .pdp-color-swatch-grid button')
      .map(b => (b.getAttribute('data-swatch') || b.getAttribute('aria-label') || '').trim())
      .filter(t => t && t !== '+'),
    visibleTileAlts: tiles.map(t => (t.getAttribute('data-media-alt') || '').slice(0, 34)),
    naturalSizes: tiles.slice(0, 3).map(t => { const i = t.querySelector('img');
      return i ? i.naturalWidth + 'x' + i.naturalHeight : null; }),
    thumbsTop: topOf(q('.pdp-mobile-media-thumbs')),
    thumbsVisible: vis(q('.pdp-mobile-media-thumbs')),

    heroPresent: !!hero, heroVisible: vis(hero), heroTop: topOf(hero),
    heroStars: (q('.clx-sq-rating-text') || {}).textContent
                 ? q('.clx-sq-rating-text').textContent.replace(/\s+/g, ' ').trim() : null,
    heroEyebrow: (q('.clx-sq-eyebrow') || {}).textContent || null,
    heroTitle: (q('.clx-sq-title') || {}).textContent
                 ? q('.clx-sq-title').textContent.replace(/\s+/g, ' ').trim() : null,
    heroSubhead: (q('.clx-sq-subhead') || {}).textContent || null,
    heroCopy: (q('.clx-sq-copy') || {}).textContent
                 ? q('.clx-sq-copy').textContent.replace(/\s+/g, ' ').trim().slice(0, 180) : null,
    heroBenefits: qa('.clx-sq-benefit').map(li => li.textContent.replace(/\s+/g, ' ').trim()),

    h1s: qa('h1').map(h => ({text: h.textContent.replace(/\s+/g, ' ').trim().slice(0, 70),
                             top: topOf(h), visible: vis(h)})),
    oldSummary: !!q('.pdp-mobile-summary'),
    prices: prices,
    atcTop: topOf(q('[data-hl-block="add_to_bag"]')),
    colorTop: topOf(q('.pdp-color-swatch-grid')),
    reviewsSection: !!q('#celeste-reviews, [id*="celeste_product_reviews"]'),
    jsErrors: window.__clxErrors || [],
  };
}"""


async def probe(ctx, url, tag, width, height, shot=True):
    pg = await ctx.new_page()
    await pg.add_init_script(
        "window.__clxErrors=[];addEventListener('error',e=>__clxErrors.push(String(e.message)));")
    await pg.set_viewport_size({"width": width, "height": height})
    # this storefront never reaches networkidle (chat, pixels, review CSVs keep polling)
    await pg.goto(url, wait_until="domcontentloaded", timeout=120000)
    try:
        await pg.wait_for_selector(".pdp-image-grid .pdp-media-item", timeout=45000)
    except Exception as e:
        print("  !! gallery never appeared on %s: %s" % (tag, str(e)[:120]))
    await pg.wait_for_timeout(3500)
    # dismiss the consent banner with Decline (the privacy-preserving option) so it does
    # not sit over the block being reviewed
    for sel in ("button:has-text('Decline')", "button:has-text('Reject')"):
        try:
            b = pg.locator(sel).first
            if await b.is_visible():
                await b.click(timeout=4000)
                await pg.wait_for_timeout(1200)
                break
        except Exception:
            pass
    data = await pg.evaluate(PROBE)
    if shot:
        os.makedirs(SHOTS, exist_ok=True)
        await pg.screenshot(path=os.path.join(SHOTS, "%s_fold.png" % tag))
        await pg.screenshot(path=os.path.join(SHOTS, "%s_full.png" % tag), full_page=True)
    await pg.close()
    return data


def show(tag, d):
    print("\n" + "=" * 62)
    print("%s   theme=%s  viewport=%sx%s  page=%spx"
          % (tag, (d["theme"] or {}).get("id"), d["viewport"]["w"], d["viewport"]["h"], d["docHeight"]))
    print("  gallery top .......... %s" % d["galleryTop"])
    print("  tiles visible ........ %s of %s" % (d["tilesVisible"], d["tilesTotal"]))
    print("  tile 0 ............... %s" % d["tile0"])
    print("  image 0 .............. %s" % d["img0"])
    print("  natural sizes ........ %s" % d["naturalSizes"])
    print("  colour swatches ...... %d  %s" % (len(d["swatches"]), d["swatches"]))
    print("  visible tile alts .... %s" % d["visibleTileAlts"])
    print("  thumbs top / visible . %s / %s" % (d["thumbsTop"], d["thumbsVisible"]))
    print("  offer banner ......... in DOM=%s  mobile=%s desktop=%s  top=%s"
          % (d["promoCount"], d["promoMobileVisible"], d["promoDesktopVisible"], d["promoTop"]))
    print("    text ............... %s" % d["promoText"])
    print("    colours ............ %s" % d["promoColors"])
    print("  hero block ........... present=%s visible=%s top=%s"
          % (d["heroPresent"], d["heroVisible"], d["heroTop"]))
    if d["heroPresent"]:
        print("    stars .............. %s" % d["heroStars"])
        print("    eyebrow ............ %s" % (d["heroEyebrow"] or "").strip())
        print("    title .............. %s" % d["heroTitle"])
        print("    subhead ............ %s" % (d["heroSubhead"] or "").strip())
        print("    copy ............... %s" % d["heroCopy"])
        for b in d["heroBenefits"]:
            print("    benefit ............ %s" % b)
    print("  old summary in DOM ... %s" % d["oldSummary"])
    print("  h1s .................. %s" % json.dumps(d["h1s"], ensure_ascii=False))
    for p in d["prices"]:
        print("  price ................ visible=%-5s top=%-6s %s | %s"
              % (p["visible"], p["top"], p["text"], p["cls"][:60]))
    print("  colour picker top .... %s" % d["colorTop"])
    print("  add-to-bag top ....... %s" % d["atcTop"])
    print("  reviews section ...... %s" % d["reviewsSection"])
    print("  js errors ............ %s" % d["jsErrors"])


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--live-compare", action="store_true",
                    help="also probe the same product on the old template, same theme")
    a = ap.parse_args()
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(device_scale_factor=2, is_mobile=True, has_touch=True,
                                   viewport={"width": 390, "height": 844})
        show("NEW / mobile 390", await probe(ctx, NEW, "new_m390", 390, 844))
        if a.live_compare:
            show("OLD / mobile 390", await probe(ctx, OLD, "old_m390", 390, 844))
        await ctx.close()
        ctx = await br.new_context(viewport={"width": 1440, "height": 900})
        show("NEW / desktop 1440", await probe(ctx, NEW, "new_d1440", 1440, 900))
        await ctx.close()
        await br.close()


asyncio.run(main())
