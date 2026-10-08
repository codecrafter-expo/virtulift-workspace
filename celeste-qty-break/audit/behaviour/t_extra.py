"""Extra rows on one TC page (tc3) and one Celeste page (us): Size Guide over the popup + Escape, sticky bar
with an unfinished bundle, expand state across a tier change, CTA bounce re-trigger, and crops of the buy
button / main size picker for the composites. TC never adds (guarded); Celeste /cart/add is aborted here.
usage: python t_extra.py tc3|us m|d"""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bt
from bt import H

SITE = sys.argv[1] if len(sys.argv) > 1 else "tc3"
VP = sys.argv[2] if len(sys.argv) > 2 else "m"
TC = SITE.startswith("tc")

STACK_JS = r"""() => { const x = innerWidth / 2, y = innerHeight / 2; const el = document.elementFromPoint(x, y);
  const chart = document.querySelector('size-chart-modal.is-open, size-chart-modal-tiles.is-open, [id^="pdp-size-chart-modal"]');
  const cs = chart ? getComputedStyle(chart) : null;
  const pop = document.querySelector('.clx-pk-sheet[data-open="true"], [data-fs-overlay][data-open="true"]');
  return {atCentre: el ? (el.closest('size-chart-modal, size-chart-modal-tiles, [id^="pdp-size-chart-modal"]') ? 'SIZE CHART' : (el.closest('.clx-pk-sheet, [data-fs-overlay]') ? 'PACK POPUP' : el.tagName + '.' + String(el.className).slice(0, 40))) : null,
          chartOpen: chart ? (chart.classList.contains('is-open') || (cs.display !== 'none' && cs.visibility !== 'hidden' && cs.opacity !== '0')) : false,
          chartZ: cs ? cs.zIndex : null, popupOpen: !!pop, popupZ: pop ? getComputedStyle(pop).zIndex : null,
          active: document.activeElement ? document.activeElement.tagName + '.' + String(document.activeElement.className).slice(0, 40) : null}; }"""

STICKY_JS = r"""(tc) => { const b = tc ? document.querySelector('sticky-add-to-cart') : document.querySelector('[id^="pp-sticky-atc-btn-"]');
  if (!b) return null; const host = tc ? b : (b.closest('[class*="sticky"]') || b); const r = b.getBoundingClientRect(); const cs = getComputedStyle(host);
  return {visible: r.height > 0 && r.bottom > 0 && r.top < innerHeight && cs.display !== 'none' && cs.visibility !== 'hidden' && !host.classList.contains('hidden'), text: (b.innerText || '').trim().slice(0, 40), top: Math.round(r.top)}; }"""


async def main():
    L = bt.Log(SITE + "_extra", VP, bt.TC_SNAP if TC else bt.CL_SNAP, bt.TC_TAG if TC else bt.CL_TAG)
    async with H.session() as s:
        pg = await bt.open_page(s, SITE, VP)
        if not TC:
            async def _abort(route):
                await route.abort()
            await pg.context.route("**/cart/add**", _abort)
        L.attach(pg)
        try:
            await (run_tc(pg, L) if TC else run_cl(pg, L))
        finally:
            L.dump("%s_extra_%s" % (SITE, VP))
            print("steps", len(L.steps), "console", len(L.console), "pageerrors", len(L.errors))


async def run_tc(pg, L):
    C = lambda n, **k: bt.click(pg, L, n, **k)
    snap = lambda label, extra=None: L.snap(pg, label, extra)
    await L.tag(pg)
    await bt.shot(pg, ".liquid-pdp__builder-button-wrapper", "behaviour/tc3_buy_nosize_%s" % VP)
    # expand state across a preset-mode tier change
    await C("colors-toggle", wait=300)
    await C("plus", wait=300)
    await snap("01 3-Pack: colours + tiles expanded")
    await C("tier-6", wait=600); await bt.tc_settle(pg, 1500)
    await snap("02 tier 6 (preset mode)")
    await C("tier-3", wait=600); await bt.tc_settle(pg, 1500)
    await snap("03 back to 3")
    # 'Mixed Sizes' crop
    await C("main-size-M", wait=500); await bt.tc_settle(pg)
    await C("edit-1", wait=1500)
    await C("slot-1", wait=800)
    await C("modal-size-L", wait=300)
    await C("confirm", wait=1000)
    await pg.evaluate("""() => { const pi = document.querySelector('product-info'); const v = [...pi.querySelectorAll('variant-selects')].find(v => !v.closest('t-custom-pack')); v.setAttribute('data-audit-vs', '1'); }""")
    await snap("04 slots M,L,M")
    await bt.shot(pg, "[data-audit-vs]", "behaviour/tc3_mainsize_mixed_%s" % VP)
    # CTA bounce re-trigger: scroll the CTA out and back in
    await pg.evaluate("() => window.scrollTo(0, 0)"); await pg.wait_for_timeout(700)
    a = await pg.evaluate("() => document.querySelector('[data-tcp-header-cta]').classList.contains('is-visible')")
    await L.tag(pg); await pg.evaluate(bt.CENTER_JS, "cta"); await pg.wait_for_timeout(700)
    b = await pg.evaluate("() => document.querySelector('[data-tcp-header-cta]').classList.contains('is-visible')")
    await snap("05 CTA out of view / back in", {"outOfView": a, "backInView": b})
    # Size Guide over the popup
    await C("slot-0", wait=800)
    await L.tag(pg)
    r = await C("modal-guide", wait=900) if await pg.locator('[data-audit="modal-guide"]').count() else "n/a"
    if r in ("n/a", "missing"):
        try:
            await pg.locator("t-custom-pack [data-fs-overlay] open-size-chart").first.click(timeout=4000)
            r = "ok (open-size-chart)"
        except Exception as e:
            r = "fail: " + str(e).splitlines()[0][:100]
        await pg.wait_for_timeout(900)
    await snap("06 Size Guide inside the popup", {"click": r, "stack": await pg.evaluate(STACK_JS)})
    await bt.page_shot(pg, "behaviour/tc3_sizeguide_over_popup_%s" % VP)
    await pg.keyboard.press("Escape"); await pg.wait_for_timeout(800)
    await snap("07 Escape once", {"stack": await pg.evaluate(STACK_JS)})
    await pg.keyboard.press("Escape"); await pg.wait_for_timeout(600)
    # sticky with an unfinished bundle (TC's submit is disabled here, so the sticky cannot add)
    await C("byo", wait=1500)
    dis = await pg.evaluate("() => document.querySelector('product-info product-form form button[type=submit]').disabled")
    await pg.evaluate("() => window.scrollTo(0, document.body.scrollHeight * 0.45)"); await pg.wait_for_timeout(1200)
    st = await pg.evaluate(STICKY_JS, True)
    y0 = await pg.evaluate("() => Math.round(scrollY)")
    r = "skipped"
    if dis and st and st["visible"]:
        try:
            await pg.locator("sticky-add-to-cart button").click(timeout=4000)
            r = "ok"
        except Exception as e:
            r = "fail: " + str(e).splitlines()[0][:100]
        await pg.wait_for_timeout(1500)
    await snap("08 sticky ATC click with an empty Custom Pack", {"submitDisabled": dis, "sticky": st, "yBefore": y0, "click": r,
                                                               "headerTop": await pg.evaluate("() => { const h = document.querySelector('.liquid-pdp__header'); return h ? Math.round(h.getBoundingClientRect().top) : null; }")})


async def run_cl(pg, L):
    C = lambda n, **k: bt.click(pg, L, n, **k)
    snap = lambda label, extra=None: L.snap(pg, label, extra)
    await L.tag(pg)
    await bt.shot(pg, ".clx-pk__buy", "behaviour/us_buy_nosize_%s" % VP)
    # singles 'More' across tiers
    await C("sw-more", wait=300)
    await snap("00 Singles swatches 'Less' (expanded)")
    await C("tier-3", wait=500)
    await C("colors-toggle", wait=300)
    await C("plus", wait=300)
    await snap("01 3-Pack: colours + tiles expanded")
    await C("tier-6", wait=500)
    await snap("02 tier 6 (preset mode)")
    await C("tier-3", wait=500)
    await snap("03 back to 3")
    await C("tier-Single", wait=500)
    await snap("03b back to Singles - swatch More state")
    await C("tier-3", wait=500)
    # main picker after a mixed bundle
    await C("main-opt-3-M", wait=700)
    await C("edit-0", wait=900)
    await C("slot-1", wait=700)
    await C("modal-size-L", wait=300)
    await C("confirm", wait=700)
    await snap("04 slots M,L,M")
    await bt.shot(pg, ".pdp-size-option-block", "behaviour/us_mainsize_mixed_%s" % VP)
    # CTA bounce re-trigger
    await pg.evaluate("() => window.scrollTo(0, 0)"); await pg.wait_for_timeout(700)
    a = await pg.evaluate("() => document.querySelector('[data-pk-cta]').classList.contains('is-visible')")
    await L.tag(pg); await pg.evaluate(bt.CENTER_JS, "cta"); await pg.wait_for_timeout(700)
    b = await pg.evaluate("() => document.querySelector('[data-pk-cta]').classList.contains('is-visible')")
    await snap("05 CTA out of view / back in", {"outOfView": a, "backInView": b})
    # Size Guide over the popup
    await C("slot-0", wait=700)
    r = await C("guide", wait=900, center=False)
    await snap("06 Size Guide inside the popup", {"click": r, "stack": await pg.evaluate(STACK_JS)})
    await bt.page_shot(pg, "behaviour/us_sizeguide_over_popup_%s" % VP)
    await pg.keyboard.press("Escape"); await pg.wait_for_timeout(800)
    await snap("07 Escape once", {"stack": await pg.evaluate(STACK_JS)})
    await pg.keyboard.press("Escape"); await pg.wait_for_timeout(600)
    # sticky with an unfinished bundle
    await C("byo", wait=800)
    await pg.evaluate("() => window.scrollTo(0, document.body.scrollHeight * 0.45)"); await pg.wait_for_timeout(1200)
    st = await pg.evaluate(STICKY_JS, False)
    y0 = await pg.evaluate("() => Math.round(scrollY)")
    r = "skipped"
    if st and st["visible"]:
        try:
            await pg.locator('[id^="pp-sticky-atc-btn-"]').first.click(timeout=4000)
            r = "ok"
        except Exception as e:
            r = "fail: " + str(e).splitlines()[0][:100]
        await pg.wait_for_timeout(1500)
    await snap("08 sticky ATC click with an empty Custom Pack", {"sticky": st, "yBefore": y0, "click": r,
                                                               "widgetTop": await pg.evaluate("() => Math.round(document.querySelector('.clx-pk').getBoundingClientRect().top)")})


asyncio.run(main())
