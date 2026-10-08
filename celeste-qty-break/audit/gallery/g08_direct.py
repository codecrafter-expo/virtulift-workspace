"""Direct first loads of named TC pack URLs (server-rendered gallery): slide list, initial slide, video,
how a square hero sits in the 4:5 frame; on desktop also the hover zoom + active-thumb style."""
import asyncio, json, sys
from gal import *
from act import Run, PICK_JS, NOSMOOTH

THUMB_JS = r"""() => { const g = [...document.querySelectorAll('product-gallery')].find(el => !el.closest('t-custom-pack'));
  const t = g.querySelector('.js-swiper-thumbs .swiper-slide-thumb-active') || g.querySelector('.js-swiper-thumbs .swiper-slide');
  if (!t) return null; const im = t.querySelector('img'); const a = getComputedStyle(t, '::after'), b = getComputedStyle(t, '::before'), ci = getComputedStyle(im);
  const play = t.querySelector('.video-thumb-play-icon');
  const first = g.querySelector('.js-swiper-thumbs .swiper-slide');
  return {activeCls: t.className, imgBorder: ci.border, imgOutline: ci.outline, imgRadius: ci.borderRadius, imgBoxShadow: ci.boxShadow, imgOpacity: ci.opacity,
          slideBorder: getComputedStyle(t).border, slideOutline: getComputedStyle(t).outline, after: {content: a.content, border: a.border, inset: a.inset, radius: a.borderRadius}, before: {content: b.content, border: b.border},
          firstThumbHtml: first ? first.innerHTML.replace(/\s+/g, ' ').slice(0, 500) : null}; }"""

ZOOM_JS = r"""() => { const c = document.querySelector('product-gallery .js-swiper .swiper-slide-active .liquid-pdp__gallery-image'); if (!c) return null; const i = c.querySelector('img'); const cs = getComputedStyle(i);
  return {cls: c.className, zoomVar: c.style.getPropertyValue('--zoom'), x: c.style.getPropertyValue('--zoom-pos-x'), y: c.style.getPropertyValue('--zoom-pos-y'), transform: cs.transform, origin: cs.transformOrigin, scale: cs.scale, cursor: getComputedStyle(c).cursor, imgCursor: cs.cursor, transition: cs.transition, overflow: getComputedStyle(c).overflow}; }"""


async def main(vp, *urls):
    run = Run("g08", vp)
    async with H.session() as s:
        for u in urls:
            handle = u.split("/products/")[1].split("?")[0]
            key = handle + ("_v" if "variant=" in u else "_nov")
            pg = await gopen(s, u, vp)
            await pg.evaluate(NOSMOOTH)
            g = await run.snap(pg, "load_" + key, "direct load " + u)
            page = await pg.evaluate(PAGE_JS)
            vd = await pg.evaluate("() => { const el = document.querySelector('.js-pdp-product-context-json'); return el ? JSON.parse(el.textContent).video_data : null; }")
            run.log.append({"step": "page_" + key, "page": {k: page[k] for k in ("title", "tiers", "tiles", "styles", "custom")}, "pi": {k: page["piData"].get(k) for k in ("productPackSize", "selectedSize", "selectedVariantImagePosition", "variantId", "productHandle")}, "video_data_pos": (vd or {}).get("video_position"), "family_video": ((vd or {}).get("family_carousel_video") or {}).get("id")})
            print("PI:", {k: page["piData"].get(k) for k in ("productPackSize", "selectedSize", "selectedVariantImagePosition", "variantId")}, "video_pos", (vd or {}).get("video_position"))
            if vp == "d":
                th = await pg.evaluate(THUMB_JS)
                run.log.append({"step": "thumb_" + key, "thumb": th})
                print("thumb:", json.dumps(th)[:900])
                pz = await pg.evaluate(PICK_JS, ["product-gallery .js-swiper .swiper-slide-active .liquid-pdp__gallery-image", 0.45, True])
                if pz.get("n"):
                    await pg.wait_for_timeout(300)
                    pz = await pg.evaluate(PICK_JS, ["product-gallery .js-swiper .swiper-slide-active .liquid-pdp__gallery-image", 0.45, False])
                    z0 = await pg.evaluate(ZOOM_JS)
                    await pg.mouse.move(pz["x"] - 120, pz["y"] - 40)
                    await pg.mouse.move(pz["x"] - 100, pz["y"] - 30)
                    await pg.wait_for_timeout(800)
                    z1 = await pg.evaluate(ZOOM_JS)
                    run.log.append({"step": "zoom_" + key, "before": z0, "hover": z1})
                    print("zoom before:", z0)
                    print("zoom hover :", z1)
                    await H.page_shot(pg, "gallery/g08_d_zoom_" + key)
                    await pg.mouse.move(1435, 895)
        run.save("g08_direct_%s" % vp)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], *sys.argv[2:]))
