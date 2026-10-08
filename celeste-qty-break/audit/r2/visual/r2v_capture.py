"""Round-2 visual capture. ONE page load per (site, viewport); walks every state, measures, shoots.

    python r2v_capture.py tc3 m        # TC: tc1 = Singles, tc3 = 3-Pack, tc6 = 6-Pack (one tier per page)
    python r2v_capture.py us d         # Celeste: tiers switched in-page (Singles, 3, 6)

Read-only. /cart/add* and checkout are aborted at the network layer; the popup is never confirmed; Apply Code is
never clicked. Entrance animations: every static shot is taken after the block was scrolled into view and >=1.3s
passed; any .clx-pk-anim / .anim-slide-up still without .is-visible at that point is RECORDED (data 'pending')
and only then forced visible, so a block that fails to reveal shows up in the data.
"""
import asyncio, json, os, sys, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2common as C
H = C.H

SITE, VP = sys.argv[1], sys.argv[2]
TC = SITE.startswith("tc")
TAG = "%s_%s" % (SITE, VP)
OUT = {"site": SITE, "vp": VP, "t0": time.strftime("%Y-%m-%d %H:%M:%S"), "states": {}, "log": [], "blocked": [], "pending": {}}


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s.encode("ascii", "replace").decode())
    OUT["log"].append(s)


TCPC = "product-colors:not(t-custom-pack *)"
MAPS = {
    True: {
        "top": {
            "tiers": "product-pack-selector", "qtyLine": ".liquid-pdp__pack-selector-wrapper > p",
            "qtyLabel": ".liquid-pdp__pack-selector-wrapper > p > span", "qtyVal": ".liquid-pdp__pack-selector-current-value",
            "tierRow": ".liquid-pdp__pack-selector-buttons",
            "tier": [".liquid-pdp__pack-selector-buttons label", True], "tierSmall": [".liquid-pdp__pack-selector-buttons label small", True],
            "tierSel": ".liquid-pdp__pack-selector-buttons label:has(input:checked)",
            "tierSelSmall": ".liquid-pdp__pack-selector-buttons label:has(input:checked) small",
            "badge": ".liquid-pdp__pack-selector-buttons .best-deal-badge",
            "colors": TCPC, "heading": TCPC + " .liquid-pdp__product-colors-heading",
            "headLabel": TCPC + " .liquid-pdp__product-colors-heading > span", "headStrong": TCPC + " .liquid-pdp__product-colors-heading strong",
            "toggle": TCPC + " #toggle-colors", "grid": TCPC + " .liquid-pdp__product-colors-buttons",
            "tileWrap": [TCPC + " .liquid-pdp__product-colors-button-wrapper", True],
            "tileBtn": [TCPC + " .liquid-pdp__product-colors-button", True],
            "tileImg": [TCPC + " .liquid-pdp__product-colors-button img", True],
            "edit": [TCPC + " .liquid-pdp__color-button-edit:not(.liquid-pdp__color-button-edit--byo)", True],
            "editIcon": TCPC + " .liquid-pdp__color-button-edit-icon",
            "pill": TCPC + " .badge-glow--top-seller", "plus": TCPC + " .curated-packs-show-more-button--tile",
            "plusInner": TCPC + " .curated-packs-show-more-button--tile > *",
            "byo": TCPC + " .liquid-pdp__custom-pack-button-wrapper", "byoBtn": TCPC + " .liquid-pdp__custom-pack-button",
            "swWrap": TCPC + " .liquid-pdp__product-color-swatches-wrapper", "sw": [TCPC + " .liquid-pdp__product-color-swatch", True],
            "swInner": TCPC + " .liquid-pdp__product-color-swatch .color", "swMore": TCPC + " .js-hidden-swatches-toggle",
            "bundle": ".t-custom-pack-wrapper", "price": ".liquid-pdp__price-row",
        },
        "bundle": {
            "bundle": ".t-custom-pack-wrapper", "bInner": "t-custom-pack .t-custom-pack__inner", "bHead": ".t-custom-pack__header",
            "bTitle": ".t-custom-pack__header > span:first-child", "bDiv": ".t-custom-pack__header-divider",
            "bCta": ".t-custom-pack__header-cta", "bArrow": ".t-custom-pack__header-cta-arrow", "bArrowSvg": ".t-custom-pack__header-cta-arrow svg",
            "bCount": ".t-custom-pack__count", "slots": ".t-custom-pack__slots-grid", "slot": [".t-custom-pack__slot", True],
            "slotEmpty": ".t-custom-pack__slot--empty", "slotFilled": ".t-custom-pack__slot--filled", "slotPlus": ".t-custom-pack__slot-plus",
            "slotImg": ".t-custom-pack__slot-image", "slotText": [".t-custom-pack__slot-text", True], "slotColor": ".t-custom-pack__slot-color",
            "slotHover": ".t-custom-pack__slot-hover", "slotHoverIcon": ".t-custom-pack__slot-hover svg",
            "price": ".liquid-pdp__price-row", "grid": TCPC + " .liquid-pdp__product-colors-buttons",
        },
        "popup": {
            "ov": "t-custom-pack .t-custom-pack__fs-overlay", "panel": ".t-custom-pack__fs-sheet", "body": ".t-custom-pack__fs-body",
            "close": ".t-custom-pack__fs-close", "closeSvg": ".t-custom-pack__fs-close svg", "gallery": ".t-custom-pack__gallery",
            "strip": ".t-custom-pack__gallery .swiper", "slide": [".t-custom-pack__gallery .swiper-slide", True],
            "slideImg": [".t-custom-pack__gallery .swiper-slide img", True], "progress": ".t-custom-pack__gallery .swiper-pagination",
            "progressFill": ".t-custom-pack__gallery .swiper-pagination-progressbar-fill",
            "arrows": ".t-custom-pack__gallery .liquid-pdp__gallery-arrows", "arrow": [".t-custom-pack__gallery .liquid-pdp__gallery-arrows button", True],
            "optHead": ".t-custom-pack__fs-body .liquid-pdp__variant-selector-header",
            "sizeLabel": ".t-custom-pack__fs-body .liquid-pdp__variant-selector-header p",
            "sizeLabelSpan": ".t-custom-pack__fs-body .liquid-pdp__variant-selector-header p > span",
            "sizeStrong": ".t-custom-pack__fs-body .js-selected-size-display", "guide": ".t-custom-pack__fs-body open-size-chart",
            "sizeRow": ".t-custom-pack__fs-body .liquid-pdp__variant-selector-buttons",
            "chip": [".t-custom-pack__fs-body .liquid-pdp__variant-selector-buttons label", True],
            "chipText": [".t-custom-pack__fs-body .liquid-pdp__variant-selector-button-text", True],
            "colorHead": ".t-custom-pack__color-heading", "colorStrong": ".t-custom-pack__color-heading strong",
            "pSwRow": ".t-custom-pack__fs-body .liquid-pdp__product-color-swatches-wrapper",
            "pSw": [".t-custom-pack__fs-body .liquid-pdp__product-color-swatch", True],
            "pMore": ".t-custom-pack__fs-body .js-hidden-swatches-toggle", "footer": ".t-custom-pack__fs-footer",
            "confirm": ".t-custom-pack__fs-confirm", "confirmText": ".t-custom-pack__fs-confirm .js-button-text",
        },
    },
    False: {
        "top": {
            "tiers": ".clx-pk__qty", "qtyLine": ".clx-pk__qty > .clx-pk__label", "qtyLabel": ".clx-pk__qty > .clx-pk__label > pk-t",
            "qtyVal": "[data-pk-qty-label]", "tierRow": ".clx-pk__tiers",
            "tier": [".clx-pk__tier", True], "tierSmall": [".clx-pk__tier small", True], "tierSel": ".clx-pk__tier:has(input:checked)",
            "tierSelSmall": ".clx-pk__tier:has(input:checked) small", "badge": ".clx-pk__tierbadge",
            "colors": ".clx-pk__colors", "heading": ".clx-pk__colors > .clx-pk__label", "headLabel": "[data-pk-colors-word]",
            "headStrong": "[data-pk-colors-value]", "toggle": "[data-pk-colors-toggle]", "grid": ".clx-pk__tiles",
            "tileWrap": [".clx-pk__tile", True], "tileBtn": [".clx-pk__tile-btn", True], "tileImg": [".clx-pk__tile-media img", True],
            "edit": [".clx-pk__tile-edit", True], "editIcon": ".clx-pk__tile-edit-icon", "pill": ".clx-pk__badge",
            "plus": ".clx-pk__plus", "plusInner": ".clx-pk__plus > pk-t",
            "byo": ".clx-pk__tile:has([data-pk-byo])", "byoBtn": "[data-pk-byo]", "customLabel": ".clx-pk__custom-label",
            "customBrand": ".clx-pk__custom-brand", "customStack": ".clx-pk__custom-stack",
            "swWrap": "[data-pk-swatches]", "sw": ["[data-pk-swatches] .clx-pk__sw", True], "swInner": "[data-pk-swatches] .clx-pk__sw-c",
            "swMore": "[data-pk-swatches] [data-pk-more]", "bundle": ".clx-pk__bundle", "price": ".clx-pk__price-row",
            "root": ".clx-pk",
        },
        "bundle": {
            "bundle": ".clx-pk__bundle", "bInner": ".clx-pk__bundle-inner", "bHead": ".clx-pk__bundle-head",
            "bTitle": ".clx-pk__bundle-head > pk-t:first-child", "bDiv": ".clx-pk__bundle-div", "bCta": ".clx-pk__bundle-cta",
            "bArrow": ".clx-pk__cta-arrow", "bArrowSvg": ".clx-pk__cta-arrow svg", "bCount": ".clx-pk__bundle-count",
            "slots": ".clx-pk__slots", "slot": [".clx-pk__slot", True], "slotEmpty": ".clx-pk__slot--empty",
            "slotFilled": ".clx-pk__slot--filled", "slotPlus": ".clx-pk__slot-plus", "slotImg": ".clx-pk__slot-img",
            "slotText": [".clx-pk__slot-text", True], "slotColor": ".clx-pk__slot-text > pk-t:first-child",
            "slotHover": ".clx-pk__slot-hover", "slotHoverIcon": ".clx-pk__slot-hover svg",
            "price": ".clx-pk__price-row", "grid": ".clx-pk__tiles",
        },
        "popup": {
            "ov": ".clx-pk-sheet", "panel": ".clx-pk-sheet__panel", "body": ".clx-pk-sheet__body", "close": ".clx-pk-sheet__close",
            "closeSvg": ".clx-pk-sheet__close svg", "gallery": ".clx-pk-sheet__gallery", "strip": ".clx-pk-sheet__strip",
            "slide": [".clx-pk-sheet__slide", True], "slideImg": [".clx-pk-sheet__slide img", True],
            "progress": ".clx-pk-sheet__progress", "progressFill": ".clx-pk-sheet__progress pk-t",
            "arrows": ".clx-pk-sheet__arrows", "arrow": [".clx-pk-sheet__arrow", True],
            "optHead": ".clx-pk-sheet__opt:not([data-pk-len-row]) .clx-pk-sheet__opt-head",
            "sizeLabel": ".clx-pk-sheet__opt:not([data-pk-len-row]) .clx-pk-sheet__opt-label",
            "sizeLabelSpan": ".clx-pk-sheet__opt:not([data-pk-len-row]) .clx-pk-sheet__opt-label > pk-t",
            "sizeStrong": "[data-pk-size-display]", "guide": ".clx-pk-sheet__guide", "sizeRow": "[data-pk-sizes]",
            "chip": ["[data-pk-sizes] .clx-pk-sheet__chip", True], "lenHead": "[data-pk-len-row] .clx-pk-sheet__opt-head",
            "lenRow": "[data-pk-lens]", "lenChip": ["[data-pk-lens] .clx-pk-sheet__chip", True],
            "colorHead": ".clx-pk-sheet__colorhead", "colorStrong": "[data-pk-sheet-colour]", "pSwRow": ".clx-pk-sheet__swatches",
            "pSw": [".clx-pk-sheet__swatches .clx-pk__sw", True], "pMore": ".clx-pk-sheet__swatches .clx-pk__more",
            "footer": ".clx-pk-sheet__footer", "confirm": ".clx-pk-sheet__confirm", "confirmText": "[data-pk-confirm-text]",
        },
    },
}[TC]
TOP, BUN, POP = MAPS["top"], MAPS["bundle"], MAPS["popup"]

# text-node widths (font metrics / tracking): every non-empty text node under these roots
TN_ROOTS = {
    True: {"tiers": "product-pack-selector", "colorsHead": TCPC + " .liquid-pdp__product-colors-heading",
           "edit": TCPC + " .liquid-pdp__color-button-edit:not(.liquid-pdp__color-button-edit--byo)", "pill": TCPC + " .badge-glow--top-seller",
           "bHead": ".t-custom-pack__header", "slotText": ".t-custom-pack__slot-text",
           "pSizeHead": ".t-custom-pack__fs-body .liquid-pdp__variant-selector-header", "pColorHead": ".t-custom-pack__color-heading",
           "pConfirm": ".t-custom-pack__fs-confirm", "pChips": ".t-custom-pack__fs-body .liquid-pdp__variant-selector-buttons"},
    False: {"tiers": ".clx-pk__qty", "colorsHead": ".clx-pk__colors > .clx-pk__label", "edit": ".clx-pk__tile-edit", "pill": ".clx-pk__badge",
            "bHead": ".clx-pk__bundle-head", "slotText": ".clx-pk__slot-text",
            "pSizeHead": ".clx-pk-sheet__opt:not([data-pk-len-row]) .clx-pk-sheet__opt-head", "pColorHead": ".clx-pk-sheet__colorhead",
            "pConfirm": ".clx-pk-sheet__confirm", "pChips": "[data-pk-sizes]"},
}[TC]
TN_JS = r"""(roots) => {
  const out = {};
  for (const [k, sel] of Object.entries(roots)) {
    const root = [...document.querySelectorAll(sel)].find(e => e.getBoundingClientRect().width > 0 && getComputedStyle(e).display !== 'none');
    if (!root) { out[k] = null; continue; }
    const res = []; const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    let n; while ((n = w.nextNode())) {
      const txt = n.textContent.replace(/\s+/g, ' ').trim(); if (!txt) continue;
      const p = n.parentElement; const cs = getComputedStyle(p); if (cs.display === 'none' || cs.visibility === 'hidden') continue;
      const rg = document.createRange(); rg.selectNodeContents(n); const rects = [...rg.getClientRects()].filter(r => r.width > 0); if (!rects.length) continue;
      const r = rg.getBoundingClientRect();
      res.push({txt: txt.slice(0, 40), w: Math.round(rects.reduce((a, b) => a + b.width, 0) * 10) / 10, lines: rects.length, x: Math.round(r.x * 10) / 10, y: Math.round(r.y * 10) / 10, h: Math.round(r.height * 10) / 10,
                fs: cs.fontSize, fw: cs.fontWeight, lh: cs.lineHeight, ls: cs.letterSpacing, tt: cs.textTransform, col: cs.color});
    }
    out[k] = res;
  }
  return out;
}"""

# gap from the picker above to the "Quantity:" block (T-02)
GAP_JS = r"""([tc]) => {
  const blk = tc ? document.querySelector('product-pack-selector') : document.querySelector('.clx-pk');
  if (!blk) return null;
  const top = blk.getBoundingClientRect().top;
  let el = blk, hops = 0;
  while (el && hops < 12) {
    let p = el.previousElementSibling;
    while (p) { const r = p.getBoundingClientRect(); const cs = getComputedStyle(p); if (cs.display !== 'none' && r.height > 0 && cs.position !== 'absolute' && cs.position !== 'fixed') break; p = p.previousElementSibling; }
    if (p) { const r = p.getBoundingClientRect();
      // the last row of buttons inside it
      const btns = [...p.querySelectorAll('label, button, .pdp-option-selector')].filter(b => b.getBoundingClientRect().height > 20 && getComputedStyle(b).display !== 'none');
      const bb = btns.length ? Math.max(...btns.map(b => b.getBoundingClientRect().bottom)) : r.bottom;
      return {prev: (p.tagName + '.' + String(p.className)).slice(0, 80), prevBottom: Math.round(r.bottom * 10) / 10, buttonsBottom: Math.round(bb * 10) / 10, blockTop: Math.round(top * 10) / 10,
              gapBlock: Math.round((top - r.bottom) * 10) / 10, gapButtons: Math.round((top - bb) * 10) / 10, hops}; }
    el = el.parentElement; hops++;
  }
  return null;
}"""


async def save_state(pg, name, maps, shot=None, extra=None):
    st = {}
    for mname in maps:
        mp = {"top": TOP, "bundle": BUN, "popup": POP}[mname]
        try:
            st[mname] = await C.measure(pg, mp)
        except Exception as e:
            st[mname] = "ERR %s" % e
    try:
        st["tn"] = await pg.evaluate(TN_JS, TN_ROOTS)
    except Exception as e:
        st["tn"] = "ERR %s" % e
    if extra:
        st.update(extra)
    OUT["states"][name] = st
    log("state", name, "ok")
    return st


async def settle(pg, sels, wait=1300):
    """Scroll the blocks into view, let the entrance animation run, record anything still hidden, then force.
    Late promo modals (TC's "FALL SALE") are swept first; the widget popups are on the sweep's keep-list."""
    try:
        n = await asyncio.wait_for(H.sweep(pg), 20)
        if n:
            log("late popups swept:", n)
        k = await C.kill_overlays(pg)
        if k:
            log("late overlay hidden:", k)
            OUT.setdefault("killed", []).append(k)
        await asyncio.wait_for(C.unlock(pg), 20)
    except Exception as e:
        log("sweep err", e)
    for s in sels:
        await pg.evaluate("(s) => { const el = document.querySelector(s); if (el) el.scrollIntoView({block: 'center', behavior: 'instant'}); }", s)
        await pg.wait_for_timeout(120)
    await pg.wait_for_timeout(wait)
    pend = await asyncio.wait_for(C.visible(pg, force=False), 20)
    if pend:
        OUT["pending"][str(len(OUT["pending"]))] = {"after": sels, "pending": pend}
        log("PENDING after settle", pend)
    await asyncio.wait_for(C.visible(pg, force=True), 20)
    await pg.wait_for_timeout(50)


async def js(pg, code, what):
    try:
        r = await pg.evaluate(code)
        log("click", what, "->", r)
        return r
    except Exception as e:
        log("click FAIL", what, str(e)[:200])
        return None


async def real_click(pg, sel, what):
    try:
        await pg.locator(sel).first.scroll_into_view_if_needed(timeout=5000)
        await pg.locator(sel).first.click(timeout=8000)
        log("real click", what)
        return True
    except Exception as e:
        log("real click failed", what, str(e)[:160], "-> JS click")
        return await js(pg, "() => { const e = document.querySelector(%s); if (!e) return 'none'; e.click(); return 'ok'; }" % json.dumps(sel), what)


def S(name):
    return "%s/%s" % (TAG, name)


# ----------------------------------------------------------------------------- site actions
async def tier(pg, q):
    if TC:
        return
    await js(pg, "() => { const l = document.querySelector('label[for^=\"clx-pk-t%d-\"]'); if (!l) return 'none'; l.click(); return 'ok'; }" % q, "tier %d" % q)
    await pg.wait_for_timeout(700)


async def toggle_colors(pg):
    sel = TOP["toggle"]
    return await js(pg, "() => { const a = document.querySelector(%s); if (!a || !a.getBoundingClientRect().width) return 'none'; a.click(); return a.textContent.trim(); }" % json.dumps(sel), "colours toggle")


async def sw_more(pg):
    return await js(pg, "() => { const a = document.querySelector(%s); if (!a || !a.getBoundingClientRect().width) return 'none'; a.click(); return a.textContent.trim(); }" % json.dumps(TOP["swMore"]), "swatch More")


async def customize(pg, pid=None):
    if TC:
        sel = TCPC + " [data-tcp-edit]"
    else:
        sel = '[data-pk-edit="%s"]' % pid
    r = await js(pg, "() => { const b = document.querySelector(%s); if (!b) return 'none'; b.click(); return 'ok'; }" % json.dumps(sel), "customize")
    return r


async def byo(pg):
    sel = (TCPC + " [data-tcp-byo]") if TC else "[data-pk-byo]"
    return await js(pg, "() => { const b = document.querySelector(%s); if (!b) return 'none'; b.click(); return 'ok'; }" % json.dumps(sel), "custom pack")


async def plus(pg):
    sel = TOP["plus"]
    return await js(pg, "() => { const b = document.querySelector(%s); if (!b) return 'none'; b.click(); return 'ok'; }" % json.dumps(sel), "plus")


async def main_size(pg, size="M"):
    if TC:
        return await js(pg, """() => { const i = [...document.querySelectorAll('input[type=radio]')].find(i => i.value === '%s' && /size/i.test(i.name) && !i.closest('t-custom-pack'));
            if (!i) return 'none'; (i.labels && i.labels[0] ? i.labels[0] : i).click(); return 'ok ' + i.checked; }""" % size, "main size " + size)
    return await js(pg, """() => { const b = [...document.querySelectorAll('.pdp-option-selector[data-option-value="%s"]')].find(b => !b.closest('.clx-pk-sheet') && b.getBoundingClientRect().width > 0);
        if (!b) return 'none'; b.click(); return 'ok'; }""" % size, "main size " + size)


async def open_slot(pg, which):
    sel = BUN["slotEmpty"] if which == "empty" else BUN["slotFilled"]
    await C.unlock(pg)
    await pg.evaluate("(s) => { const el = document.querySelector(s); if (el) el.scrollIntoView({block: 'center', behavior: 'instant'}); }", sel)
    await pg.wait_for_timeout(300)
    await real_click(pg, sel, "open slot " + which)
    await C.wait_anims(pg, POP["panel"], 2000)
    await pg.wait_for_timeout(1800)   # gallery photos


async def close_popup(pg):
    await real_click(pg, POP["close"], "close popup")
    await pg.wait_for_timeout(700)


PANEL_SHOT_MAX = 2000


async def popup_state(pg, name):
    k = await C.kill_overlays(pg)      # a late promo opened on top of the widget popup
    if k:
        log("late overlay hidden (popup):", k)
        OUT.setdefault("killed", []).append(k)
    st = await save_state(pg, name, ["popup"])
    # gallery mechanics: visible slides, gap, progress fill
    st["gal"] = await pg.evaluate("""([strip, slide, fill, prog]) => {
        const s = document.querySelector(strip); const sl = [...document.querySelectorAll(slide)].filter(e => e.getBoundingClientRect().width > 0);
        const f = document.querySelector(fill), p = document.querySelector(prog);
        const R = v => Math.round(v * 10) / 10;
        const sr = s ? s.getBoundingClientRect() : null;
        return {n: sl.length, strip: sr ? [R(sr.x), R(sr.y), R(sr.width), R(sr.height)] : null,
                slides: sl.slice(0, 4).map(e => { const r = e.getBoundingClientRect(); return [R(r.x), R(r.y), R(r.width), R(r.height)]; }),
                gap: sl.length > 1 ? R(sl[1].getBoundingClientRect().x - sl[0].getBoundingClientRect().right) : null,
                fill: f ? R(f.getBoundingClientRect().width) : null, fillTransform: f ? getComputedStyle(f).transform : null,
                prog: p ? [R(p.getBoundingClientRect().x), R(p.getBoundingClientRect().y), R(p.getBoundingClientRect().width), R(p.getBoundingClientRect().height), getComputedStyle(p).display] : null,
                bodyScroll: (() => { const b = document.querySelector('%s'); return b ? [b.scrollHeight, b.clientHeight] : null; })()};
    }""" % POP["body"], [POP["strip"], POP["slide"], POP["progressFill"], POP["progress"]])
    await C.vp_shot(pg, S(name + "-vp"))
    try:
        await C.el_shot(pg, POP["panel"], S(name))
    except Exception as e:
        log("panel shot fail", e)
    return st


async def gallery_desktop(pg, prefix):
    """Desktop only: arrows, next, loop, hover zoom (TC .zoomable-container.zoomed / Celeste .is-zoomed)."""
    res = {}
    k = await C.kill_overlays(pg)
    if k:
        OUT.setdefault("killed", []).append(k)
    await C.el_shot(pg, POP["gallery"], S(prefix + "-gallery"), pad=4)
    nxt = (".t-custom-pack__gallery .js-swiper-button-next") if TC else '.clx-pk-sheet__arrow[data-pk-arrow="1"]'
    prv = (".t-custom-pack__gallery .js-swiper-button-prev") if TC else '.clx-pk-sheet__arrow[data-pk-arrow="-1"]'
    pos_js = """() => { const s = document.querySelector('%s'); if (!s) return null;
        const w = s.querySelector('.swiper-wrapper'); const sl = [...document.querySelectorAll('%s')];
        const first = sl.findIndex(e => e.getBoundingClientRect().right > s.getBoundingClientRect().left + 5);
        return {scrollLeft: s.scrollLeft, wrapperTransform: w ? getComputedStyle(w).transform : null, firstVisible: first, n: sl.length,
                active: (s.querySelector('.swiper-slide-active') ? [...s.querySelectorAll('.swiper-slide')].indexOf(s.querySelector('.swiper-slide-active')) : null)}; }""" % (POP["strip"], POP["slide"][0])
    res["pos0"] = await pg.evaluate(pos_js)
    try:
        await pg.locator(nxt).first.click(timeout=5000)
        await pg.wait_for_timeout(900)
        res["posNext"] = await pg.evaluate(pos_js)
        await C.el_shot(pg, POP["gallery"], S(prefix + "-gallery-next"), pad=4)
        await pg.locator(prv).first.click(timeout=5000)
        await pg.wait_for_timeout(900)
        await pg.locator(prv).first.click(timeout=5000)     # from the first photo: loops to the end
        await pg.wait_for_timeout(1000)
        res["posLoop"] = await pg.evaluate(pos_js)
        await C.el_shot(pg, POP["gallery"], S(prefix + "-gallery-loop"), pad=4)
        await pg.locator(nxt).first.click(timeout=5000)    # back to the start
        await pg.wait_for_timeout(1000)
        res["posBack"] = await pg.evaluate(pos_js)
    except Exception as e:
        res["arrowErr"] = str(e)[:200]
        log("arrow err", e)
    # hover zoom on the first visible slide, at 30% / 40% of it
    try:
        # the slide under the strip's first 2.25-up position (TC's loop mode clones slides, so pick by point, not order)
        box = await pg.evaluate("""() => { const s = document.querySelector('%s'); if (!s) return null; const sr = s.getBoundingClientRect();
            const hit = document.elementFromPoint(sr.left + sr.width * 0.12, sr.top + sr.height * 0.5); const sl = hit && hit.closest('%s');
            if (!sl) return {x: sr.left, y: sr.top, w: sr.width / 2.25, h: sr.height, viaStrip: true}; const r = sl.getBoundingClientRect(); return {x: r.x, y: r.y, w: r.width, h: r.height}; }""" % (POP["strip"], POP["slide"][0]))
        res["zoomSlide"] = box
        if box:
            await pg.mouse.move(box["x"] + box["w"] * 0.3, box["y"] + box["h"] * 0.4)
            await pg.wait_for_timeout(150)
            await pg.mouse.move(box["x"] + box["w"] * 0.32, box["y"] + box["h"] * 0.42)
            await pg.wait_for_timeout(500)
            res["zoom"] = await pg.evaluate("""([x, y]) => { const e = document.elementFromPoint(x, y); const img = e && (e.tagName === 'IMG' ? e : e.querySelector('img'));
                const cont = img && img.parentElement; const cs = img ? getComputedStyle(img) : null; const r = img ? img.getBoundingClientRect() : null;
                return {hit: e ? e.tagName + '.' + String(e.className).slice(0, 50) : null, contCls: cont ? String(cont.className).slice(0, 80) : null,
                        transform: cs && cs.transform, origin: cs && cs.transformOrigin, transition: cs && cs.transition, imgRect: r ? [r.x, r.y, r.width, r.height].map(v => Math.round(v)) : null,
                        cursor: e ? getComputedStyle(e).cursor : null, contCursor: cont ? getComputedStyle(cont).cursor : null, natural: img ? [img.naturalWidth, img.naturalHeight] : null}; }""",
                                            [box["x"] + box["w"] * 0.32, box["y"] + box["h"] * 0.42])
            await C.el_shot(pg, POP["gallery"], S(prefix + "-gallery-zoom"), pad=4)
            await pg.mouse.move(5, 5)
            await pg.wait_for_timeout(400)
            res["zoomOff"] = await pg.evaluate("() => [...document.querySelectorAll('.zoomed, .is-zoomed')].length")
    except Exception as e:
        res["zoomErr"] = str(e)[:200]
        log("zoom err", e)
    OUT.setdefault("gallery", {})[prefix] = res
    log("gallery", json.dumps(res)[:500])


async def hover_shot(pg, sel, name, region):
    try:
        k = await C.kill_overlays(pg)
        if k:
            log("late overlay hidden (hover):", k)
            OUT.setdefault("killed", []).append(k)
        await pg.evaluate("(s) => { const el = document.querySelector(s); if (el) el.scrollIntoView({block: 'center', behavior: 'instant'}); }", region[0])
        await pg.wait_for_timeout(300)
        await pg.locator(sel).first.hover(timeout=5000)
        await pg.wait_for_timeout(450)
        st = await C.measure(pg, {"h": sel})
        await C.region_shot(pg, region, S(name), pad=10, scroll=False)
        OUT["states"][name] = {"hover": st}
        await pg.mouse.move(2, 2)
        await pg.wait_for_timeout(250)
    except Exception as e:
        log("hover fail", name, str(e)[:160])


WAIT_ANIM_JS = r"""async ([sel, maxMs]) => {
  // poll until the block's entrance transition exists, then PAUSE it (frames are then seeked, not timed)
  const el = document.querySelector(sel); if (!el) return {err: 'no el'};
  const t0 = performance.now();
  while (performance.now() - t0 < maxMs) {
    const an = el.getAnimations().filter(a => a.transitionProperty === 'opacity' || a.transitionProperty === 'transform');
    if (an.length) { an.forEach(a => a.pause()); return {waited: Math.round(performance.now() - t0), n: an.length,
       props: an.map(a => a.transitionProperty + ' ' + a.effect.getTiming().duration + 'ms ' + a.effect.getTiming().easing + ' delay ' + a.effect.getTiming().delay), cls: String(el.className).slice(0, 80)}; }
    await new Promise(r => setTimeout(r, 15));
  }
  return {waited: Math.round(performance.now() - t0), n: 0, cls: String(el.className).slice(0, 80)};
}"""
SEEK_JS = r"""([sel, t]) => { const el = document.querySelector(sel); const an = el.getAnimations().filter(a => a.transitionProperty === 'opacity' || a.transitionProperty === 'transform');
  an.forEach(a => { a.pause(); a.currentTime = t; }); const cs = getComputedStyle(el); return [cs.opacity, cs.transform]; }"""
FINISH_JS = r"""(sel) => { const el = document.querySelector(sel); if (el) el.getAnimations().forEach(a => { try { a.finish(); } catch (e) { a.play(); } }); }"""
SEEK_TIMES = (0, 100, 200, 300, 450, 600)


async def seek_frames(pg, block_sel, region_sels, name, scroll=True):
    rec = {"frames": []}
    for i, t in enumerate(SEEK_TIMES):
        st = await pg.evaluate(SEEK_JS, [block_sel, t])
        await pg.wait_for_timeout(60)
        await C.region_shot(pg, region_sels, S("%s-f%d" % (name, i)), pad=10, extra_bottom=50, scroll=scroll)
        rec["frames"].append({"t": t, "opacity": st[0], "transform": st[1]})
    await pg.evaluate(FINISH_JS, block_sel)
    return rec


async def anim_frames(pg, block_sel, region_sels, name):
    """Scroll a not-yet-revealed block into view; when its transition starts, pause it and shoot seeked frames."""
    pre = await pg.evaluate("(s) => { const el = document.querySelector(s); if (!el) return null; const cs = getComputedStyle(el); return {cls: String(el.className), op: cs.opacity, tf: cs.transform, top: el.getBoundingClientRect().top}; }", block_sel)
    OUT.setdefault("animFrames", {})[name] = {"pre": pre}
    if not pre:
        return
    r = await pg.evaluate(C.RECT_JS, region_sels)
    vh = await pg.evaluate("() => innerHeight")
    h = r["bot"] - r["top"] + 60
    y = max(0, r["top"] - max(20, (vh - h) / 2))
    await pg.evaluate("(y) => { window.__r2anim && window.__r2anim.mark('scroll-in'); window.scrollTo({top: y, behavior: 'instant'}); }", y)
    w = await pg.evaluate(WAIT_ANIM_JS, [block_sel, 4000])
    OUT["animFrames"][name]["start"] = w
    if w.get("n"):
        OUT["animFrames"][name].update(await seek_frames(pg, block_sel, region_sels, name))
    log("anim frames", name, json.dumps(OUT["animFrames"][name])[:500])


async def bundle_frames(pg, name):
    """Right after Customize: catch the bundle's entrance transition, pause it, let the smooth scroll land, seek."""
    w = await pg.evaluate(WAIT_ANIM_JS, [BUN["bInner"], 3000])
    await pg.wait_for_timeout(900)    # revealBundle / TC's smooth scroll to centre
    rec = {"start": w}
    if w.get("n"):
        rec.update(await seek_frames(pg, BUN["bInner"], [TOP["colors"], BUN["bundle"]], name, scroll=False))
    OUT.setdefault("animFrames", {})[name] = rec
    log("bundle frames", json.dumps(rec)[:500])


async def ink_tiers(pg, prefix):
    """Element shots of each tier card (for ink-band analysis)."""
    sel = TOP["tier"][0]
    n = await pg.evaluate("(s) => document.querySelectorAll(s).length", sel)
    for i in range(min(n, 3)):
        try:
            await pg.locator(sel).nth(i).screenshot(path=os.path.join(C.SHOT_DIR, S("%s-tier%d" % (prefix, i)) + ".png"))
        except Exception as e:
            log("tier shot fail", i, e)


REG_TOP = [TOP["tiers"], TOP["colors"]]
REG_BUN = [TOP["tiers"], TOP["colors"], BUN["bundle"]]


# ----------------------------------------------------------------------------- flows
async def pack_flow(pg, q):
    """TC tc3/tc6 page, or Celeste after switching to tier q. No size yet on entry."""
    p = "%dpack" % q
    pid = "a0" if q == 3 else "b0"
    # default
    await settle(pg, [TOP["tiers"], TOP["colors"]])
    await save_state(pg, p, ["top"], extra={"gap": await pg.evaluate(GAP_JS, [TC])})
    await C.region_shot(pg, REG_TOP, S(p))
    await ink_tiers(pg, p)
    # colours toggle open
    r = await toggle_colors(pg)
    await pg.wait_for_timeout(400)
    if r and r != "none":
        await save_state(pg, p + "-colors-open", ["top"])
        await C.region_shot(pg, [TOP["heading"], TOP["grid"]], S(p + "-colors-open"))
        await toggle_colors(pg)
        await pg.wait_for_timeout(300)
    if VP == "d":
        await hover_shot(pg, TOP["tier"][0] + (":not(:has(input:checked))"), p + "-tier-hover", [TOP["tiers"]])
        await hover_shot(pg, (TCPC + " .liquid-pdp__product-colors-button-wrapper:nth-child(3) .liquid-pdp__product-colors-button") if TC else ".clx-pk__tile:nth-child(3) .clx-pk__tile-btn", p + "-tile-hover", [TOP["grid"]])
        await hover_shot(pg, TOP["edit"][0], p + "-edit-hover", [TOP["grid"]])


async def bundle_flow_nosize(pg, q, frames=False):
    p = "%dpack" % q
    pid = "a0" if q == 3 else "b0"
    await C.unlock(pg)
    await settle(pg, [TOP["colors"]], wait=300)
    await customize(pg, pid)
    if frames:
        await bundle_frames(pg, p + "-anim-bundle")
    await pg.wait_for_timeout(1500)
    await settle(pg, [BUN["bundle"]])
    await save_state(pg, p + "-customize", ["bundle", "top"])
    await C.region_shot(pg, REG_BUN, S(p + "-customize"))
    await open_slot(pg, "filled")
    await popup_state(pg, p + "-popup-edit-nosize")
    await close_popup(pg)
    await byo(pg)
    await pg.wait_for_timeout(1200)
    await settle(pg, [BUN["bundle"]])
    await save_state(pg, p + "-custompack", ["bundle", "top"])
    await C.region_shot(pg, REG_BUN, S(p + "-custompack"))
    await open_slot(pg, "empty")
    await popup_state(pg, p + "-popup-add-nosize")
    if not TC:
        # progress bar mechanics on phones: advance one photo and re-read the fill
        if VP != "d":
            OUT.setdefault("progress", {})[p] = await pg.evaluate("""() => { const s = document.querySelector('.clx-pk-sheet__strip'); const sl = s.children; const f = document.querySelector('.clx-pk-sheet__progress pk-t');
                const a = f.getBoundingClientRect().width; s.scrollLeft = sl.length > 1 ? sl[1].offsetLeft - sl[0].offsetLeft : 0; s.dispatchEvent(new Event('scroll'));
                return new Promise(res => setTimeout(() => res({n: sl.length, fill0: a, fill1: f.getBoundingClientRect().width, track: f.parentElement.getBoundingClientRect().width}), 450)); }""")
    else:
        if VP != "d":
            OUT.setdefault("progress", {})[p] = await pg.evaluate("""() => { const sw = document.querySelector('.t-custom-pack__gallery .swiper'); const f = document.querySelector('.t-custom-pack__gallery .swiper-pagination-progressbar-fill');
                if (!sw || !f) return null; const a = f.getBoundingClientRect().width; if (sw.swiper) sw.swiper.slideNext(0);
                return new Promise(res => setTimeout(() => res({n: sw.querySelectorAll('.swiper-slide').length, fill0: a, fill1: f.getBoundingClientRect().width, track: f.parentElement.getBoundingClientRect().width}), 450)); }""")
    log("progress", OUT.get("progress"))
    await close_popup(pg)


async def bundle_flow_sized(pg, q, desktop_extras=False):
    p = "%dpack" % q
    pid = "a0" if q == 3 else "b0"
    # Custom Pack (empty) is the current mode -> add popup with the size preselected
    await byo(pg)
    await pg.wait_for_timeout(900)
    await settle(pg, [BUN["bundle"]], wait=400)
    await open_slot(pg, "empty")
    await popup_state(pg, p + "-popup-add-size")
    await close_popup(pg)
    await customize(pg, pid)
    await pg.wait_for_timeout(1500)
    await settle(pg, [BUN["bundle"]])
    await save_state(pg, p + "-customize-M", ["bundle", "top"])
    await C.region_shot(pg, REG_BUN, S(p + "-customize-M"))
    if VP == "d":
        await hover_shot(pg, BUN["slotFilled"], p + "-slot-hover-filled", [BUN["bundle"]])
    await open_slot(pg, "filled")
    await popup_state(pg, p + "-popup-edit-size")
    if VP == "d" and desktop_extras:
        await gallery_desktop(pg, p + "-edit")
    await close_popup(pg)


async def plus_flow(pg, q):
    p = "%dpack" % q
    await settle(pg, [TOP["grid"]], wait=300)
    r = await plus(pg)
    await pg.wait_for_timeout(700)
    await settle(pg, [TOP["grid"]], wait=500)
    await save_state(pg, p + "-plus", ["top"])
    await C.region_shot(pg, REG_TOP, S(p + "-plus"))


async def singles_flow(pg):
    await settle(pg, [TOP["tiers"], TOP["colors"]])
    await save_state(pg, "singles", ["top"], extra={"gap": await pg.evaluate(GAP_JS, [TC])})
    await C.region_shot(pg, REG_TOP, S("singles"))
    await ink_tiers(pg, "singles")
    r = await sw_more(pg)
    await pg.wait_for_timeout(500)
    if r and r != "none":
        await settle(pg, [TOP["colors"]], wait=300)
        await save_state(pg, "singles-more", ["top"])
        await C.region_shot(pg, REG_TOP, S("singles-more"))
        await sw_more(pg)
        await pg.wait_for_timeout(300)
    if VP == "d":
        await hover_shot(pg, TOP["tier"][0] + ":not(:has(input:checked))", "singles-tier-hover", [TOP["tiers"]])


async def first_frames(pg):
    """Entrance animation of the tiers + colours on first scroll (only when not yet revealed at this point)."""
    st = await pg.evaluate("""(s) => { const el = document.querySelector(s); if (!el) return null; return {vis: String(el.className).includes('is-visible'), top: el.getBoundingClientRect().top, vh: innerHeight}; }""", TOP["tiers"])
    OUT["firstState"] = st
    log("first state", st)
    if st and not st["vis"]:
        await anim_frames(pg, TOP["tiers"], REG_TOP, "anim-tiers")
    elif st:
        # above the fold at load (desktop): the reveal already ran; replay the same CSS transition for the frames
        sel = TOP["tiers"]
        await pg.evaluate("(s) => document.querySelector(s).scrollIntoView({block: 'center', behavior: 'instant'})", sel)
        await pg.evaluate("(s) => document.querySelector(s).classList.remove('is-visible')", sel)
        await pg.wait_for_timeout(100)
        await pg.evaluate(FINISH_JS, sel)
        await pg.wait_for_timeout(100)
        await pg.evaluate("(s) => document.querySelector(s).classList.add('is-visible')", sel)
        w = await pg.evaluate(WAIT_ANIM_JS, [sel, 2000])
        OUT.setdefault("animFrames", {})["anim-tiers"] = {"replay": True, "start": w}
        if w.get("n"):
            OUT["animFrames"]["anim-tiers"].update(await seek_frames(pg, sel, REG_TOP, "anim-tiers"))
        log("replay frames", json.dumps(OUT["animFrames"]["anim-tiers"])[:300])


async def main():
    async with H.session() as s:
        pg = await C.open_init(s, SITE, VP)

        async def block(route):
            OUT["blocked"].append(route.request.method + " " + route.request.url)
            await route.abort()
        await pg.route("**/cart/add*", block)
        await pg.route(lambda u: ("/checkouts/" in u or u.rstrip("/").endswith("/checkout")) and ("trueclassictees.com" in u or "celestelamour.com" in u), block)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        OUT["unlock"] = await C.unlock(pg)
        OUT["killedAtOpen"] = await C.kill_overlays(pg)     # Recart's popup root exists before its promo shows
        log("killed at open", OUT["killedAtOpen"])
        OUT["env"] = await pg.evaluate("() => ({w: innerWidth, h: innerHeight, dpr: devicePixelRatio, theme: window.Shopify && Shopify.theme ? Shopify.theme.id : null, url: location.pathname + location.search})")
        log("env", OUT["env"])
        if TC:
            OUT["tcAnimSrc"] = await pg.evaluate("() => (typeof window.setupScrollAnimations === 'function' ? window.setupScrollAnimations.toString().slice(0, 3000) : null)")
        try:
            await asyncio.wait_for(first_frames(pg), 60)
        except Exception as e:
            log("first frames err", traceback.format_exc()[-400:])

        async def flow():
            if TC:
                if SITE == "tc1":
                    await singles_flow(pg)
                else:
                    q = 3 if SITE == "tc3" else 6
                    await pack_flow(pg, q)
                    await bundle_flow_nosize(pg, q, frames=True)
                    await main_size(pg, "M")
                    await pg.wait_for_timeout(1800)
                    await bundle_flow_sized(pg, q, desktop_extras=(q == 3))
                    await plus_flow(pg, q)
            else:
                await singles_flow(pg)
                await tier(pg, 3)
                await pack_flow(pg, 3)
                # T-01: a single-colour 3-Pack reads "3x Black" and shows three garments
                await js(pg, "() => { const t = document.querySelector('[data-pk-preset=\"a1\"]'); if (!t) return 'none'; t.click(); return 'ok'; }", "mono 3-pack a1")
                await pg.wait_for_timeout(500)
                OUT["mono3"] = await pg.evaluate("() => ({line: document.querySelector('[data-pk-colors-value]').textContent, tog: document.querySelector('[data-pk-colors-toggle]').hidden ? '' : document.querySelector('[data-pk-colors-toggle]').textContent, imgs: document.querySelectorAll('[data-pk-preset=\"a1\"] .clx-pk__tile-media img').length})")
                await js(pg, "() => { const t = document.querySelector('[data-pk-preset=\"a0\"]'); if (!t) return 'none'; t.click(); return 'ok'; }", "back to a0")
                await pg.wait_for_timeout(500)
                await tier(pg, 6)
                await pack_flow(pg, 6)
                OUT["lines6"] = {}
                for pid in ("b0", "b1", "b2", "b3", "b4"):
                    await js(pg, "() => { const p = document.querySelector('[data-pk-plus]'); if (p && getComputedStyle(p).display !== 'none') p.click(); const t = document.querySelector('[data-pk-preset=\"%s\"]'); if (!t) return 'none'; t.click(); return 'ok'; }" % pid, "6-pack " + pid)
                    await pg.wait_for_timeout(350)
                    OUT["lines6"][pid] = await pg.evaluate("() => { const t = document.querySelector('[data-pk-colors-toggle]'); const v = document.querySelector('[data-pk-colors-value]').textContent; if (t.hidden) return v; t.click(); const open = document.querySelector('[data-pk-colors-value]').textContent; t.click(); return v + ' | ' + t.textContent + ' || open: ' + open; }")
                await js(pg, "() => { const t = document.querySelector('[data-pk-preset=\"b0\"]'); if (!t) return 'none'; t.click(); return 'ok'; }", "back to b0")
                await pg.wait_for_timeout(300)
                # collapse what the probe expanded (tier swap collapses; T-10)
                await tier(pg, 3)
                OUT["collapse_after_swap"] = await pg.evaluate("() => ({tilesAll: document.querySelector('.clx-pk__tiles').classList.contains('is-all'), plusShown: !!document.querySelector('[data-pk-plus]') && getComputedStyle(document.querySelector('[data-pk-plus]')).display !== 'none', url: location.search})")
                # first Customize of the session = the bundle's entrance animation (3-Pack, as on tc3)
                await bundle_flow_nosize(pg, 3, frames=True)
                await tier(pg, 6)
                await bundle_flow_nosize(pg, 6, frames=False)
                await main_size(pg, "M")
                await pg.wait_for_timeout(1500)
                await bundle_flow_sized(pg, 6)
                await tier(pg, 3)
                await bundle_flow_sized(pg, 3, desktop_extras=True)
                await plus_flow(pg, 3)
                await tier(pg, 6)
                OUT["collapse_after_swap2"] = await pg.evaluate("() => ({tilesAll: document.querySelector('.clx-pk__tiles').classList.contains('is-all')})")
                await plus_flow(pg, 6)
        try:
            await asyncio.wait_for(flow(), 470)
        except asyncio.TimeoutError:
            log("FLOW TIMEOUT - partial data saved")
        except Exception as e:
            log("FLOW ERROR", traceback.format_exc()[-1500:])
        try:
            OUT["animLog"] = await asyncio.wait_for(pg.evaluate("() => window.__r2anim ? {dcl: window.__r2anim.dcl, log: window.__r2anim.log.slice(0, 1500), marks: window.__r2anim.marks, gaps: window.__r2anim.gaps} : null"), 15)
        except Exception as e:
            OUT["animLog"] = "ERR %s" % e
        OUT["errors"] = errs
        log("blocked", OUT["blocked"])
        p = C.dump(OUT, TAG)
        log("saved", p)

asyncio.run(main())
