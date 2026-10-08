"""Desktop (1440x900) part 2 on the staple 6-Pack: tile switch, re-tap, bundle (Customize / popup /
Custom Pack), tiers, Length/Hem, Singles swatch + size. Clicks are hit-tested (elementFromPoint) and
fall back to element.click() when something else is on top. In-page only; never Add to Cart."""
import asyncio, json, sys
from gal import *
from act import Run, PICK_JS, NOSMOOTH


async def main(handle):
    run = Run("g07", "d")
    T = "product-colors label:has(input[name*='curated-pack-selector'][value='%s'])"
    C = ".liquid-pdp__product-colors-button-wrapper:has(input[value='%s']) [data-tcp-edit]"
    P = "product-pack-selector label:has(input[data-size='%s'])"
    L = "product-style label:has(input[name='product-style-alternative_length_family'])"
    G = "() => [...document.querySelectorAll('product-gallery')].find(el => !el.closest('t-custom-pack')).swiper.slideToLoop(%d, 0)"
    async with H.session() as s:
        pg = await gopen(s, TC + handle + "?variant=41191650525256", "d")
        await pg.evaluate(NOSMOOTH)
        await run.snap(pg, "s00_load", "first load", full=True)
        await pg.evaluate(G % 4)
        await run.click(pg, "tile_seasonal", T % "seasonal-classic-crews-neck-6-pack", 0.3, 3500)
        await run.snap(pg, "d05_tile_seasonal", "Seasonal tile from real 4 (desktop: expect slide 1, video skipped)")
        await pg.evaluate(G % 5)
        await pg.wait_for_timeout(300)
        await run.click(pg, "retap", T % "seasonal-classic-crews-neck-6-pack", 0.3, 1500)
        await run.snap(pg, "d05b_retap", "real 5, re-tapped selected Seasonal tile")
        await run.click(pg, "customize_staple", C % "the-staple-6-pack", 0.5, 3500)
        await run.snap(pg, "d06_customize_staple", "Customize Top Seller")
        await run.click(pg, "open_slot", "t-custom-pack [data-slot-filled][data-slot-index='2']", 0.5, 2500)
        await run.snap(pg, "d06b_popup_navy", "popup on slot 3 (Navy)", shot=False, sel="t-custom-pack product-gallery")
        await H.page_shot(pg, "gallery/g07_d_d06b_popup")
        await pg.keyboard.press("Escape")
        await pg.wait_for_timeout(700)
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
        await run.click(pg, "sw_white", "product-colors label:has(input[value='white-crew-neck-tee'])", 0.5, 3500)
        await run.snap(pg, "d17_single_white", "Singles swatch White")
        await pg.evaluate(G % 5)
        await run.click(pg, "size_L", "variant-selects label:has(input[value='L'])", 0.5, 2500)
        await run.snap(pg, "d18_single_sizeL", "Singles size L (gallery was on real 5)")
        run.save("g07_%s_d" % handle)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
