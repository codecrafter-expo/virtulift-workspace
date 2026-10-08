"""Gallery behaviour on one TC pack PDP, one viewport (v2: clicks only VISIBLE matches, resolved in-page).
In-page interactions only: no reloads, never Add to Cart; the popup's Update button only edits the in-page bundle."""
import asyncio, json, sys
from gal import *

LOG = []
VP = "m"

PICK_JS = r"""([sel0, frac]) => {
  const [sel, txt] = sel0.split('@@');
  const els = [...document.querySelectorAll(sel)].filter(e => !txt || (e.innerText || '').replace(/\s+/g, ' ').trim() === txt).filter(e => { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return r.width > 2 && r.height > 2 && cs.visibility !== 'hidden' && cs.display !== 'none'; });
  if (!els.length) return {n: 0, all: document.querySelectorAll(sel).length};
  const e = els[0]; e.scrollIntoView({block: 'center'});
  const r = e.getBoundingClientRect();
  return {n: els.length, all: document.querySelectorAll(sel).length, x: r.x + r.width / 2, y: r.y + r.height * frac, tag: e.tagName, cls: String(e.className).slice(0, 80), text: (e.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 60)};
}"""


async def clickv(pg, name, sel, frac=0.5, wait=3000):
    p = await pg.evaluate(PICK_JS, [sel, frac])
    if not p.get("n"):
        print("!! %s: no visible match for %s (all=%s)" % (name, sel, p.get("all")))
        LOG.append({"step": name, "error": "no visible match", "sel": sel, "all": p.get("all")})
        return False
    await pg.wait_for_timeout(250)
    p = await pg.evaluate(PICK_JS, [sel, frac])  # re-read after scroll
    await pg.mouse.click(p["x"], p["y"])
    LOG.append({"step": name + "_click", "pick": p})
    await pg.wait_for_timeout(wait)
    return True


async def snap(pg, tag, note="", shot=True, sel=None, full=False):
    await pg.wait_for_timeout(300)
    g = await gal(pg, sel)
    entry = {"step": tag, "note": note, "gallery": g}
    LOG.append(entry)
    print("\n### %s  %s" % (tag, note))
    print(brief(g))
    if shot and "error" not in g:
        try:
            if full:
                entry["shot"] = await H.page_shot(pg, "gallery/g03_%s_%s" % (VP, tag))
            else:
                await pg.evaluate("() => { const m = document.querySelector('.liquid-pdp__gallery-main'); if (m) m.scrollIntoView({block: 'start'}); window.scrollBy(0, -8); }")
                await pg.wait_for_timeout(450)
                r = await pg.evaluate("() => { const m = document.querySelector('.liquid-pdp__gallery-main'); const r = m.getBoundingClientRect(); return {x: r.x, y: r.y, w: r.width, h: r.height}; }")
                y0 = max(0, r["y"] - 4)
                path = os.path.join(H.SHOTS, "gallery", "g03_%s_%s.png" % (VP, tag))
                await pg.screenshot(path=path, clip={"x": 0, "y": y0, "width": pg.viewport_size["width"], "height": min(r["h"] + 10, pg.viewport_size["height"] - y0)})
                entry["shot"] = path
        except Exception as e:
            entry["shotErr"] = str(e)
    return g


async def main(handle, vp):
    global VP
    VP = vp
    async with H.session() as s:
        pg = await gopen(s, TC + handle + "?variant=41191650525256", vp)
        dupes = await pg.evaluate("""() => ({productColors: document.querySelectorAll('product-colors').length,
            visibleTiles: [...document.querySelectorAll("product-colors label:has(input[name*='curated-pack-selector'])")].filter(e => e.getBoundingClientRect().width > 2).length,
            allTiles: document.querySelectorAll("product-colors label:has(input[name*='curated-pack-selector'])").length,
            productInfos: document.querySelectorAll('product-info').length, galleries: document.querySelectorAll('product-gallery').length})""")
        LOG.append({"step": "dupes", "dupes": dupes})
        print("dupes:", dupes)
        await snap(pg, "s00_load", "first load (owner URL, ?variant = size S)", full=True)

        if vp == "d":
            # thumbs click + hover zoom + arrows
            ok = await clickv(pg, "thumb3", "product-gallery:not(t-custom-pack product-gallery) .js-swiper-thumbs .swiper-slide:nth-child(4)", 0.5, 1200)
            await snap(pg, "d01_thumb4", "clicked 4th thumbnail")
            ok = await clickv(pg, "next", "product-gallery:not(t-custom-pack product-gallery) .js-swiper-button-next", 0.5, 1000)
            await snap(pg, "d02_next", "clicked next arrow")
            # hover zoom
            p = await pg.evaluate(PICK_JS, ["product-gallery:not(t-custom-pack product-gallery) .swiper-slide-active .liquid-pdp__gallery-image", 0.3])
            if p.get("n"):
                await pg.mouse.move(p["x"] - 60, p["y"])
                await pg.wait_for_timeout(700)
                z = await pg.evaluate("""() => { const c = document.querySelector('product-gallery .swiper-slide-active .liquid-pdp__gallery-image'); const i = c.querySelector('img'); const cs = getComputedStyle(i);
                    return {cls: c.className, zoomVar: c.style.getPropertyValue('--zoom'), x: c.style.getPropertyValue('--zoom-pos-x'), y: c.style.getPropertyValue('--zoom-pos-y'), imgTransform: cs.transform, imgTransformOrigin: cs.transformOrigin, cursor: getComputedStyle(c).cursor, imgScale: cs.scale}; }""")
                LOG.append({"step": "d03_zoom", "zoom": z})
                print("zoom:", z)
                await H.page_shot(pg, "gallery/g03_d_d03_zoom")
                await pg.mouse.move(5, 5)
        else:
            # tap on an image: does anything open (lightbox)?
            before = await pg.evaluate("() => document.querySelectorAll('[open], .is-open, .active-modal, [aria-modal=true]').length")
            ok = await clickv(pg, "tapimg", "product-gallery:not(t-custom-pack product-gallery) .swiper-slide-active", 0.5, 1200)
            after = await pg.evaluate("() => ({n: document.querySelectorAll('[open], .is-open, .active-modal, [aria-modal=true]').length, bodyOverflow: getComputedStyle(document.body).overflow, url: location.href})")
            LOG.append({"step": "m01_tap", "before": before, "after": after})
            print("tap image -> ", before, after)

        # --- tile switch ---
        T = "product-colors label:has(input[name*='curated-pack-selector'][value='%s'])"
        await clickv(pg, "tile_allblack", T % "all-black-6-pack", 0.3)
        await snap(pg, "s05_tile_allblack", "clicked All Black tile")
        await pg.evaluate("() => [...document.querySelectorAll('product-gallery')].find(el => !el.closest('t-custom-pack')).swiper.slideToLoop(4, 0)")
        await pg.wait_for_timeout(300)
        await clickv(pg, "retap", T % "all-black-6-pack", 0.3, 1500)
        await snap(pg, "s06_retap_allblack", "moved to real 4, then re-tapped the selected All Black tile")
        await clickv(pg, "tile_seasonal", T % "seasonal-classic-crews-neck-6-pack", 0.3)
        await snap(pg, "s07_tile_seasonal", "clicked Seasonal tile")
        await clickv(pg, "tile_white", T % "all-white-classic-crews-6-pack", 0.3)
        await snap(pg, "s08_tile_allwhite", "clicked All White tile (has its own carousel video)")

        # --- Customize (bundle mode) ---
        C = ".liquid-pdp__product-colors-button-wrapper:has(input[value='%s']) [data-tcp-edit]"
        await clickv(pg, "customize_staple", C % "the-staple-6-pack", 0.5, 3500)
        await snap(pg, "s09_customize_staple", "Customize on Top Seller (6 colours) -> bundle mode")
        slots = await pg.evaluate("() => [...document.querySelectorAll('t-custom-pack [data-slot-filled], t-custom-pack [data-slot-empty]')].map(b => ({cls: b.className, idx: b.dataset.slotIndex, img: b.querySelector('img') ? b.querySelector('img').src : null, alt: b.querySelector('img') ? b.querySelector('img').alt : null, text: b.innerText.replace(/\\s+/g, ' ').trim()}))")
        LOG.append({"step": "s09_slots", "slots": slots})
        print("slots:", json.dumps(slots)[:1800])
        await clickv(pg, "customize_bw", C % "black-white-classic-crew-neck-6-pack", 0.5, 3000)
        await snap(pg, "s10_customize_bw", "Customize on Black & White (2 colours)")
        await clickv(pg, "customize_black", C % "all-black-6-pack", 0.5, 3000)
        await snap(pg, "s11_customize_allblack", "Customize on All Black (1 colour)")

        # --- edit a slot ---
        await clickv(pg, "open_slot", "t-custom-pack [data-slot-filled][data-slot-index='1']", 0.5, 2500)
        await snap(pg, "s12_popup_open", "popup opened on slot 2 (Black)", shot=False, sel="t-custom-pack product-gallery")
        await H.page_shot(pg, "gallery/g03_%s_s12_popup" % vp)
        btn = await pg.evaluate("() => { const b = document.querySelector('t-custom-pack [data-fs-confirm]'); return b ? {type: b.getAttribute('type'), form: !!b.closest('form'), text: b.innerText.trim()} : null; }")
        LOG.append({"step": "s12_confirm_btn", "btn": btn})
        print("confirm btn:", btn)
        await clickv(pg, "popup_white", "t-custom-pack label:has(input[value='white-crew-neck-tee'])", 0.5, 1800)
        await snap(pg, "s13_popup_white", "popup: picked White swatch", shot=False, sel="t-custom-pack product-gallery")
        await H.page_shot(pg, "gallery/g03_%s_s13_popup_white" % vp)
        if btn and btn.get("type") == "button" and not btn.get("form"):
            await clickv(pg, "popup_size", "t-custom-pack variant-selects label:has(input[value='M'])", 0.5, 700)
            await clickv(pg, "popup_update", "t-custom-pack [data-fs-confirm]", 0.5, 2500)
        await pg.keyboard.press("Escape")
        await pg.wait_for_timeout(500)
        await snap(pg, "s14_after_update", "slot 2 -> White M + Update (bundle = Black x5 + White)")

        # --- Custom Pack tile (empty) ---
        await clickv(pg, "byo", "product-colors [data-tcp-byo]", 0.4, 3000)
        await snap(pg, "s15_custompack_empty", "Custom Pack tile -> empty bundle")

        # --- exit bundle, tiers ---
        await clickv(pg, "tile_exit", T % "the-staple-6-pack", 0.3, 3000)
        await snap(pg, "s16_back_to_staple", "clicked Top Seller tile (exits bundle mode)")
        P = "product-pack-selector label:has(input[data-size='%s'])"
        await clickv(pg, "tier3", P % "3", 0.5, 5500)
        await snap(pg, "s17_tier3", "tier -> 3-Pack")
        LOG.append({"step": "s17_page", "page": await pg.evaluate(PAGE_JS)})
        await clickv(pg, "tier10", P % "10", 0.5, 5500)
        await snap(pg, "s18_tier10", "tier -> 10-Pack")
        LOG.append({"step": "s18_page", "page": await pg.evaluate(PAGE_JS)})
        await clickv(pg, "tierS", P % "Single", 0.5, 5500)
        await snap(pg, "s19_singles", "tier -> Singles")
        LOG.append({"step": "s19_page", "page": await pg.evaluate(PAGE_JS)})
        S = "product-colors label:has(input[value='%s'])"
        await clickv(pg, "sw_white", S % "white-crew-neck-tee", 0.5, 3500)
        await snap(pg, "s20_single_white", "Singles: White swatch")
        await clickv(pg, "sw_citadel", S % "citadel-classic-crew-neck", 0.5, 3500)
        await snap(pg, "s21_single_citadel", "Singles: Citadel swatch (no own carousel video)")

        # --- 6-Pack again, Length / Hem ---
        await clickv(pg, "tier6", P % "6", 0.5, 5500)
        await snap(pg, "s22_tier6_again", "tier -> 6-Pack again")
        L = "product-style label:has(input[name='product-style-alternative_length_family'])"
        await clickv(pg, "tall", L + "@@Tall", 0.5, 5500)
        await snap(pg, "s23_length_tall", "Length -> Tall")
        LOG.append({"step": "s23_page", "page": await pg.evaluate(PAGE_JS)})
        await clickv(pg, "regular", L + "@@Regular", 0.5, 5500)
        await snap(pg, "s24_length_regular", "Length -> Regular")
        await clickv(pg, "curved", "product-style label:has(input[name='product-style'])@@Curved", 0.5, 5500)
        await snap(pg, "s25_hem_curved", "Hem -> Curved")
        LOG.append({"step": "s25_page", "page": await pg.evaluate(PAGE_JS)})
        await clickv(pg, "short", L + "@@Short", 0.5, 5500)
        await snap(pg, "s26_length_short", "Length -> Short")
        LOG.append({"step": "s26_page", "page": await pg.evaluate(PAGE_JS)})
        save(LOG, "g03_%s_%s" % (handle, vp))


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2]))
