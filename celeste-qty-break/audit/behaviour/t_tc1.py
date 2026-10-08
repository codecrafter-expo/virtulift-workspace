"""TC behaviour run on the Singles page: disabled-click feedback, swatch More/Less, size -> URL, colour swap
keeps size, quantity select vs price row, Singles -> 3-Pack -> Singles (what persists). One page load.
Never adds to cart.   usage: python t_tc1.py m|d"""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bt
from bt import H

VP = sys.argv[1] if len(sys.argv) > 1 else "m"


async def main():
    L = bt.Log("tc1", VP, bt.TC_SNAP, bt.TC_TAG)
    async with H.session() as s:
        pg = await bt.open_page(s, "tc1", VP)
        L.attach(pg)
        try:
            await run(pg, L)
        finally:
            L.dump("tc1_%s" % VP)
            print("steps", len(L.steps), "console", len(L.console), "pageerrors", len(L.errors))


async def run(pg, L):
    C = lambda n, **k: bt.click(pg, L, n, **k)
    snap = lambda label, extra=None: L.snap(pg, label, extra)
    await snap("00 load")
    await L.tag(pg)
    await pg.evaluate("""() => { const pi = document.querySelector('product-info'); const v = [...pi.querySelectorAll('variant-selects')].find(v => !v.closest('t-custom-pack')); v.setAttribute('data-audit-vs', '1'); }""")
    await pg.evaluate(bt.WATCH_CLASS, "[data-audit-vs]")
    r = await C("atc", wait=1200, force=True)
    await snap("01 click disabled 'Select A Size'", {"click": r, "yAtClick": L.last_y, "vsMutations": await pg.evaluate("() => window.__auditMut")})
    await bt.shot(pg, "[data-audit-vs]", "behaviour/tc1_size_picker_%s" % VP)
    r = await C("sw-more", wait=400)
    await snap("02 swatch 'More'", {"click": r})
    r = await C("sw-more", wait=400)
    await snap("03 swatch 'Less'", {"click": r})
    r = await C("main-size-L", wait=600)
    await bt.tc_settle(pg)
    await snap("04 size L", {"click": r})
    r = await C("sw-3", wait=600)
    await bt.tc_settle(pg, 1800)
    await snap("05 colour swatch #4 (product swap)", {"click": r})
    # quantity select vs price
    await L.tag(pg)
    try:
        sel = pg.locator("product-info pdp-quantity-selector select").first
        await sel.select_option("2")
        await pg.wait_for_timeout(700)
        r = "ok"
    except Exception as e:
        r = str(e).splitlines()[0][:120]
    await snap("06 quantity 2", {"r": r})
    r = await C("tier-3", wait=600)
    await bt.tc_settle(pg, 2000)
    await snap("07 tier 3-Pack (from a non-default single, size L, qty 2)", {"click": r})
    r = await C("tier-Single", wait=600)
    await bt.tc_settle(pg, 2000)
    await snap("08 back to Singles", {"click": r})
    # history / back: does the widget add entries?
    await snap("09 history check", {"hist": await pg.evaluate("() => history.length"), "state": await pg.evaluate("() => JSON.stringify(history.state)")})


asyncio.run(main())
