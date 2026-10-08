"""Desktop (1440x900) gallery behaviour on the staple 6-Pack: layout, thumbnails, arrows, hover zoom,
tile switch, bundle, tiers, Length/Hem, Singles. In-page only; never Add to Cart."""
import asyncio, json, sys
from gal import *
from act import Run, PICK_JS, NOSMOOTH

LAYOUT_JS = r"""() => { const g = [...document.querySelectorAll('product-gallery')].find(el => !el.closest('t-custom-pack'));
  const R = el => { if (!el) return null; const r = el.getBoundingClientRect(); return {x: Math.round(r.x), y: Math.round(r.y + scrollY), w: Math.round(r.width), h: Math.round(r.height)}; };
  const cs = el => el ? (s => ({display: s.display, gridTemplateColumns: s.gridTemplateColumns, gap: s.gap, position: s.position, top: s.top, w: s.width, h: s.height, flexDirection: s.flexDirection, aspectRatio: s.aspectRatio, objectFit: s.objectFit, bg: s.backgroundColor, borderRadius: s.borderRadius, opacity: s.opacity, border: s.border, outline: s.outline}))(getComputedStyle(el)) : null;
  const pi = document.querySelector('product-info');
  return {galleryLayout: pi.dataset.galleryLayout, piCls: pi.className, gallery: R(g), main: R(document.querySelector('.liquid-pdp__gallery-main')), mainCs: cs(document.querySelector('.liquid-pdp__gallery-main')),
    swiperCs: cs(g.querySelector('.js-swiper')), swiperR: R(g.querySelector('.js-swiper')), thumbs: R(g.querySelector('.js-swiper-thumbs')), thumbsCs: cs(g.querySelector('.js-swiper-thumbs')),
    thumbSlides: [...g.querySelectorAll('.js-swiper-thumbs .swiper-slide')].map(s => ({r: R(s), cls: s.className, cs: cs(s), img: cs(s.querySelector('img'))})).slice(0, 12),
    ui: R(document.querySelector('.liquid-pdp__ui')), uiCs: cs(document.querySelector('.liquid-pdp__ui')),
    slide0: R(g.querySelector('.js-swiper .swiper-slide-active')), img0: cs(g.querySelector('.js-swiper .swiper-slide-active img')), imgBox: cs(g.querySelector('.js-swiper .swiper-slide-active .liquid-pdp__gallery-image')),
    nav: [...g.querySelectorAll('.js-swiper-button-prev, .js-swiper-button-next')].map(b => ({r: R(b), cls: b.className, cs: cs(b), html: b.innerHTML.replace(/\s+/g, ' ').slice(0, 300)})),
    pag: R(g.querySelector('.swiper-pagination')), pagCs: cs(g.querySelector('.swiper-pagination'))}; }"""


async def main(handle, part="all"):
    run = Run("g06", "d")
    T = "product-colors label:has(input[name*='curated-pack-selector'][value='%s'])"
    C = ".liquid-pdp__product-colors-button-wrapper:has(input[value='%s']) [data-tcp-edit]"
    P = "product-pack-selector label:has(input[data-size='%s'])"
    L = "product-style label:has(input[name='product-style-alternative_length_family'])"
    async with H.session() as s:
        pg = await gopen(s, TC + handle + "?variant=41191650525256", "d")
        await pg.evaluate(NOSMOOTH)
        await run.snap(pg, "s00_load", "first load", full=True)
        lay = await pg.evaluate(LAYOUT_JS)
        run.log.append({"step": "d_layout", "layout": lay})
        print("layout:", json.dumps(lay)[:3500])
        if part == "all":
          await run.click(pg, "thumb4", "product-gallery .js-swiper-thumbs .swiper-slide:nth-child(4)", 0.5, 1200)
        await run.snap(pg, "d01_thumb4", "clicked 4th thumbnail")
        await run.click(pg, "next", "product-gallery .js-swiper-button-next", 0.5, 1000)
        await run.snap(pg, "d02_next", "next arrow")
        await run.click(pg, "thumb1", "product-gallery .js-swiper-thumbs .swiper-slide:nth-child(1)", 0.5, 1500)
        await run.snap(pg, "d03_thumb1_video", "clicked 1st thumbnail (video)")
        await run.click(pg, "thumb2", "product-gallery .js-swiper-thumbs .swiper-slide:nth-child(2)", 0.5, 1200)
        pz = await pg.evaluate(PICK_JS, ["product-gallery .js-swiper .swiper-slide-active .liquid-pdp__gallery-image", 0.4, False])
        if pz.get("n"):
            await pg.mouse.move(pz["x"] - 80, pz["y"])
            await pg.mouse.move(pz["x"] - 60, pz["y"] + 10)
            await pg.wait_for_timeout(700)
            z = await pg.evaluate("""() => { const c = document.querySelector('product-gallery .js-swiper .swiper-slide-active .liquid-pdp__gallery-image'); const i = c.querySelector('img'); const cs = getComputedStyle(i);
                return {cls: c.className, zoomVar: c.style.getPropertyValue('--zoom'), x: c.style.getPropertyValue('--zoom-pos-x'), y: c.style.getPropertyValue('--zoom-pos-y'), transform: cs.transform, origin: cs.transformOrigin, scale: cs.scale, cursor: getComputedStyle(c).cursor, transition: cs.transition}; }""")
            run.log.append({"step": "d04_zoom", "zoom": z})
            print("zoom:", z)
            await H.page_shot(pg, "gallery/g06_d_d04_zoom")
            await pg.mouse.move(1430, 890)
        await run.click(pg, "tile_seasonal", T % "seasonal-classic-crews-neck-6-pack", 0.3, 3500)
        await run.snap(pg, "d05_tile_seasonal", "Seasonal tile (expect slide 1, video skipped)")
        await run.click(pg, "customize_staple", C % "the-staple-6-pack", 0.5, 3500)
        await run.snap(pg, "d06_customize_staple", "Customize Top Seller")
        await run.click(pg, "byo", "product-colors [data-tcp-byo]", 0.4, 3000)
        await run.snap(pg, "d07_custompack", "Custom Pack tile")
        await run.click(pg, "tile_exit", T % "the-staple-6-pack", 0.3, 3500)
        await run.snap(pg, "d08_staple_again", "Top Seller tile (exit bundle)")
        await run.click(pg, "tier3", P % "3", 0.5, 6000)
        await run.snap(pg, "d09_tier3", "tier -> 3-Pack (section swap)")
        await run.click(pg, "tier6", P % "6", 0.5, 6000)
        await run.snap(pg, "d10_tier6", "tier -> 6-Pack (section swap; staple has a server-rendered video)")
        await run.click(pg, "tall", L + "@@Tall", 0.5, 6000)
        await run.snap(pg, "d11_tall", "Length -> Tall (from 6-Pack)")
        run.log.append({"step": "d11_page", "page": await pg.evaluate(PAGE_JS)})
        await run.click(pg, "regular", L + "@@Regular", 0.5, 6000)
        await run.snap(pg, "d12_regular", "Length -> Regular")
        await run.click(pg, "curved", "product-style label:has(input[name='product-style'])@@Curved", 0.5, 6000)
        await run.snap(pg, "d13_curved", "Hem -> Curved (from 6-Pack)")
        run.log.append({"step": "d13_page", "page": await pg.evaluate(PAGE_JS)})
        await run.click(pg, "straight", "product-style label:has(input[name='product-style'])@@Straight", 0.5, 6000)
        await run.snap(pg, "d14_straight", "Hem -> Straight")
        await run.click(pg, "short", L + "@@Short", 0.5, 6000)
        await run.snap(pg, "d15_short", "Length -> Short (from 6-Pack)")
        run.log.append({"step": "d15_page", "page": await pg.evaluate(PAGE_JS)})
        await run.click(pg, "tierS", P % "Single", 0.5, 6000)
        await run.snap(pg, "d16_singles", "tier -> Singles")
        await run.click(pg, "sw_navy", "product-colors label:has(input[value='navy-crew-neck-tee'])", 0.5, 3500)
        await run.snap(pg, "d17_single_navy", "Singles swatch Navy")
        await run.click(pg, "size_L", "variant-selects label:has(input[value='L'])", 0.5, 2500)
        await run.snap(pg, "d18_single_sizeL", "Singles size L")
        run.save("g06_%s_d" % handle)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
