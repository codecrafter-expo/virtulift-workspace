"""Shared helpers for the round-2 buy-rows + typography re-check (TC vs Celeste clx-pk).
Read-only: nothing here clicks an add-to-cart control. Raw captures -> audit/shots/r2buy/, data -> audit/data/r2buy/."""
import asyncio, json, os, re, sys
sys.path.insert(0, r"C:/Users/keita/OneDrive/Desktop/celeste-qty-break/audit")
import harness as H

AUDIT = r"C:/Users/keita/OneDrive/Desktop/celeste-qty-break/audit"
RAW = os.path.join(AUDIT, "shots", "r2buy")
os.makedirs(RAW, exist_ok=True)

# ---------------------------------------------------------------- element maps
CL = {
    "row": ".clx-pk__price-row", "pd": ".clx-pk__pd", "top": ".clx-pk__pd-top",
    "per": ".clx-pk__per", "per_val": "[data-pk-per-val]", "per_lbl": ".clx-pk__per-label",
    "pi": ".clx-pk__pi", "was": "[data-pk-was]", "total": "[data-pk-total]",
    "dc": ".clx-pk__dc", "dc_content": ".clx-pk__dc-content", "dc_details": ".clx-pk__dc-details",
    "dc_name": ".clx-pk__dc-name", "dc_price": ".clx-pk__dc-details .clx-pk__dc-price", "dc_offer": ".clx-pk__dc-offer",
    "dc_btn": ".clx-pk__dc-btn", "dc_btn_price": ".clx-pk__dc-btn-price", "dc_btn_text": ".clx-pk__dc-btn-text",
    "dc_check": ".clx-pk__dc-check", "dc_status": ".clx-pk__dc-status",
    "ship": ".clx-pk__ship", "ship_text": ".clx-pk__ship-text", "ship_svg": ".clx-pk__ship-text svg",
    "ship_arrives": ".clx-pk__ship-text > pk-t > pk-t:first-child", "ship_date": ".clx-pk__ship-date",
    "ship_free": ".clx-pk__ship-free", "ship_free_svg": ".clx-pk__ship-free svg", "ship_free_txt": ".clx-pk__ship-free > pk-t",
    "buy": ".clx-pk__buy", "qtysel": ".clx-pk__qtysel select", "atc": ".clx-pk__atc",
    "save3": "[data-pk-save3]", "save6": "[data-pk-save6]",
}
CL = {k: (v if v.startswith("[data-pk-save") else ".clx-pk " + v) for k, v in CL.items()}
CL["save3"] = ".clx-pk [data-pk-save3]"; CL["save6"] = ".clx-pk [data-pk-save6]"

# TC: tag the live DOM once per state, then measure [data-r2=key]
TC_TAG_JS = r"""() => {
  document.querySelectorAll('[data-r2]').forEach(e => e.removeAttribute('data-r2'));
  const ROOT = document.querySelector('.liquid-pdp__ui') || document.querySelector('product-info') || document;
  const q = s => ROOT.querySelector(s);
  const tag = (el, k) => { if (el) el.setAttribute('data-r2', k); };
  const vis = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  tag(q('.liquid-pdp__price-row'), 'row'); tag(q('.pdp-price-and-discount'), 'pd'); tag(q('.pdp-price-and-discount__top'), 'top');
  const per = q('.pdp-price-and-discount__per-item-price'); tag(per, 'per');
  if (per) { tag([...per.children].find(c => !c.classList.contains('pdp-price-and-discount__per-item-label')), 'per_val');
             tag(per.querySelector('.pdp-price-and-discount__per-item-label'), 'per_lbl'); }
  const pi = q('.pdp-product-price-inner'); tag(pi, 'pi');
  if (pi) { [...pi.querySelectorAll('*')].filter(e => !e.children.length && /\$\d/.test(e.textContent) && vis(e)).forEach(e => {
      const st = getComputedStyle(e).textDecorationLine.includes('line-through') || !!e.closest('s,del');
      if (!document.querySelector(st ? '[data-r2=was]' : '[data-r2=total]')) tag(e, st ? 'was' : 'total'); }); }
  tag(q('.pdp-discount-code'), 'dc'); tag(q('.pdp-discount-code__content'), 'dc_content'); tag(q('.pdp-discount-code__details'), 'dc_details');
  tag(q('.pdp-discount-code__name'), 'dc_name'); tag(q('.pdp-discount-code__details .pdp-discount-code__price'), 'dc_price');
  tag(q('.pdp-discount-code__offer'), 'dc_offer'); tag(q('.pdp-discount-code__button'), 'dc_btn');
  tag(q('.pdp-discount-code__button-price'), 'dc_btn_price'); tag(q('.pdp-discount-code__button-text'), 'dc_btn_text');
  tag(q('.pdp-discount-code__button-check'), 'dc_check'); tag(q('.pdp-discount-code__status'), 'dc_status');
  const ship = q('.cart-summary__expected-shipping'); tag(ship, 'ship');
  const st = q('.expected-shipping__text'); tag(st, 'ship_text'); tag(st && st.querySelector('svg'), 'ship_svg');
  if (st) { const leaves = [...st.querySelectorAll('span,strong,b,p')].filter(e => !e.querySelector('span,strong,b') && (e.textContent || '').trim());
            tag(leaves.find(e => /^arrives/i.test(e.textContent.trim())), 'ship_arrives'); tag(leaves.find(e => /\d+\/\d+/.test(e.textContent)), 'ship_date'); }
  const sf = q('.expected-shipping__ships-free'); tag(sf, 'ship_free'); tag(sf && sf.querySelector('svg'), 'ship_free_svg');
  const sft = sf && [...sf.querySelectorAll('span')].find(e => /ships free/i.test(e.textContent)); if (sft) tag(sft, 'ship_free_txt');
  const bw = q('.liquid-pdp__builder-button-wrapper'); tag(bw, 'buy');
  if (bw) { tag(bw.querySelector('select'), 'qtysel');
            const bs = [...bw.querySelectorAll('button')].filter(vis).sort((a, b) => b.getBoundingClientRect().width - a.getBoundingClientRect().width);
            tag(bs[0], 'atc'); }
  const sk = document.querySelector('.liquid-pdp__sticky-add-to-cart'); tag(sk, 'sticky'); tag(sk && sk.querySelector('button'), 'sticky_btn');
  const lbls = [...document.querySelectorAll('product-pack-selector label, product-pack-selector .liquid-pdp__pack-selector-option')];
  return {tagged: [...document.querySelectorAll('[data-r2]')].map(e => e.getAttribute('data-r2'))};
}"""
TC = {k: "[data-r2=%s]" % k for k in ["row", "pd", "top", "per", "per_val", "per_lbl", "pi", "was", "total", "dc", "dc_content",
                                       "dc_details", "dc_name", "dc_price", "dc_offer", "dc_btn", "dc_btn_price", "dc_btn_text",
                                       "dc_check", "dc_status", "ship", "ship_text", "ship_svg", "ship_arrives", "ship_date",
                                       "ship_free", "ship_free_svg", "ship_free_txt", "buy", "qtysel", "atc", "sticky", "sticky_btn"]}

# ---------------------------------------------------------------- measuring
MEASURE_JS = r"""(map) => {
  const R = v => Math.round(v * 10) / 10;
  const out = {};
  for (const [k, sel] of Object.entries(map)) {
    const el = document.querySelector(sel);
    if (!el) { out[k] = null; continue; }
    const cs = getComputedStyle(el), r = el.getBoundingClientRect();
    const rg = document.createRange(); rg.selectNodeContents(el);
    const rects = [...rg.getClientRects()].filter(x => x.width > 0.5 && x.height > 0.5);
    const tops = []; rects.forEach(x => { if (!tops.some(t => Math.abs(t - x.top) < 3)) tops.push(x.top); });
    let eo = 1, n = el; while (n && n.nodeType === 1) { eo *= parseFloat(getComputedStyle(n).opacity); n = n.parentElement; }
    const tb = rg.getBoundingClientRect();
    out[k] = {x: R(r.x), y: R(r.y + scrollY), vy: R(r.y), w: R(r.width), h: R(r.height),
      text: (el.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 90), lines: tops.length, tw: R(tb.width),
      ff: cs.fontFamily.slice(0, 60), fs: cs.fontSize, fw: cs.fontWeight, lh: cs.lineHeight, ls: cs.letterSpacing, tt: cs.textTransform,
      tdl: cs.textDecorationLine, color: cs.color, bg: cs.backgroundColor, op: cs.opacity, effOp: Math.round(eo * 100) / 100,
      vis: cs.visibility, disp: cs.display, pe: cs.pointerEvents, cursor: cs.cursor, ws: cs.whiteSpace,
      bt: cs.borderTopWidth + ' ' + cs.borderTopStyle + ' ' + cs.borderTopColor, bb: cs.borderBottomWidth + ' ' + cs.borderBottomStyle + ' ' + cs.borderBottomColor,
      br: cs.borderRadius, pad: [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft].join(' '),
      mar: [cs.marginTop, cs.marginRight, cs.marginBottom, cs.marginLeft].join(' '), gap: cs.gap, flex: cs.flex, pos: cs.position,
      z: cs.zIndex, tr: cs.transition.slice(0, 80), anim: cs.animationName, transform: cs.transform, uo: cs.textUnderlineOffset,
      disabled: el.disabled === true, ariaDisabled: el.getAttribute('aria-disabled'), ariaBusy: el.getAttribute('aria-busy'),
      ariaHidden: el.getAttribute('aria-hidden'), dataState: el.getAttribute('data-state'), dataApplied: el.getAttribute('data-applied'),
      cls: (typeof el.className === 'string' ? el.className : (el.className && el.className.baseVal) || '').slice(0, 120)};
  }
  return out;
}"""

PSEUDO_JS = r"""([sel, which]) => { const el = document.querySelector(sel); if (!el) return null; const cs = getComputedStyle(el, which);
  return {content: cs.content, w: cs.width, h: cs.height, mis: cs.marginInlineStart, border: cs.borderTopWidth + ' ' + cs.borderTopStyle,
          anim: cs.animationName + ' ' + cs.animationDuration, disp: cs.display}; }"""


async def measure(pg, mp):
    return await pg.evaluate(MEASURE_JS, mp)


async def pseudo(pg, sel, which="::after"):
    return await pg.evaluate(PSEUDO_JS, [sel, which])


UNION_JS = r"""([sels, page]) => { let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (const s of sels) for (const el of document.querySelectorAll(s)) { const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) continue; const oy = page ? scrollY : 0;
    x0 = Math.min(x0, r.left); y0 = Math.min(y0, r.top + oy); x1 = Math.max(x1, r.right); y1 = Math.max(y1, r.bottom + oy); }
  return x0 < 1e9 ? {x: x0, y: y0, w: x1 - x0, h: y1 - y0} : null; }"""


async def region(pg, sels, name, pad=8, settle=900, center=True):
    """Viewport-clipped shot of the union of sels (scrolls the union to the middle first). Returns path or None."""
    vp = pg.viewport_size
    box = await pg.evaluate(UNION_JS, [sels, True])
    if not box:
        return None
    if center:
        await pg.evaluate("y => window.scrollTo({top: y, behavior: 'instant'})", max(0, box["y"] + box["h"] / 2 - vp["height"] / 2))
        await pg.wait_for_timeout(settle)
    b = await pg.evaluate(UNION_JS, [sels, False])
    if not b:
        return None
    x0, y0 = max(0, b["x"] - pad), max(0, b["y"] - pad)
    clip = {"x": x0, "y": y0, "width": min(vp["width"] - x0, b["w"] + 2 * pad), "height": min(vp["height"] - y0, b["h"] + 2 * pad)}
    path = os.path.join(RAW, name + ".png")
    return await _shot(pg, path, clip=clip)


async def _shot(pg, path, **kw):
    for attempt in range(3):
        try:
            await pg.screenshot(path=path, timeout=60000, **kw)
            return path
        except Exception as e:   # a busy machine can stall one frame; never lose the run over a picture
            if attempt == 2:
                return "FAILED: %r" % (str(e)[:120],)
            await pg.wait_for_timeout(1500)


async def vshot(pg, name):
    path = os.path.join(RAW, name + ".png")
    return await _shot(pg, path)


# ---------------------------------------------------------------- CDP
async def cdp(pg):
    c = await pg.context.new_cdp_session(pg)
    await c.send("DOM.enable")
    await c.send("CSS.enable")
    return c


async def force(c, selector, states):
    doc = await c.send("DOM.getDocument", {"depth": 0})
    q = await c.send("DOM.querySelector", {"nodeId": doc["root"]["nodeId"], "selector": selector})
    if not q.get("nodeId"):
        return False
    await c.send("CSS.forcePseudoState", {"nodeId": q["nodeId"], "forcedPseudoClasses": states})
    return True


async def platform_fonts(c, selector):
    doc = await c.send("DOM.getDocument", {"depth": -1})
    q = await c.send("DOM.querySelectorAll", {"nodeId": doc["root"]["nodeId"], "selector": selector})
    out = []
    for nid in q["nodeIds"]:
        try:
            pf = await c.send("CSS.getPlatformFontsForNode", {"nodeId": nid})
            out.append([(f["familyName"], f.get("glyphCount")) for f in pf["fonts"]])
        except Exception:
            out.append(None)
    return out


# ---------------------------------------------------------------- sticky bar
STICKY_STATE_JS = r"""([sel, btnSel, byClass]) => {
  const el = document.querySelector(sel); if (!el) return {exists: false};
  const cs = getComputedStyle(el), r = el.getBoundingClientRect(); const b = document.querySelector(btnSel);
  const shown = byClass ? (!el.classList.contains('hidden') && cs.display !== 'none' && r.height > 0) : (cs.display !== 'none' && cs.visibility !== 'hidden' && parseFloat(cs.opacity) > 0.5 && r.height > 0 && r.top < innerHeight && r.bottom > 0);
  const pts = []; if (shown && b) { const br = b.getBoundingClientRect();
    for (const fx of [0.03, 0.25, 0.5, 0.75, 0.97]) for (const fy of [0.2, 0.8]) { const x = br.left + br.width * fx, y = br.top + br.height * fy;
      const hit = document.elementFromPoint(x, y); pts.push({x: Math.round(x), y: Math.round(y), ok: !!(hit && (hit === b || b.contains(hit) || el.contains(hit))),
        hit: hit ? (hit.tagName + '.' + String(hit.className).slice(0, 40) + (hit.id ? '#' + hit.id.slice(0, 30) : '')) : null}); } }
  return {exists: true, shown, cls: String(el.className), disp: cs.display, vis: cs.visibility, op: cs.opacity, z: cs.zIndex,
          rect: [Math.round(r.x), Math.round(r.y * 10) / 10, Math.round(r.width * 10) / 10, Math.round(r.height * 10) / 10], scrollY: Math.round(scrollY), pts};
}"""


async def sticky_state(pg, sel, btn_sel, wait=700, by_class=False):
    await pg.wait_for_timeout(wait)
    return await pg.evaluate(STICKY_STATE_JS, [sel, btn_sel, by_class])


async def scroll_to(pg, y):
    await pg.evaluate("y => window.scrollTo({top: y, behavior: 'instant'})", y)


async def sticky_threshold(pg, sel, btn_sel, lo, hi, wait=700, tol=4, by_class=False):
    """Binary-search the smallest scrollY in (lo, hi] at which the bar shows (lo must be hidden, hi shown)."""
    await scroll_to(pg, lo); a = await sticky_state(pg, sel, btn_sel, wait, by_class)
    await scroll_to(pg, hi); b = await sticky_state(pg, sel, btn_sel, wait, by_class)
    if a.get("shown") or not b.get("shown"):
        return {"lo": lo, "hi": hi, "lo_shown": a.get("shown"), "hi_shown": b.get("shown"), "threshold": None}
    while hi - lo > tol:
        mid = (lo + hi) // 2
        await scroll_to(pg, mid); s = await sticky_state(pg, sel, btn_sel, wait, by_class)
        if s.get("shown"):
            hi = mid
        else:
            lo = mid
    return {"threshold": hi, "lo": lo}


RESTORE_SWEPT_JS = r"""(on) => { const els = [...document.querySelectorAll('[data-audit-hidden]')];
  els.forEach(e => { if (on) e.style.removeProperty('display'); else e.style.setProperty('display', 'none', 'important'); });
  return els.map(e => { const r = e.getBoundingClientRect(); return {tag: e.tagName, id: (e.id || '').slice(0, 40), cls: String(e.className).slice(0, 60),
     z: getComputedStyle(e).zIndex, disp: getComputedStyle(e).display, r: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]}; }); }"""

FIXED_BOTTOM_JS = r"""(band) => [...document.querySelectorAll('body *')].filter(e => { const c = getComputedStyle(e);
    if (c.position !== 'fixed' && c.position !== 'sticky') return false; if (c.display === 'none' || c.visibility === 'hidden' || parseFloat(c.opacity) === 0) return false;
    const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.bottom > innerHeight - band && r.top < innerHeight; })
  .map(e => { const r = e.getBoundingClientRect(); const c = getComputedStyle(e); return {tag: e.tagName, id: (e.id || '').slice(0, 50), cls: String(e.className).slice(0, 70), z: c.zIndex, pe: c.pointerEvents,
     r: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]}; })"""


# ---------------------------------------------------------------- misc
def money(c):
    return "$" + format(c / 100, ",.2f")


def money_trim(c):
    s = money(c)
    return s[:-3] if s.endswith(".00") else s


def after_code(c, pct=20):
    return c - (c * pct) // 100


def dump(obj, name):
    return H.dump(obj, "r2buy/" + name)
