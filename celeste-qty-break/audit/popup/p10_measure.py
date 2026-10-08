"""One page load per (site, viewport): walk every builder/popup state and measure it.

    python p10_measure.py tc3 m          # TC: one tier per page (tc3 / tc6)
    python p10_measure.py us m 3,6       # Celeste: tiers switched in-page

States (in order, one load):
  builder_empty      Custom Pack tile -> empty slots
  popup_add_nosize   first empty slot -> popup, add mode, no size chosen  (+ open transition, scroll lock)
  popup_add_picked   pick a different colour + size M inside the popup
  (close)            close button (+ close transition)
  main size M        pick M in the PDP's own size picker
  builder_filled     "Customize" on the first (Top Seller) tile -> pre-filled slots
  popup_edit         first filled slot -> popup, edit mode
  hover (d only)     hover filled + empty slot
Read-only: /cart/add* is aborted at the network layer; the popup is never confirmed.
"""
import asyncio, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pk_common as C
H = C.H

SITE, VP = sys.argv[1], sys.argv[2]
TIERS = [int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else ("6" if SITE == "tc6" else "3")).split(",")]
TC = SITE.startswith("tc")

S = {  # selector map
    True: dict(
        builder="t-custom-pack .t-custom-pack__inner", wrapper=".t-custom-pack-wrapper",
        head=".t-custom-pack__header", title=".t-custom-pack__header > span:first-child", div=".t-custom-pack__header-divider",
        cta=".t-custom-pack__header-cta", cta_m=".t-custom-pack__header-cta-text--mobile", cta_d=".t-custom-pack__header-cta-text--desktop",
        arrow=".t-custom-pack__header-cta-arrow", arrow_svg=".t-custom-pack__header-cta-arrow svg", count=".t-custom-pack__count",
        grid=".t-custom-pack__slots-grid", slot=".t-custom-pack__slot", empty=".t-custom-pack__slot--empty", filled=".t-custom-pack__slot--filled",
        plus=".t-custom-pack__slot-plus", simg=".t-custom-pack__slot-image", stext=".t-custom-pack__slot-text", scolor=".t-custom-pack__slot-color",
        sactions=".t-custom-pack__slot-actions", saction=".t-custom-pack__slot-action", shover=".t-custom-pack__slot-hover",
        overlay="t-custom-pack .t-custom-pack__fs-overlay", panel=".t-custom-pack__fs-sheet", body=".t-custom-pack__fs-body",
        close=".t-custom-pack__fs-close", close_svg=".t-custom-pack__fs-close svg", gallery=".t-custom-pack__gallery",
        gimg=".t-custom-pack__gallery .liquid-pdp__gallery-main .swiper-slide", progress=".t-custom-pack__gallery .swiper-pagination",
        progress_fill=".t-custom-pack__gallery .swiper-pagination-progressbar-fill", arrows=".t-custom-pack__gallery .liquid-pdp__gallery-arrows",
        size_label=".t-custom-pack__fs-body .liquid-pdp__variant-selector-header p", size_strong=".t-custom-pack__fs-body .js-selected-size-display",
        guide=".t-custom-pack__fs-body open-size-chart", size_row=".t-custom-pack__fs-body .liquid-pdp__variant-selector-buttons",
        size_btn=".t-custom-pack__fs-body .liquid-pdp__variant-selector-button-text",
        color_head=".t-custom-pack__color-heading", color_strong=".t-custom-pack__color-heading strong",
        sw_row=".t-custom-pack__fs-body .liquid-pdp__product-color-swatches-wrapper", sw=".t-custom-pack__fs-body .liquid-pdp__product-color-swatch",
        sw_inner=".t-custom-pack__fs-body .liquid-pdp__product-color-swatch .color", more=".t-custom-pack__fs-body .js-hidden-swatches-toggle",
        footer=".t-custom-pack__fs-footer", confirm=".t-custom-pack__fs-confirm", confirm_text=".t-custom-pack__fs-confirm .js-button-text",
        tiles="product-colors .liquid-pdp__product-colors-buttons", price=".liquid-pdp__price-row",
    ),
    False: dict(
        builder=".clx-pk__bundle-inner", wrapper=".clx-pk__bundle",
        head=".clx-pk__bundle-head", title=".clx-pk__bundle-head > pk-t:first-child", div=".clx-pk__bundle-div",
        cta=".clx-pk__bundle-cta", cta_m=".clx-pk__cta-m", cta_d=".clx-pk__cta-d",
        arrow=".clx-pk__cta-arrow", arrow_svg=".clx-pk__cta-arrow svg", count=".clx-pk__bundle-count",
        grid=".clx-pk__slots", slot=".clx-pk__slot", empty=".clx-pk__slot--empty", filled=".clx-pk__slot--filled",
        plus=".clx-pk__slot-plus", simg=".clx-pk__slot-img", stext=".clx-pk__slot-text", scolor=".clx-pk__slot-text > pk-t:first-child",
        sactions=".clx-pk__slot-actions", saction=".clx-pk__slot-action", shover=".clx-pk__slot-hover",
        overlay=".clx-pk-sheet", panel=".clx-pk-sheet__panel", body=".clx-pk-sheet__body",
        close=".clx-pk-sheet__close", close_svg=".clx-pk-sheet__close svg", gallery=".clx-pk-sheet__gallery",
        gimg=".clx-pk-sheet__strip img", progress=".clx-pk-sheet__progress", progress_fill=".clx-pk-sheet__progress pk-t", arrows=".clx-pk-sheet__arrows",
        size_label=".clx-pk-sheet__opt:not([data-pk-len-row]) .clx-pk-sheet__opt-label", size_strong="[data-pk-size-display]",
        guide=".clx-pk-sheet__guide", size_row="[data-pk-sizes]", size_btn="[data-pk-sizes] .clx-pk-sheet__chip",
        len_label="[data-pk-len-row] .clx-pk-sheet__opt-label", len_btn="[data-pk-lens] .clx-pk-sheet__chip",
        color_head=".clx-pk-sheet__colorhead", color_strong="[data-pk-sheet-colour]",
        sw_row=".clx-pk-sheet__swatches", sw=".clx-pk-sheet__swatches .clx-pk__sw", sw_inner=".clx-pk-sheet__swatches .clx-pk__sw-c",
        more=".clx-pk-sheet__swatches .clx-pk__more", footer=".clx-pk-sheet__footer", confirm=".clx-pk-sheet__confirm",
        confirm_text=".clx-pk-sheet__confirm [data-pk-confirm-text]",
        tiles=".clx-pk__tiles", price=".clx-pk__price-row",
    ),
}[TC]

BUILDER_KEYS = ["wrapper", "builder", "head", "title", "div", "cta", "cta_m", "cta_d", "arrow", "arrow_svg", "count", "grid", "tiles", "price"]
SLOT_KEYS = ["slot", "empty", "filled", "plus", "simg", "stext", "scolor", "sactions", "saction", "shover"]
POPUP_KEYS = ["overlay", "panel", "body", "close", "close_svg", "gallery", "gimg", "progress", "progress_fill", "arrows", "size_label",
              "size_strong", "guide", "size_row", "size_btn", "len_label", "len_btn", "color_head", "color_strong", "sw_row", "sw",
              "sw_inner", "more", "footer", "confirm", "confirm_text"]
EXTRA_PROPS = ["backdropFilter", "maxHeight", "maxWidth", "overflowY", "overscrollBehaviorY", "scrollbarWidth", "textDecorationLine",
               "textDecorationThickness", "textUnderlineOffset", "outlineStyle", "outlineWidth", "outlineColor", "outlineOffset", "transitionProperty",
               "transitionDuration", "transitionTimingFunction", "animationName", "animationDuration", "objectPosition", "pointerEvents", "visibility",
               "fill", "stroke", "strokeWidth", "fontStyle", "verticalAlign", "inset", "top", "right", "bottom", "left"]
PROPS = list(dict.fromkeys(H.STYLE_PROPS + EXTRA_PROPS))

OUT = {"site": SITE, "vp": VP, "t0": time.strftime("%Y-%m-%d %H:%M:%S"), "states": {}, "log": [], "blocked": []}


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    OUT["log"].append(s)


async def measure(pg, keys, all_keys=("slot", "empty", "filled", "size_btn", "len_btn", "sw", "gimg", "plus", "stext")):
    res = {}
    for k in keys:
        sel = S.get(k)
        if not sel:
            continue
        try:
            r = await H.styles(pg, [sel], PROPS, all_matches=k in all_keys)
            v = r[sel]
            if isinstance(v, list):
                v = v[:9]
            res[k] = v
        except Exception as e:
            res[k] = "ERR %s" % e
    return res


async def anims(pg, sels):
    return await pg.evaluate("""(sels) => { const o = {};
      for (const s of sels) { const el = document.querySelector(s); if (!el) continue;
        o[s] = el.getAnimations().map(a => { const t = a.effect.getTiming(); return {type: a.constructor.name, prop: a.transitionProperty || a.animationName, dur: t.duration, delay: t.delay, easing: t.easing, iters: t.iterations, state: a.playState}; }); }
      return o; }""", sels)


async def click_js(pg, js, what):
    try:
        r = await pg.evaluate(js)
        log("click", what, "->", r)
        return r
    except Exception as e:
        log("click FAIL", what, e)
        return None


async def popup_state(pg, name, tier):
    key = "%s_t%d" % (name, tier)
    st = {"popup": await measure(pg, POPUP_KEYS)}
    st["tree"] = await C.tree(pg, S["panel"], 260, 16)
    st["scroll"] = await pg.evaluate("""([b]) => { const el = document.querySelector(b); return el ? {sh: el.scrollHeight, ch: el.clientHeight, st: el.scrollTop} : null; }""", [S["body"]])
    st["texts"] = await pg.evaluate("""(m) => { const o = {}; for (const [k, s] of Object.entries(m)) { const el = document.querySelector(s); o[k] = el ? (el.innerText || el.textContent || '').trim().replace(/\\s+/g, ' ').slice(0, 80) : null; } return o; }""",
                                    {k: S[k] for k in ["size_label", "size_strong", "color_head", "color_strong", "confirm_text", "guide"] if k in S})
    st["checked"] = await pg.evaluate("""([ov]) => { const o = document.querySelector(ov); if (!o) return null;
       const q = [...o.querySelectorAll('input:checked, [aria-checked=true]')].map(e => (e.value || e.getAttribute('data-pk-sw') || e.getAttribute('data-pk-size') || e.getAttribute('data-pk-len') || e.getAttribute('aria-label') || '').slice(0, 40));
       return q; }""", [S["overlay"]])
    # what is on top at the header strip / backdrop, and where focus went
    st["top"] = await pg.evaluate("""([ov]) => { const o = document.querySelector(ov); const out = {};
       for (const [k, y] of [['y12', 12], ['y40', 40], ['y100', 100]]) { const e = document.elementFromPoint(innerWidth / 2, y);
         let z = [], p = e; while (p && p !== document.documentElement) { const cs = getComputedStyle(p); if (cs.zIndex !== 'auto' || cs.position === 'fixed' || cs.position === 'sticky') z.push((p.tagName + '.' + String(p.className).split(' ')[0]).slice(0, 40) + ' z=' + cs.zIndex + ' ' + cs.position); p = p.parentElement; }
         out[k] = {el: e ? (e.tagName + '.' + String(e.className).slice(0, 60)) : null, inOverlay: !!(e && o && o.contains(e)), chain: z.slice(0, 5)}; }
       const a = document.activeElement; out.active = a ? (a.tagName + '.' + String(a.className).slice(0, 50)) : null;
       out.focusVisible = a ? a.matches(':focus-visible') : null; out.activeOutline = a ? getComputedStyle(a).outline : null;
       out.overlayZ = o ? getComputedStyle(o).zIndex : null;
       return out; }""", [S["overlay"]])
    OUT["states"][key] = st
    await H.page_shot(pg, "popup/%s_%s_%s" % (SITE, VP, key))
    try:
        await pg.locator(S["panel"]).first.screenshot(path=os.path.join(H.SHOTS, "popup", "%s_%s_%s_sheet.png" % (SITE, VP, key)))
    except Exception as e:
        log("sheet shot fail", e)
    log("state", key, json.dumps(st["texts"]), "scroll", st["scroll"], "checked", st["checked"])


async def builder_state(pg, name, tier):
    key = "%s_t%d" % (name, tier)
    await H.sweep(pg)
    await unlock(pg, "before " + name)
    await H.to(pg, S["builder"])
    st = {"builder": await measure(pg, BUILDER_KEYS), "slots": await measure(pg, SLOT_KEYS)}
    st["tree"] = await C.tree(pg, S["builder"], 160, 12)
    st["slot_html"] = await pg.evaluate("""([s]) => [...document.querySelectorAll(s)].slice(0, 2).map(e => e.outerHTML.replace(/<svg[\\s\\S]*?<\\/svg>/g, '<svg/>').replace(/\\s+/g, ' ').slice(0, 900))""", [S["slot"]])
    OUT["states"][key] = st
    try:
        await H.shot(pg, S["builder"], "popup/%s_%s_%s" % (SITE, VP, key), pad=8)
    except Exception as e:
        log("padded builder shot failed", str(e)[:80], "-> element screenshot")
        await pg.locator(S["builder"]).first.screenshot(path=os.path.join(H.SHOTS, "popup", "%s_%s_%s.png" % (SITE, VP, key)))
    log("state", key, "count", (st["builder"].get("count") or {}).get("text"), "grid", (st["builder"].get("grid") or {}).get("gridTemplateColumns"))


UNLOCK_JS = """() => { const h = document.documentElement, b = document.body, was = b.getAttribute('style');
    h.classList.remove('clc-modal-open'); h.style.scrollBehavior = 'auto';
    ['position', 'top', 'left', 'right', 'width', 'overflow'].forEach(p => b.style.removeProperty(p));
    const inert = [...document.querySelectorAll('[inert]')].filter(e => !e.closest('.clx-pk-sheet, [data-fs-overlay]'));
    inert.forEach(e => e.removeAttribute('inert'));
    return {was, inertRemoved: inert.map(e => e.tagName + '.' + String(e.className).slice(0, 40))}; }"""


async def unlock(pg, why):
    """Hidden-not-closed capture/promo modals leave body{position:fixed} and [inert] on the page; a shopper
    who closes them never sees either. Clear them (never the widgets' own overlays)."""
    r = await pg.evaluate(UNLOCK_JS)
    if r.get("was") or r.get("inertRemoved"):
        log("unlock", why, r)
    return r


async def open_slot(pg, which, tier):
    sel = S["empty"] if which == "empty" else S["filled"]
    await H.sweep(pg)                      # late promo modals (TC) - popup is closed here, so the sweep is safe
    await unlock(pg, "before open " + which)
    await H.to(pg, sel)
    hit = await pg.evaluate("""([s]) => { const el = document.querySelector(s); const r = el.getBoundingClientRect(); const h = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
        return {rect: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)], hitOk: !!(h && (h === el || el.contains(h))), hit: h ? h.tagName + '.' + String(h.className).slice(0, 40) : null}; }""", [sel])
    OUT.setdefault("hit", {})["%s_t%d_%d" % (which, tier, len(OUT.get("hit", {})))] = hit
    log("hit", which, hit)
    # a REAL pointer click (focus-visible heuristics differ from el.click())
    try:
        await pg.locator(sel).first.click(timeout=8000)
    except Exception as e:
        log("real click failed on", sel, str(e)[:120], "-> JS click")
        await pg.evaluate("([s]) => document.querySelector(s).click()", [sel])
    t = await pg.evaluate("""async ([s, ov, pn]) => {
        await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
        const grab = q => { const e = document.querySelector(q); return e ? e.getAnimations().map(a => { const t = a.effect.getTiming(); return {prop: a.transitionProperty || a.animationName, dur: t.duration, delay: t.delay, easing: t.easing}; }) : null; };
        return {overlay: grab(ov), panel: grab(pn), body: {ov: getComputedStyle(document.body).overflow, style: document.body.getAttribute('style'), htmlOv: getComputedStyle(document.documentElement).overflow}};
      }""", [sel, S["overlay"], S["panel"]])
    OUT.setdefault("transitions", {})["open_%s_t%d" % (which, tier)] = t
    log("open", which, json.dumps(t)[:600])
    await C.wait_anim(pg, S["overlay"])
    await pg.wait_for_timeout(1500)   # gallery images


async def close_popup(pg, tier, tag):
    try:
        await pg.locator(S["close"]).first.click(timeout=8000)
    except Exception as e:
        log("real close click failed", str(e)[:120], "-> JS click")
        await pg.evaluate("([s]) => document.querySelector(s).click()", [S["close"]])
    t = await pg.evaluate("""async ([c, ov, pn]) => {
        await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
        const grab = q => { const e = document.querySelector(q); return e ? e.getAnimations().map(a => { const t = a.effect.getTiming(); return {prop: a.transitionProperty || a.animationName, dur: t.duration, delay: t.delay, easing: t.easing}; }) : null; };
        return {overlay: grab(ov), panel: grab(pn), open: document.querySelector(ov).getAttribute('data-open')};
      }""", [S["close"], S["overlay"], S["panel"]])
    OUT.setdefault("transitions", {})["close_%s_t%d" % (tag, tier)] = t
    log("close", json.dumps(t)[:400])
    await C.wait_anim(pg, S["overlay"])
    await pg.wait_for_timeout(300)
    after = await pg.evaluate("() => ({ov: getComputedStyle(document.body).overflow, style: document.body.getAttribute('style')})")
    OUT["transitions"]["close_%s_t%d" % (tag, tier)]["body_after"] = after


async def scroll_lock(pg, tier):
    y0 = await pg.evaluate("() => scrollY")
    await pg.mouse.move(H.VIEWPORTS[VP]["viewport"]["width"] / 2, 40)
    await pg.mouse.wheel(0, 600)
    await pg.wait_for_timeout(700)
    y1 = await pg.evaluate("() => scrollY")
    # inner scroll of the sheet body (wheel over the sheet)
    b = await pg.locator(S["body"]).first.bounding_box()
    inner0 = await pg.evaluate("([s]) => document.querySelector(s).scrollTop", [S["body"]])
    if b:
        await pg.mouse.move(b["x"] + b["width"] / 2, b["y"] + min(b["height"] - 10, 300))
        await pg.mouse.wheel(0, 600)
        await pg.wait_for_timeout(700)
    inner1 = await pg.evaluate("([s]) => document.querySelector(s).scrollTop", [S["body"]])
    y2 = await pg.evaluate("() => scrollY")
    # scroll the inner back
    await pg.evaluate("([s]) => { document.querySelector(s).scrollTop = 0; }", [S["body"]])
    OUT.setdefault("scroll_lock", {})["t%d" % tier] = {"page_y_before": y0, "after_wheel_on_backdrop": y1, "sheet_scrollTop_before": inner0,
                                                       "sheet_scrollTop_after_wheel": inner1, "page_y_after_wheel_on_sheet": y2}
    log("scroll lock", OUT["scroll_lock"]["t%d" % tier])


# ---------------------------------------------------------------- site actions
async def pick_main_size(pg, size="M"):
    if TC:
        return await click_js(pg, """() => { const i = [...document.querySelectorAll('input[type=radio]')].find(i => i.value === '%s' && /size/i.test(i.name) && !i.closest('t-custom-pack'));
            if (!i) return 'none'; (i.labels && i.labels[0] ? i.labels[0] : i).click(); return 'ok ' + i.checked; }""" % size, "main size " + size)
    return await click_js(pg, """() => { const b = [...document.querySelectorAll('.pdp-option-selector[data-option-value="%s"]')].find(b => !b.closest('.clx-pk-sheet'));
        if (!b) return 'none'; b.click(); return 'ok'; }""" % size, "main size " + size)


async def set_tier(pg, tier):
    if TC:
        return
    await click_js(pg, """() => { const l = document.querySelector('label[for^="clx-pk-t%d-"]'); if (!l) return 'none'; l.click(); return 'ok'; }""" % tier, "tier %d" % tier)
    await pg.wait_for_timeout(500)


async def byo(pg):
    await H.to(pg, S["tiles"])
    return await click_js(pg, "() => { const b = document.querySelector('%s'); if (!b) return 'none'; b.click(); return 'ok'; }" % ("[data-tcp-byo]" if TC else "[data-pk-byo]"), "custom pack tile")


async def customize_first(pg):
    await H.to(pg, S["tiles"])
    return await click_js(pg, "() => { const b = document.querySelector('%s'); if (!b) return 'none'; b.click(); return 'ok'; }" % ("[data-tcp-edit]" if TC else "[data-pk-edit]"), "customize first tile")


async def popup_pick(pg, size="M"):
    """Pick a colour different from the current one (3rd visible swatch, or 4th if that is current) and a size."""
    if TC:
        r = await click_js(pg, """() => { const sw = [...document.querySelectorAll('t-custom-pack .t-custom-pack__fs-body .liquid-pdp__product-color-swatch')].filter(l => l.offsetParent);
            const cur = sw.findIndex(l => l.querySelector('input:checked')); const pick = sw[cur === 2 ? 3 : 2]; if (!pick) return 'no swatch'; pick.click(); return 'colour ' + pick.getAttribute('aria-label'); }""", "popup colour")
        await pg.wait_for_timeout(1500)
        r2 = await click_js(pg, """() => { const l = [...document.querySelectorAll('t-custom-pack .t-custom-pack__fs-body .liquid-pdp__variant-selector-buttons label')].find(l => l.textContent.trim() === '%s'); if (!l) return 'no size'; l.click(); return 'size ok'; }""" % size, "popup size")
    else:
        r = await click_js(pg, """() => { const sw = [...document.querySelectorAll('.clx-pk-sheet .clx-pk__sw')].filter(b => b.offsetParent && !b.classList.contains('is-off'));
            const cur = sw.findIndex(b => b.getAttribute('aria-checked') === 'true'); const pick = sw[cur === 2 ? 3 : 2]; if (!pick) return 'no swatch'; pick.click(); return 'colour ' + pick.getAttribute('data-pk-sw'); }""", "popup colour")
        await pg.wait_for_timeout(1500)
        r2 = await click_js(pg, """() => { const b = document.querySelector('.clx-pk-sheet [data-pk-size="%s"]'); if (!b) return 'no size'; b.click(); return 'size ok'; }""" % size, "popup size")
    await pg.wait_for_timeout(1200)


async def hover_shots(pg, tier):
    if VP != "d":
        return
    for which in ("filled", "empty"):
        sel = S[which]
        if not await pg.locator(sel).count():
            continue
        await H.to(pg, sel)
        try:
            await pg.locator(sel).first.hover(timeout=8000)
        except Exception as e:
            log("hover failed", which, str(e)[:100])
            continue
        await pg.wait_for_timeout(400)
        OUT["states"]["hover_%s_t%d" % (which, tier)] = await measure(pg, ["slot", which, "shover", "plus"], all_keys=())
        await H.shot(pg, S["builder"], "popup/%s_%s_hover_%s_t%d" % (SITE, VP, which, tier), pad=8)
        await pg.mouse.move(5, 5)
        await pg.wait_for_timeout(300)


async def main():
    async with H.session() as s:
        pg = await s.open(SITE, VP)

        async def block(route):
            OUT["blocked"].append(route.request.method + " " + route.request.url)
            await route.abort()
        await pg.route("**/cart/add*", block)
        await pg.route("**/cart/add.js*", block)
        await pg.route(lambda u: ("/checkouts/" in u or u.rstrip("/").endswith("/checkout")) and ("trueclassictees.com" in u or "celestelamour.com" in u), block)

        # Celeste's capture modal (hidden by the harness sweep) leaves html.clc-modal-open + body{position:fixed}
        OUT["unlock"] = await pg.evaluate("""() => { const h = document.documentElement, b = document.body, was = b.getAttribute('style');
            h.classList.remove('clc-modal-open'); ['position', 'top', 'left', 'right', 'width', 'overflow'].forEach(p => b.style.removeProperty(p));
            const sb = getComputedStyle(h).scrollBehavior; h.style.scrollBehavior = 'auto';
            return {was, now: b.getAttribute('style'), bodyPos: getComputedStyle(b).position, docH: document.documentElement.scrollHeight, scrollBehaviorWas: sb}; }""")
        log("unlock", OUT["unlock"])
        OUT["unlock_inert"] = await unlock(pg, "after open")
        OUT["env"] = await pg.evaluate("""() => ({w: innerWidth, h: innerHeight, dpr: devicePixelRatio, rootFont: getComputedStyle(document.documentElement).fontSize,
            bodyFont: getComputedStyle(document.body).fontSize + ' / ' + getComputedStyle(document.body).lineHeight + ' / ' + getComputedStyle(document.body).fontFamily.slice(0, 40),
            theme: window.Shopify && Shopify.theme ? Shopify.theme.id : null})""")
        log("env", OUT["env"])
        for tier in TIERS:
            await set_tier(pg, tier)
            if tier != TIERS[0] and not TC:
                pass
            # ---------------- empty builder + add popup (no size yet on first tier)
            await byo(pg)
            await pg.wait_for_timeout(900)
            await builder_state(pg, "builder_empty", tier)
            await open_slot(pg, "empty", tier)
            await popup_state(pg, "popup_add_nosize" if tier == TIERS[0] else "popup_add", tier)
            await scroll_lock(pg, tier)
            await popup_pick(pg)
            await popup_state(pg, "popup_add_picked", tier)
            await close_popup(pg, tier, "add")
            if tier == TIERS[0]:
                await pick_main_size(pg, "M")
                await pg.wait_for_timeout(1500)
            # ---------------- pre-filled builder + edit popup
            await customize_first(pg)
            await pg.wait_for_timeout(1200)
            await builder_state(pg, "builder_filled", tier)
            await hover_shots(pg, tier)
            await open_slot(pg, "filled", tier)
            await popup_state(pg, "popup_edit", tier)
            await close_popup(pg, tier, "edit")
            # ---------------- add mode AFTER a main size is chosen (and after an edit): preselection check
            await byo(pg)
            await pg.wait_for_timeout(900)
            await open_slot(pg, "empty", tier)
            await popup_state(pg, "popup_add_sized", tier)
            await close_popup(pg, tier, "add2")
        log("blocked requests:", OUT["blocked"])
        C.save_json(OUT, "m_%s_%s" % (SITE, VP))

asyncio.run(main())
