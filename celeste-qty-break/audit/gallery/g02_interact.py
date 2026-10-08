"""Gallery behaviour on one TC pack PDP, one viewport. Every step is an in-page interaction (no reloads,
never Add to Cart; the popup's Update button only edits the in-page bundle). Snapshot after each step."""
import asyncio, json, sys, time
from gal import *

LOG = []


async def snap(pg, vp, tag, note="", shot=True, sel=None):
    await pg.wait_for_timeout(300)
    g = await gal(pg, sel)
    entry = {"step": tag, "note": note, "gallery": g}
    LOG.append(entry)
    print("\n### %s  %s" % (tag, note))
    print(brief(g))
    if shot and "error" not in g:
        try:
            await pg.evaluate("() => { const m = document.querySelector('.liquid-pdp__gallery-main'); if (m) m.scrollIntoView({block: 'start'}); window.scrollBy(0, -10); }")
            await pg.wait_for_timeout(500)
            r = await pg.evaluate("() => { const m = document.querySelector('.liquid-pdp__gallery-main'); const r = m.getBoundingClientRect(); return {x: r.x, y: r.y, w: r.width, h: r.height}; }")
            path = os.path.join(H.SHOTS, "gallery", "g02_%s_%s.png" % (vp, tag))
            await pg.screenshot(path=path, clip={"x": 0, "y": max(0, r["y"] - 4), "width": pg.viewport_size["width"], "height": min(r["h"] + 12, pg.viewport_size["height"] - max(0, r["y"] - 4))})
            entry["shot"] = path
        except Exception as e:
            entry["shotErr"] = str(e)
    return g


async def click_label_top(pg, selector, frac=0.3):
    loc = pg.locator(selector).first
    await loc.scroll_into_view_if_needed()
    box = await loc.bounding_box()
    await pg.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] * frac)


async def step(name, coro):
    try:
        return await coro
    except Exception as e:
        print("!! step %s failed: %s" % (name, e))
        LOG.append({"step": name, "error": str(e)})


async def main(handle, vp):
    async with H.session() as s:
        pg = await gopen(s, TC + handle + "?variant=41191650525256", vp)
        await snap(pg, vp, "s00_load", "first load (owner URL, ?variant = size S)")

        # --- swipe / next behaviour ---
        swipe_trace = []
        await H.to(pg, ".liquid-pdp__gallery-main", "start")
        r = await pg.evaluate("() => { const r = document.querySelector('.liquid-pdp__gallery-main').getBoundingClientRect(); return {x: r.x, y: r.y, w: r.width, h: r.height}; }")
        y = r["y"] + min(r["h"], 240) / 2
        await pg.mouse.move(r["x"] + r["w"] * 0.85, y)
        await pg.mouse.down()
        for k in range(1, 11):
            await pg.mouse.move(r["x"] + r["w"] * (0.85 - 0.07 * k), y)
            await pg.wait_for_timeout(16)
        await pg.mouse.up()
        await pg.wait_for_timeout(900)
        await snap(pg, vp, "s01_swipe1", "after one left drag/swipe")
        for k in range(12):
            st = await pg.evaluate("""() => { const g = [...document.querySelectorAll('product-gallery')].find(el => !el.closest('t-custom-pack')); const sw = g.swiper; sw.slideNext(0);
               const f = g.querySelector('.swiper-pagination-progressbar-fill'); const v = g.querySelector('video');
               return {active: sw.activeIndex, real: sw.realIndex, fill: getComputedStyle(f).transform, gh: Math.round(g.getBoundingClientRect().height), wh: Math.round(g.querySelector('.swiper-wrapper').getBoundingClientRect().height), videoPaused: v ? v.paused : null}; }""")
            await pg.wait_for_timeout(250)
            st["gh2"] = await pg.evaluate("() => Math.round([...document.querySelectorAll('product-gallery')].find(el => !el.closest('t-custom-pack')).getBoundingClientRect().height)")
            swipe_trace.append(st)
        LOG.append({"step": "s02_slideNext_trace", "trace": swipe_trace})
        print("slideNext trace:", json.dumps(swipe_trace))
        await pg.evaluate("() => [...document.querySelectorAll('product-gallery')].find(el => !el.closest('t-custom-pack')).swiper.slideToLoop(3, 0)")
        await snap(pg, vp, "s03_at3", "moved to real index 3 before size change")

        # --- size select (M) ---
        await step("size", click_label_top(pg, "variant-selects:not(t-custom-pack variant-selects) label:has(input[value='M'])", 0.5))
        await pg.wait_for_timeout(1800)
        await snap(pg, vp, "s04_sizeM", "selected size M (gallery was on real 3)")

        # --- tile switch ---
        await step("tile", click_label_top(pg, "product-colors label:has(input[value='all-black-6-pack'])", 0.3))
        await pg.wait_for_timeout(3000)
        await snap(pg, vp, "s05_tile_allblack", "clicked All Black tile")
        await pg.evaluate("() => [...document.querySelectorAll('product-gallery')].find(el => !el.closest('t-custom-pack')).swiper.slideToLoop(4, 0)")
        await pg.wait_for_timeout(300)
        await step("retap", click_label_top(pg, "product-colors label:has(input[value='all-black-6-pack'])", 0.3))
        await pg.wait_for_timeout(1500)
        await snap(pg, vp, "s06_retap_allblack", "moved to real 4, then re-tapped the selected All Black tile")
        await step("tile2", click_label_top(pg, "product-colors label:has(input[value='seasonal-classic-crews-neck-6-pack'])", 0.3))
        await pg.wait_for_timeout(3000)
        await snap(pg, vp, "s07_tile_seasonal", "clicked Seasonal tile")
        await step("tile3", click_label_top(pg, "product-colors label:has(input[value='tc-short-sleeve-classic-crew-neck-6-pack'])", 0.3))
        await pg.wait_for_timeout(3000)
        await snap(pg, vp, "s08_tile_flash", "clicked Flash Deal tile")

        # --- Customize (bundle mode) on the Top Seller (6 colours) ---
        await step("customize", pg.locator(".liquid-pdp__product-colors-button-wrapper:has(input[value='the-staple-6-pack']) [data-tcp-edit]").first.click())
        await pg.wait_for_timeout(3500)
        await snap(pg, vp, "s09_customize_staple", "Customize on Top Seller (6 colours) -> bundle mode")
        slots = await pg.evaluate("() => [...document.querySelectorAll('t-custom-pack [data-slot-filled], t-custom-pack [data-slot-empty]')].map(b => ({cls: b.className, idx: b.dataset.slotIndex, img: b.querySelector('img') ? b.querySelector('img').src : null, alt: b.querySelector('img') ? b.querySelector('img').alt : null, text: b.innerText.replace(/\\s+/g, ' ').trim()}))")
        LOG.append({"step": "s09_slots", "slots": slots})
        print("slots:", json.dumps(slots)[:1500])

        # --- Customize on a 2-colour pack and a 1-colour pack ---
        await step("customize_bw", pg.locator(".liquid-pdp__product-colors-button-wrapper:has(input[value='black-white-classic-crew-neck-6-pack']) [data-tcp-edit]").first.click())
        await pg.wait_for_timeout(3000)
        await snap(pg, vp, "s10_customize_bw", "Customize on Black & White (2 colours)")
        await step("customize_black", pg.locator(".liquid-pdp__product-colors-button-wrapper:has(input[value='all-black-6-pack']) [data-tcp-edit]").first.click())
        await pg.wait_for_timeout(3000)
        await snap(pg, vp, "s11_customize_allblack", "Customize on All Black (1 colour)")

        # --- edit a slot: open popup on slot 2, look at the popup gallery, pick White + M, Update ---
        await step("open_slot", pg.locator("t-custom-pack [data-slot-filled][data-slot-index='1']").first.click())
        await pg.wait_for_timeout(2500)
        await snap(pg, vp, "s12_popup_open", "popup opened on slot 2 (Black)", shot=False, sel="t-custom-pack product-gallery")
        await H.page_shot(pg, "gallery/g02_%s_s12_popup" % vp)
        btn = await pg.evaluate("() => { const b = document.querySelector('t-custom-pack [data-fs-confirm]'); return b ? {type: b.getAttribute('type'), form: !!b.closest('form'), text: b.innerText.trim()} : null; }")
        LOG.append({"step": "s12_confirm_btn", "btn": btn})
        print("confirm btn:", btn)
        await step("popup_swatch", click_label_top(pg, "t-custom-pack label:has(input[value='white-crew-neck-tee'])", 0.5))
        await pg.wait_for_timeout(1500)
        await snap(pg, vp, "s13_popup_white", "popup: picked White swatch", shot=False, sel="t-custom-pack product-gallery")
        await H.page_shot(pg, "gallery/g02_%s_s13_popup_white" % vp)
        if btn and btn.get("type") == "button" and not btn.get("form"):
            await step("popup_size", click_label_top(pg, "t-custom-pack variant-selects label:has(input[value='M'])", 0.5))
            await pg.wait_for_timeout(600)
            await step("popup_update", pg.locator("t-custom-pack [data-fs-confirm]").first.click())
            await pg.wait_for_timeout(2000)
        else:
            await pg.keyboard.press("Escape")
        await snap(pg, vp, "s14_after_update", "slot 2 -> White M, Update (bundle now Black x5 + White)")

        # --- Custom Pack tile (empty bundle) ---
        await step("byo", pg.locator("product-colors [data-tcp-byo]").first.click())
        await pg.wait_for_timeout(3000)
        await snap(pg, vp, "s15_custompack_empty", "Custom Pack tile -> empty bundle")

        # --- exit bundle via a curated tile, then switch tier ---
        await step("tile_exit", click_label_top(pg, "product-colors label:has(input[value='the-staple-6-pack'])", 0.3))
        await pg.wait_for_timeout(3000)
        await snap(pg, vp, "s16_back_to_staple", "clicked Top Seller tile (exits bundle mode)")
        await step("tier3", click_label_top(pg, "product-pack-selector label:has(input[data-size='3'])", 0.5))
        await pg.wait_for_timeout(5000)
        await snap(pg, vp, "s17_tier3", "tier -> 3-Pack")
        page3 = await pg.evaluate(PAGE_JS)
        LOG.append({"step": "s17_page", "page": page3})
        await step("tier10", click_label_top(pg, "product-pack-selector label:has(input[data-size='10'])", 0.5))
        await pg.wait_for_timeout(5000)
        await snap(pg, vp, "s18_tier10", "tier -> 10-Pack")
        page10 = await pg.evaluate(PAGE_JS)
        LOG.append({"step": "s18_page", "page": page10})
        await step("tierS", click_label_top(pg, "product-pack-selector label:has(input[data-size='Single'])", 0.5))
        await pg.wait_for_timeout(5000)
        await snap(pg, vp, "s19_singles", "tier -> Singles")
        page1 = await pg.evaluate(PAGE_JS)
        LOG.append({"step": "s19_page", "page": page1})
        # singles swatch change (white)
        await step("sw_white", click_label_top(pg, "product-colors label:has(input[value='white-crew-neck-tee'])", 0.5))
        await pg.wait_for_timeout(3000)
        await snap(pg, vp, "s20_single_white", "Singles: White swatch")
        await step("sw_citadel", click_label_top(pg, "product-colors label:has(input[value='citadel-classic-crew-neck'])", 0.5))
        await pg.wait_for_timeout(3000)
        await snap(pg, vp, "s21_single_citadel", "Singles: Citadel swatch (no own carousel video)")

        # --- back to 6-pack then Length / Hem ---
        await step("tier6", click_label_top(pg, "product-pack-selector label:has(input[data-size='6'])", 0.5))
        await pg.wait_for_timeout(5000)
        await snap(pg, vp, "s22_tier6_again", "tier -> 6-Pack again")
        await step("tall", click_label_top(pg, "product-style label:has-text('Tall')", 0.5))
        await pg.wait_for_timeout(5000)
        await snap(pg, vp, "s23_length_tall", "Length -> Tall")
        pagetall = await pg.evaluate(PAGE_JS)
        LOG.append({"step": "s23_page", "page": pagetall})
        await step("regular", click_label_top(pg, "product-style label:has-text('Regular')", 0.5))
        await pg.wait_for_timeout(5000)
        await snap(pg, vp, "s24_length_regular", "Length -> Regular")
        await step("curved", click_label_top(pg, "product-style label:has-text('Curved')", 0.5))
        await pg.wait_for_timeout(5000)
        await snap(pg, vp, "s25_hem_curved", "Hem -> Curved")
        pagecurved = await pg.evaluate(PAGE_JS)
        LOG.append({"step": "s25_page", "page": pagecurved})
        await step("short", click_label_top(pg, "product-style label:has-text('Short')", 0.5))
        await pg.wait_for_timeout(5000)
        await snap(pg, vp, "s26_length_short", "Length -> Short (from Curved)")
        pageshort = await pg.evaluate(PAGE_JS)
        LOG.append({"step": "s26_page", "page": pageshort})
        save(LOG, "g02_%s_%s" % (handle, vp))


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2]))
