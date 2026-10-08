"""TC behaviour run on the 3-Pack page (tier swaps, Customize, Custom Pack, popup, size propagation, CTA,
expanders, keyboard, rapid clicks, Apply Code). One page load per viewport. Never adds to cart:
bt.guard_tc aborts /cart/add and answers /discount/ locally.   usage: python t_tc3.py m|d"""
import asyncio, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bt
from bt import H

VP = sys.argv[1] if len(sys.argv) > 1 else "m"
SHOTS = "behaviour"


async def main():
    L = bt.Log("tc3", VP, bt.TC_SNAP, bt.TC_TAG)
    async with H.session() as s:
        pg = await bt.open_page(s, "tc3", VP)
        L.attach(pg)
        try:
            await run(pg, L)
        finally:
            L.dump("tc3_%s" % VP)
            print("steps", len(L.steps), "console", len(L.console), "pageerrors", len(L.errors))


async def run(pg, L):
    C = lambda n, **k: bt.click(pg, L, n, **k)
    snap = lambda label, extra=None: L.snap(pg, label, extra)
    await snap("00 load")

    # 01 disabled button click with no size: does TC point at the size picker?
    await L.tag(pg)
    await pg.evaluate("""() => { const pi = document.querySelector('product-info'); const v = [...pi.querySelectorAll('variant-selects')].find(v => !v.closest('t-custom-pack')); v.setAttribute('data-audit-vs', '1'); }""")
    await pg.evaluate(bt.WATCH_CLASS, "[data-audit-vs]")
    r = await C("atc", wait=1200, force=True)
    await snap("01 click disabled ATC (no size)", {"click": r, "yAtClick": L.last_y, "vsMutations": await pg.evaluate("() => window.__auditMut")})
    # 02 colour list toggle
    r = await C("colors-toggle", wait=300)
    await snap("02 click '+1 More'", {"click": r})
    r = await C("colors-toggle", wait=300)
    await snap("03 click 'Hide'", {"click": r})
    r = await C("colors-toggle", wait=300)
    await snap("03b '+1 More' again (left open)", {"click": r})
    # 04 '+' show more packs
    r = await C("plus", wait=400)
    await snap("04 click '+'", {"click": r})
    # 06 main size M
    r = await C("main-size-M", wait=500)
    await bt.tc_settle(pg)
    await snap("06 main size M", {"click": r})
    # 07 Customize on the 2nd tile (All White = 3x White)
    r = await C("edit-1", wait=1500)
    await snap("07 Customize tile 2 (3x White)", {"click": r, "yAtClick": L.last_y, "vh": await pg.evaluate("() => innerHeight"),
                                                  "ctaAnim": await bt.anim(pg, "[data-tcp-header-cta]"),
                                                  "slotAnim": await bt.anim(pg, ".t-custom-pack__slot")})
    await L.tag(pg); await bt.shot(pg, '[data-audit="bundle"]', "%s/tc3_customize_%s" % (SHOTS, VP))
    # 08 filled slot 2 -> popup edit
    r = await C("slot-1", wait=800)
    await snap("08 click filled slot 2 (edit)", {"click": r, "yAtClick": L.last_y,
                                                 "overlayAnim": await bt.anim(pg, "[data-fs-overlay]"),
                                                 "sheetAnim": await bt.anim(pg, ".t-custom-pack__fs-sheet")})
    await bt.page_shot(pg, "%s/tc3_popup_edit_%s" % (SHOTS, VP))
    tabs = await bt.tab_walk(pg, 9)
    await snap("09 Tab x9 inside open popup", {"tabs": tabs})
    # back into the popup for the next steps
    await pg.evaluate("() => { const x = document.querySelector('t-custom-pack [data-fs-close]'); x && x.focus(); }")
    # 10 size L in popup, confirm
    r = await C("modal-size-L", wait=300)
    await snap("10 popup size L", {"click": r})
    r = await C("confirm", wait=1000)
    await snap("11 confirm (Update)", {"click": r})
    await L.tag(pg); await bt.shot(pg, '[data-audit="bundle"]', "%s/tc3_mixed_%s" % (SHOTS, VP))
    # 11b Customize another tile while the bundle (M, L, M) is open: are per-slot sizes kept?
    r = await C("edit-0", wait=1500)
    await snap("11b Customize tile 1 while bundle open (slots were M,L,M)", {"click": r})
    # 12 main size S -> applyMainSizeToAllSlots
    r = await C("main-size-S", wait=500)
    await bt.tc_settle(pg)
    await snap("12 main size S (after a manual L)", {"click": r})
    # 13 header CTA -> shake
    r = await C("cta", wait=40)
    await snap("13 click 'tap to customize'", {"click": r, "gridAnim": await bt.anim(pg, "[data-slots-grid]")})
    await pg.wait_for_timeout(600)
    # 14 close paths
    for how in ("escape", "backdrop", "x"):
        r = await C("slot-0", wait=800)
        await snap("14 open slot 1 to close via %s" % how, {"click": r, "yAtClick": L.last_y})
        if how == "escape":
            await pg.keyboard.press("Escape")
        elif how == "backdrop":
            await pg.mouse.click(8, 60)
        else:
            await C("close", wait=10, center=False)
        await pg.wait_for_timeout(800)
        await snap("15 closed via %s" % how)
    # 16 tier 6 while in bundle
    r = await C("tier-6", wait=600)
    await bt.tc_settle(pg, 1500)
    await snap("16 tier 6-Pack while bundle open (3 filled)", {"click": r})
    await L.tag(pg); await bt.shot(pg, '[data-audit="bundle"]', "%s/tc6_from3_%s" % (SHOTS, VP))
    r = await C("tier-3", wait=600)
    await bt.tc_settle(pg, 1500)
    await snap("17 back to 3-Pack (bundle open)", {"click": r})
    # 18 another tile while in bundle
    r = await C("tile-2", wait=600)
    await bt.tc_settle(pg, 1500)
    await snap("18 click tile 3 while bundle open", {"click": r})
    # 19 Custom Pack (empty)
    r = await C("byo", wait=1500)
    await snap("19 Custom Pack tile", {"click": r, "yAtClick": L.last_y})
    await L.tag(pg); await bt.shot(pg, '[data-audit="bundle"]', "%s/tc3_custompack_%s" % (SHOTS, VP))
    await pg.evaluate("""() => { const pi = document.querySelector('product-info'); const v = [...pi.querySelectorAll('variant-selects')].find(v => !v.closest('t-custom-pack')); v.setAttribute('data-audit-vs', '1'); }""")
    await pg.evaluate(bt.WATCH_CLASS, "[data-audit-vs]")
    r = await C("atc", wait=1200, force=True)
    await snap("20 click disabled 'Choose Shirt Sizes'", {"click": r, "vsMutations": await pg.evaluate("() => window.__auditMut")})
    # 21 empty slot -> add, pick another colour, confirm
    r = await C("slot-2", wait=800)
    await snap("21 click empty slot 3 (add)", {"click": r})
    r = await C("modal-sw-3", wait=600)
    await snap("22 popup colour #4", {"click": r})
    r = await C("confirm", wait=1000)
    await snap("23 confirm (Add to Bundle) - which slot, auto-advance?", {"click": r})
    # 24 double-click confirm
    r = await C("slot-1", wait=800)
    await L.tag(pg)
    try:
        await pg.locator('[data-audit="confirm"]').dblclick(timeout=4000)
        r2 = "ok"
    except Exception as e:
        r2 = str(e).splitlines()[0][:120]
    await pg.wait_for_timeout(1000)
    await snap("24 double-click confirm", {"click": r, "dbl": r2})
    # 25 rapid tier clicks 6 -> 3
    await L.tag(pg)
    await pg.evaluate(bt.CENTER_JS, "tier-6")
    await pg.wait_for_timeout(300)
    try:
        await pg.locator('[data-audit="tier-6"]').click(timeout=4000)
        await pg.locator('[data-audit="tier-3"]').click(timeout=4000, force=True)
        r = "ok"
    except Exception as e:
        r = str(e).splitlines()[0][:120]
    await bt.tc_settle(pg, 2500)
    await snap("25 rapid tier 6 then 3", {"click": r})
    # 26 keyboard on tiers
    await pg.evaluate("() => document.querySelector('product-pack-selector input:checked').focus()")
    await pg.keyboard.press("ArrowLeft")
    await bt.tc_settle(pg, 2000)
    await snap("26 ArrowLeft on focused 3-Pack radio")
    await pg.evaluate("() => { const i = document.querySelector('product-pack-selector input:checked'); i && i.focus(); }")
    tabs = await bt.tab_walk(pg, 14)
    await snap("27 Tab x14 from the tier radio", {"tabs": tabs})
    # 28 Apply Code (TC's /discount/ answered locally)
    r = await C("code", wait=60)
    await snap("28 Apply Code (immediately)", {"click": r})
    await pg.wait_for_timeout(1500)
    await snap("29 Apply Code (+1.5s)", {"ls": await pg.evaluate("() => { try { return localStorage.getItem('manual-discount-code:FALLSALE'); } catch (e) { return 'err'; } }")})


asyncio.run(main())
