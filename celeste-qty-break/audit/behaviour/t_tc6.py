"""TC behaviour run on the 6-Pack page: Customize with NO size (sizeless slots), sizeless-slot edit, main size
over manual sizes, 6->3->6 trimming, popup 'More' swatches, keyboard on tiles / Customize / slots / popup
swatches, Singles from a bundle. One page load. Never adds to cart.   usage: python t_tc6.py m|d"""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bt
from bt import H

VP = sys.argv[1] if len(sys.argv) > 1 else "m"


async def main():
    L = bt.Log("tc6", VP, bt.TC_SNAP, bt.TC_TAG)
    async with H.session() as s:
        pg = await bt.open_page(s, "tc6", VP)
        L.attach(pg)
        try:
            await run(pg, L)
        finally:
            L.dump("tc6_%s" % VP)
            print("steps", len(L.steps), "console", len(L.console), "pageerrors", len(L.errors))


async def run(pg, L):
    C = lambda n, **k: bt.click(pg, L, n, **k)
    snap = lambda label, extra=None: L.snap(pg, label, extra)
    await snap("00 load (no size)")
    # 01 Customize with no size
    r = await C("edit-0", wait=1500)
    await snap("01 Customize tile 1 with NO size", {"click": r, "yAtClick": L.last_y})
    await L.tag(pg); await bt.shot(pg, '[data-audit="bundle"]', "behaviour/tc6_customize_nosize_%s" % VP)
    # 02 edit a sizeless slot
    r = await C("slot-0", wait=800)
    await snap("02 click sizeless filled slot 1", {"click": r})
    r = await C("modal-size-L", wait=300)
    await snap("03 popup size L", {"click": r})
    r = await C("confirm", wait=1000)
    await snap("04 confirm -> slot 1 = L, others sizeless", {"click": r})
    await L.tag(pg); await bt.shot(pg, '[data-audit="bundle"]', "behaviour/tc6_partial_sizes_%s" % VP)
    # 05 main size M overrides everything
    r = await C("main-size-M", wait=600)
    await bt.tc_settle(pg)
    await snap("05 main size M", {"click": r})
    # 06 6 -> 3 trims, 3 -> 6 restores empties
    r = await C("tier-3", wait=600)
    await bt.tc_settle(pg, 1500)
    await snap("06 tier 3 while bundle open (6 filled)", {"click": r})
    r = await C("tier-6", wait=600)
    await bt.tc_settle(pg, 1500)
    await snap("07 tier 6 again", {"click": r})
    # 08 add into the empties; popup 'More' swatches
    r = await C("slot-4", wait=800)
    await snap("08 click empty slot 5 (add) - preselected size/colour?", {"click": r})
    r = await C("modal-sw-more", wait=400)
    await snap("09 popup 'More' swatches", {"click": r, "moreText": await pg.evaluate("() => { const b = document.querySelector('t-custom-pack .js-hidden-swatches-toggle'); return b ? b.innerText.trim() + '|' + b.getAttribute('aria-expanded') : null; }")})
    r = await C("modal-sw-12", wait=500)
    await snap("10 popup colour #13", {"click": r})
    # keyboard inside the popup: arrows on the swatch radio group, then Enter on confirm
    await pg.evaluate("() => { const i = document.querySelector('t-custom-pack .liquid-pdp__product-color-swatch input:checked'); i && i.focus(); }")
    await pg.keyboard.press("ArrowRight")
    await pg.wait_for_timeout(400)
    await snap("11 ArrowRight on the popup swatch radio")
    await pg.evaluate("() => { const b = document.querySelector('t-custom-pack [data-fs-confirm]'); b && b.focus(); }")
    await pg.keyboard.press("Enter")
    await pg.wait_for_timeout(1000)
    await snap("12 Enter on confirm")
    # 13 keyboard on a slot: focus + Enter opens, Escape closes, focus returns?
    await L.tag(pg)
    await pg.evaluate("() => { const b = document.querySelector('[data-audit=\"slot-1\"]'); b && b.focus(); }")
    await pg.keyboard.press("Enter")
    await pg.wait_for_timeout(800)
    await snap("13 Enter on focused slot 2")
    await pg.keyboard.press("Escape")
    await pg.wait_for_timeout(700)
    await snap("14 Escape")
    # 15 keyboard on Customize: focus + Enter
    await L.tag(pg)
    await pg.evaluate("() => { const b = document.querySelector('[data-audit=\"edit-1\"]'); b && b.focus(); }")
    await pg.keyboard.press("Enter")
    await pg.wait_for_timeout(1500)
    await snap("15 Enter on focused Customize (tile 2)")
    # 16 Singles from a bundle
    r = await C("tier-Single", wait=600)
    await bt.tc_settle(pg, 2000)
    await snap("16 tier Singles while bundle open", {"click": r})
    r = await C("tier-6", wait=600)
    await bt.tc_settle(pg, 2000)
    await snap("17 tier 6 from Singles", {"click": r})
    # 18 keyboard on tiles: focus the checked pack radio, ArrowRight
    await pg.evaluate("() => { const i = document.querySelector('product-colors input[name*=\"curated-pack-selector\"]:checked'); i && i.focus(); }")
    await pg.keyboard.press("ArrowRight")
    await bt.tc_settle(pg, 2000)
    await snap("18 ArrowRight on the focused tile radio")
    # 19 Space on Custom Pack button
    await L.tag(pg)
    await pg.evaluate("() => { const b = document.querySelector('[data-audit=\"byo\"]'); b && b.focus(); }")
    await pg.keyboard.press("Space")
    await pg.wait_for_timeout(1500)
    await snap("19 Space on focused Custom Pack")


asyncio.run(main())
