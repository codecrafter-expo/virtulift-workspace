"""Gallery behaviour, v3: smooth scrolling disabled (measurement aid only), clicks resolved on VISIBLE
elements after an instant scroll, tiles expanded first. In-page only; never Add to Cart (the popup's
Update button only edits the in-page bundle; checked to be type=button outside any form)."""
import asyncio, json, sys
from gal import *

LOG = []
VP = "m"
TAG = "g05"

PICK_JS = r"""([sel0, frac, doScroll]) => {
  const [sel, txt] = sel0.split('@@');
  const vis = e => { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return r.width > 2 && r.height > 2 && cs.visibility !== 'hidden' && cs.display !== 'none'; };
  const els = [...document.querySelectorAll(sel)].filter(e => !txt || (e.innerText || '').replace(/\s+/g, ' ').trim() === txt).filter(vis);
  if (!els.length) return {n: 0, all: document.querySelectorAll(sel).length};
  const e = els[0];
  if (doScroll) e.scrollIntoView({block: 'center', inline: 'center', behavior: 'instant'});
  const r = e.getBoundingClientRect();
  return {n: els.length, all: document.querySelectorAll(sel).length, x: r.x + r.width / 2, y: r.y + r.height * frac, vh: innerHeight, tag: e.tagName, cls: String(e.className).slice(0, 80), text: (e.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 60)};
}"""

NOSMOOTH = "() => { const s = document.createElement('style'); s.textContent = 'html, body, * { scroll-behavior: auto !important; }'; document.head.appendChild(s); }"


async def clickv(pg, name, sel, frac=0.5, wait=3000):
    p = await pg.evaluate(PICK_JS, [sel, frac, True])
    if not p.get("n"):
        print("!! %s: no visible match for %s (all=%s)" % (name, sel, p.get("all")))
        LOG.append({"step": name, "error": "no visible match", "sel": sel, "all": p.get("all")})
        return False
    await pg.wait_for_timeout(350)
    p = await pg.evaluate(PICK_JS, [sel, frac, False])
    how = "mouse"
    if not (0 <= p["y"] <= p["vh"]):
        diag = await pg.evaluate("""() => ({se: document.scrollingElement.scrollTop, sh: document.scrollingElement.scrollHeight, ih: innerHeight,
            html: getComputedStyle(document.documentElement).overflow, body: getComputedStyle(document.body).overflow, bodyPos: getComputedStyle(document.body).position, bodyInline: document.body.getAttribute('style')})""")
        print("!! %s: target off-screen y=%s -> JS click fallback; scroll diag %s" % (name, p["y"], diag))
        p["diag"] = diag
        sel1, txt = (sel.split("@@") + [None])[:2]
        await pg.evaluate("""([sel, txt]) => { const els = [...document.querySelectorAll(sel)].filter(e => !txt || (e.innerText || '').replace(/\s+/g, ' ').trim() === txt).filter(e => e.getBoundingClientRect().width > 2); els[0].click(); }""", [sel1, txt])
        how = "js"
    else:
        await pg.mouse.click(p["x"], p["y"])
    p["how"] = how
    LOG.append({"step": name + "_click", "pick": p})
    await pg.wait_for_timeout(wait)
    return True


async def gshot(pg, tag):
    await pg.evaluate("() => { const m = document.querySelector('.liquid-pdp__gallery-main'); if (m) { m.scrollIntoView({block: 'start', behavior: 'instant'}); } }")
    await pg.wait_for_timeout(500)
    r = await pg.evaluate("() => { const m = document.querySelector('.liquid-pdp__gallery-main'); const r = m.getBoundingClientRect(); return {x: r.x, y: r.y, w: r.width, h: r.height}; }")
    y0 = max(0, r["y"] - 2)
    path = os.path.join(H.SHOTS, "gallery", "%s_%s_%s.png" % (TAG, VP, tag))
    await pg.screenshot(path=path, clip={"x": 0, "y": y0, "width": pg.viewport_size["width"], "height": max(40, min(r["h"] + 6, pg.viewport_size["height"] - y0))})
    return path


async def snap(pg, tag, note="", shot=True, sel=None, full=False):
    await pg.wait_for_timeout(300)
    g = await gal(pg, sel)
    entry = {"step": tag, "note": note, "gallery": g}
    LOG.append(entry)
    print("\n### %s  %s" % (tag, note))
    print(brief(g))
    if shot and "error" not in g:
        try:
            entry["shot"] = await (H.page_shot(pg, "gallery/%s_%s_%s" % (TAG, VP, tag)) if full else gshot(pg, tag))
        except Exception as e:
            entry["shotErr"] = str(e)
    return g


async def main(handle, vp, mode):
    global VP
    VP = vp
    async with H.session() as s:
        pg = await gopen(s, TC + handle + "?variant=41191650525256", vp)
        await pg.evaluate(NOSMOOTH)
        await snap(pg, "s00_load", "first load", full=True)
        T = "product-colors label:has(input[name*='curated-pack-selector'][value='%s'])"
        C = ".liquid-pdp__product-colors-button-wrapper:has(input[value='%s']) [data-tcp-edit]"
        P = "product-pack-selector label:has(input[data-size='%s'])"
        L = "product-style label:has(input[name='product-style-alternative_length_family'])"
        G = "() => [...document.querySelectorAll('product-gallery')].find(el => !el.closest('t-custom-pack'))"

        if mode in ("all", "tiles"):
            more = await pg.evaluate("() => [...document.querySelectorAll('.curated-packs-show-more-button--tile, [class*=show-more]')].map(b => ({cls: b.className, text: b.innerText.trim(), aria: b.getAttribute('aria-expanded'), vis: b.getBoundingClientRect().width > 2}))")
            LOG.append({"step": "more_buttons", "more": more})
            print("more:", more)
            await clickv(pg, "expand", ".curated-packs-show-more-button--tile", 0.5, 800)
            vis = await pg.evaluate("() => [...document.querySelectorAll(\"product-colors label:has(input[name*='curated-pack-selector'])\")].filter(e => e.getBoundingClientRect().width > 2).length")
            print("visible tiles after expand:", vis)
            LOG.append({"step": "visible_after_expand", "n": vis})
            await snap(pg, "t00_expanded", "tiles expanded", full=True)
            if vp == "d":
                await pg.evaluate(G + ".swiper.slideToLoop(4, 0)" if False else "() => [...document.querySelectorAll('product-gallery')].find(el => !el.closest('t-custom-pack')).swiper.slideToLoop(4, 0)")
            await clickv(pg, "tile_seasonal", T % "seasonal-classic-crews-neck-6-pack", 0.3)
            await snap(pg, "t01_seasonal", "Seasonal tile")
            await clickv(pg, "tile_allblack", T % "all-black-6-pack", 0.3)
            await snap(pg, "t02_allblack", "All Black tile (no own video -> family video via video_data)")
            await pg.evaluate("() => [...document.querySelectorAll('product-gallery')].find(el => !el.closest('t-custom-pack')).swiper.slideToLoop(4, 0)")
            await pg.wait_for_timeout(400)
            await clickv(pg, "retap", T % "all-black-6-pack", 0.3, 1500)
            await snap(pg, "t03_retap", "at real 4, re-tapped selected All Black tile")
            await clickv(pg, "tile_allwhite", T % "all-white-classic-crews-6-pack", 0.3)
            await snap(pg, "t04_allwhite", "All White tile (own carousel video)")
            await clickv(pg, "tile_flash", T % "tc-short-sleeve-classic-crew-neck-6-pack", 0.3)
            await snap(pg, "t05_flash", "Flash Deal tile")
            await clickv(pg, "size_M", "variant-selects label:has(input[value='M'])", 0.5, 2000)
            await snap(pg, "t06_sizeM", "size M on Flash Deal pack")

        if mode in ("all", "bundle"):
            await clickv(pg, "expand", ".curated-packs-show-more-button--tile", 0.5, 800)
            await clickv(pg, "customize_black", C % "all-black-6-pack", 0.5, 3500)
            await snap(pg, "b02_customize_black", "Customize All Black (1 colour)")
            LOG.append({"step": "b02_slots", "slots": await pg.evaluate("() => [...document.querySelectorAll('t-custom-pack [data-slot-filled], t-custom-pack [data-slot-empty]')].map(b => ({cls: b.className, img: b.querySelector('img') ? b.querySelector('img').src : null, text: b.innerText.replace(/\s+/g, ' ').trim()}))")})
            await clickv(pg, "customize_bw", C % "black-white-classic-crew-neck-6-pack", 0.5, 3500)
            await snap(pg, "b01_customize_bw", "Customize Black & White (2 colours)")
            await clickv(pg, "customize_staple", C % "the-staple-6-pack", 0.5, 3500)
            await snap(pg, "b03_customize_staple", "Customize Top Seller (6 colours)")
            await clickv(pg, "open_slot", "t-custom-pack [data-slot-filled][data-slot-index='1']", 0.5, 2500)
            await snap(pg, "b04_popup_open", "popup on slot 2 (Carbon)", shot=False, sel="t-custom-pack product-gallery")
            await H.page_shot(pg, "gallery/%s_%s_b04_popup" % (TAG, vp))
            btn = await pg.evaluate("() => { const b = document.querySelector('t-custom-pack [data-fs-confirm]'); return b ? {type: b.getAttribute('type'), form: !!b.closest('form'), text: b.innerText.trim()} : null; }")
            LOG.append({"step": "confirm_btn", "btn": btn})
            await clickv(pg, "popup_white", "t-custom-pack label:has(input[value='white-crew-neck-tee'])", 0.5, 2000)
            await snap(pg, "b05_popup_white", "popup: White swatch", shot=False, sel="t-custom-pack product-gallery")
            await H.page_shot(pg, "gallery/%s_%s_b05_popup_white" % (TAG, vp))
            if btn and btn.get("type") == "button" and not btn.get("form"):
                await clickv(pg, "popup_size", "t-custom-pack variant-selects label:has(input[value='M'])", 0.5, 800)
                LOG.append({"step": "confirm_text", "text": await pg.evaluate("() => document.querySelector('t-custom-pack [data-fs-confirm]').innerText.trim()")})
                await clickv(pg, "popup_update", "t-custom-pack [data-fs-confirm]", 0.5, 2500)
            open_ = await pg.evaluate("() => document.querySelector('t-custom-pack [data-fs-overlay]') && document.querySelector('t-custom-pack [data-fs-overlay]').dataset.open")
            if open_ == "true":
                await pg.keyboard.press("Escape")
                await pg.wait_for_timeout(600)
            await snap(pg, "b06_after_update", "slot 2 Carbon -> White M (bundle Black, White, Navy, MG, HG, White)")
            await clickv(pg, "open_slot0", "t-custom-pack [data-slot-filled][data-slot-index='0']", 0.5, 2500)
            await snap(pg, "b07_popup_black", "popup on slot 1 (Black, has own video)", shot=False, sel="t-custom-pack product-gallery")
            await pg.keyboard.press("Escape")
            await pg.wait_for_timeout(600)
            await clickv(pg, "byo", "product-colors [data-tcp-byo]", 0.4, 3000)
            await snap(pg, "b08_custompack", "Custom Pack tile (empty)")
            await clickv(pg, "open_empty", "t-custom-pack [data-slot-empty][data-slot-index='0']", 0.5, 2500)
            await snap(pg, "b09_popup_add", "popup on empty slot 1 (add mode)", shot=False, sel="t-custom-pack product-gallery")
            await H.page_shot(pg, "gallery/%s_%s_b09_popup_add" % (TAG, vp))
            await pg.keyboard.press("Escape")
            await pg.wait_for_timeout(600)
            await clickv(pg, "tier3_bundle", P % "3", 0.5, 5500)
            await snap(pg, "b10_tier3_in_bundle", "tier 3 while Custom Pack (bundle) is open")

        if mode in ("all", "style"):
            await clickv(pg, "tall", L + "@@Tall", 0.5, 6000)
            await snap(pg, "y01_tall", "Length -> Tall")
            LOG.append({"step": "y01_page", "page": await pg.evaluate(PAGE_JS)})
            await clickv(pg, "regular", L + "@@Regular", 0.5, 6000)
            await snap(pg, "y02_regular", "Length -> Regular")
            await clickv(pg, "curved", "product-style label:has(input[name='product-style'])@@Curved", 0.5, 6000)
            await snap(pg, "y03_curved", "Hem -> Curved")
            LOG.append({"step": "y03_page", "page": await pg.evaluate(PAGE_JS)})
            await clickv(pg, "straight", "product-style label:has(input[name='product-style'])@@Straight", 0.5, 6000)
            await snap(pg, "y04_straight", "Hem -> Straight")
            await clickv(pg, "short", L + "@@Short", 0.5, 6000)
            await snap(pg, "y05_short", "Length -> Short")
            LOG.append({"step": "y05_page", "page": await pg.evaluate(PAGE_JS)})
            await clickv(pg, "tierS", P % "Single", 0.5, 6000)
            await snap(pg, "y06_singles", "tier -> Singles")
            await clickv(pg, "tier6", P % "6", 0.5, 6000)
            await snap(pg, "y07_tier6_from_singles", "Singles -> 6-Pack")
            LOG.append({"step": "ctx_video", "video_data": await pg.evaluate("() => { const el = document.querySelector('.js-pdp-product-context-json'); return el ? JSON.parse(el.textContent).video_data : null; }")})
        save(LOG, "%s_%s_%s_%s" % (TAG, handle, vp, mode))


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "all"))
