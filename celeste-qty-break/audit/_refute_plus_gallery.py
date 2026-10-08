# Independent check: does the PLUS page have the TC gallery (clx-tcg) or the theme's pdp media grid?
# Read-only. LIVE theme only. CelesteQAbot UA comes from harness.
import asyncio, json, os, sys
import harness as H

LIVE = H.LIVE_THEME
H.URLS["plus_live"] = ("https://celestelamour.com/products/"
                       "hl-high-waisted-side-pocket-plus-size-shaping-training-7-8-leggings"
                       "?variant=44935950532659&no_popup=1")
H.CELESTE = tuple(H.CELESTE) + ("plus_live",)

PROBE = """() => {
  const q = s => document.querySelector(s);
  const panel = q('.pdp-media-panel');
  const panels = [...document.querySelectorAll('.pdp-media-panel')];
  const info = el => { if (!el) return null; const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
    return {tag: el.tagName.toLowerCase(), cls: el.className, id: el.id,
            w: Math.round(r.width), h: Math.round(r.height), display: cs.display,
            flexDir: cs.flexDirection, gridCols: cs.gridTemplateColumns, overflow: cs.overflow,
            visibility: cs.visibility, ar: cs.aspectRatio}; };
  const grid = q('.pdp-image-grid');
  const kids = grid ? [...grid.children].map(c => { const r = c.getBoundingClientRect(), cs = getComputedStyle(c);
      return {cls: c.className, w: Math.round(r.width), h: Math.round(r.height), display: cs.display,
              alt: (c.querySelector('img')||{}).alt || null}; }) : null;
  return {
    url: location.pathname + location.search,
    theme: window.Shopify && Shopify.theme && {id: Shopify.theme.id, role: Shopify.theme.role},
    template: document.body.className,
    panelCount: panels.length,
    panel: info(panel),
    panelHasClxTcg: !!(panel && panel.classList.contains('clx-tcg')),
    anyClxTcgInDom: document.querySelectorAll('[class*="clx-tcg"]').length,
    clxTcgNodes: [...document.querySelectorAll('[class*="clx-tcg"]')].slice(0,12).map(info),
    rail: info(q('.clx-tcg-rail')),
    railThumbs: document.querySelectorAll('.clx-tcg-thumb').length,
    stage: info(q('.clx-tcg-stage')),
    arrows: [...document.querySelectorAll('.clx-tcg-arrow')].map(info),
    bar: info(q('.clx-tcg-bar')),
    grid: info(grid),
    gridHasFallback: !!(grid && grid.classList.contains('clx-gallery-fallback')),
    gridChildren: kids,
    gridChildCount: grid ? grid.children.length : null,
    visibleItems: document.querySelectorAll('.pdp-image-grid .pdp-media-item.is-visible').length,
    mediaItems: document.querySelectorAll('.pdp-image-grid .pdp-media-item').length,
    mobileThumbs: info(q('.pdp-mobile-media-thumbs')),
    mobileThumbBtns: document.querySelectorAll('.pdp-mobile-media-thumb').length,
    // widget / snippet markers anywhere on the page
    markers: {
      clxPk: document.querySelectorAll('.clx-pk').length,
      clxQtyBreak: document.querySelectorAll('[class*="clx-qty"]').length,
      packSelector: document.querySelectorAll('product-pack-selector, .clx-pk-tier, [class*="clx-pk-"]').length,
    },
    // does the page source even contain the tcgallery stylesheet text?
    srcHasTcgStyle: document.documentElement.innerHTML.indexOf('clx-tcg-rail') !== -1,
    srcHasClxPack: document.documentElement.innerHTML.indexOf('clx-pack') !== -1,
  };
}"""

async def main():
    out = {}
    async with H.session() as s:
        for site in ("plus_live", "pk_live"):
            for vp in ("d", "m"):
                pg = await s.open(site, vp)
                r = await pg.evaluate(PROBE)
                r["_vp"] = vp
                out["%s_%s" % (site, vp)] = r
                print("### %s %s theme=%s" % (site, vp, r["theme"]))
                print(json.dumps({k: r[k] for k in (
                    "panelCount","panel","panelHasClxTcg","anyClxTcgInDom","rail","railThumbs","stage",
                    "bar","grid","gridHasFallback","gridChildCount","visibleItems","mediaItems",
                    "mobileThumbs","mobileThumbBtns","markers","srcHasTcgStyle","srcHasClxPack")},
                    indent=1)[:3000])
                print("  gridChildren:", json.dumps(r["gridChildren"])[:900])
                print("  arrows:", json.dumps(r["arrows"])[:400])
                print()
    with open(os.path.join(H.ROOT, "data", "_refute_plus_gallery.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)

asyncio.run(main())
