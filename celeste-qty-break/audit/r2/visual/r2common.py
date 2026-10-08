"""Round-2 visual audit helpers (area: r2visual). Read-only: no Shopify writes, no add to cart.

Uses audit/harness.py (its session, viewports, URLs, popup sweep and the dev-theme guard). open_init() is
harness.open() plus an init script (the entrance-animation sampler must run from the first paint).
"""
import asyncio, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
AUDIT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, AUDIT)
import harness as H

AREA = "r2visual"
SHOT_DIR = os.path.join(H.SHOTS, AREA)
DATA_DIR = os.path.join(H.ROOT, "data", AREA)
os.makedirs(SHOT_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)

# ------------------------------------------------------------------ entrance-animation sampler
ANIM_INIT = r"""(() => {
  const T0 = performance.now();
  const A = window.__r2anim = {log: [], marks: []};
  const pick = () => {
    const tc = [...document.querySelectorAll('product-colors')].find(p => !p.closest('t-custom-pack'));
    return {
      'tiers': document.querySelector('.clx-pk__qty') || document.querySelector('product-pack-selector'),
      'colors': document.querySelector('.clx-pk__colors') || tc,
      'bundle': document.querySelector('.clx-pk__bundle-inner') || document.querySelector('.t-custom-pack__inner'),
      'price': document.querySelector('.clx-pk__price-row') || document.querySelector('.liquid-pdp__price-row')
    };
  };
  const last = {};
  A.gaps = []; let prevT = null;
  const tick = () => {
    const t = Math.round(performance.now() - T0);
    if (prevT !== null && t - prevT > 90 && A.gaps.length < 400) A.gaps.push([prevT, t - prevT]);   // main thread busy
    prevT = t;
    const els = pick();
    for (const [k, el] of Object.entries(els)) {
      if (!el) continue;
      const cs = getComputedStyle(el), r = el.getBoundingClientRect();
      const m = cs.transform && cs.transform !== 'none' ? cs.transform.match(/matrix\(([^)]+)\)/) : null;
      const ty = m ? Math.round(parseFloat(m[1].split(',')[5]) * 10) / 10 : 0;
      const cls = String(el.className || '');
      const v = [Math.round(parseFloat(cs.opacity) * 100) / 100, ty, /is-visible/.test(cls) ? 1 : 0, (r.top < innerHeight && r.bottom > 0 && r.height > 0) ? 1 : 0, cs.display === 'none' ? 0 : 1].join('|');
      if (last[k] !== v) { last[k] = v; A.log.push([t, k, v]); }
    }
    if (A.log.length < 6000 && t < 180000) setTimeout(tick, 25);
  };
  A.mark = (name) => A.marks.push([Math.round(performance.now() - T0), name]);
  A.now = () => Math.round(performance.now() - T0);
  document.addEventListener('DOMContentLoaded', () => { A.dcl = Math.round(performance.now() - T0); tick(); });
})();"""


async def open_init(s, site, vp, init_js=ANIM_INIT, wait_ms=5000):
    """harness.Session.open() with an init script registered before navigation."""
    if s.browser is None:
        s.browser = await s.pw.chromium.launch(headless=True)
    opts = dict(H.VIEWPORTS[vp])
    if site in ("us", "sc"):
        # same as harness.Session.open(): every Celeste storefront run carries the CelesteQAbot token (never strip it)
        opts["user_agent"] = opts["user_agent"] + " " + H.QA_UA_TOKEN
    ctx = await s.browser.new_context(**opts)
    s.contexts.append(ctx)
    if init_js:
        await ctx.add_init_script(init_js)
    pg = await ctx.new_page()
    await pg.goto(H.URLS[site], wait_until="domcontentloaded", timeout=90000)
    await pg.wait_for_timeout(wait_ms)
    await pg.evaluate("() => document.fonts && document.fonts.ready")
    if site in ("us", "sc"):
        tid = await pg.evaluate("() => window.Shopify && Shopify.theme && Shopify.theme.id")
        if tid != H.DEV_THEME:
            raise RuntimeError("Celeste page is on theme %r, not the dev theme %d - refusing" % (tid, H.DEV_THEME))
        ua = await pg.evaluate("() => navigator.userAgent")
        if "CelesteQAbot" not in ua:
            raise RuntimeError("Celeste page opened without the CelesteQAbot UA token - refusing")
    await H.sweep(pg)
    await pg.wait_for_timeout(1500)
    await H.sweep(pg)
    return pg


UNLOCK_JS = """() => { const h = document.documentElement, b = document.body, was = b.getAttribute('style');
    h.classList.remove('clc-modal-open'); h.style.scrollBehavior = 'auto';
    ['position', 'top', 'left', 'right', 'width', 'overflow'].forEach(p => b.style.removeProperty(p));
    const inert = [...document.querySelectorAll('[inert]')].filter(e => !e.closest('.clx-pk-sheet, [data-fs-overlay]'));
    inert.forEach(e => e.removeAttribute('inert'));
    return {was, inertRemoved: inert.length}; }"""


async def unlock(pg):
    return await pg.evaluate(UNLOCK_JS)


# ------------------------------------------------------------------ measurement
PROPS = ["display", "position", "width", "height", "paddingTop", "paddingRight", "paddingBottom", "paddingLeft",
         "marginTop", "marginRight", "marginBottom", "marginLeft", "gap", "rowGap", "columnGap", "gridTemplateColumns",
         "flexDirection", "alignItems", "justifyContent", "fontFamily", "fontSize", "fontWeight", "lineHeight",
         "letterSpacing", "textTransform", "textDecorationLine", "textUnderlineOffset", "color", "backgroundColor",
         "backgroundImage", "borderTopWidth", "borderTopStyle", "borderTopColor", "borderBottomWidth", "borderLeftWidth",
         "borderRadius", "outlineStyle", "outlineWidth", "outlineColor", "outlineOffset", "opacity", "transform",
         "transformOrigin", "zIndex", "whiteSpace", "objectFit", "objectPosition", "aspectRatio", "textRendering",
         "cursor", "top", "right", "bottom", "left", "boxShadow", "animationName", "animationDuration",
         "transitionProperty", "transitionDuration", "overflowX", "pointerEvents", "visibility", "stroke", "strokeWidth",
         "fill", "verticalAlign", "textAlign"]

MEASURE_JS = r"""([map, props]) => {
  const R = v => Math.round(v * 10) / 10;
  const out = {};
  for (const [k, spec] of Object.entries(map)) {
    const sel = Array.isArray(spec) ? spec[0] : spec, all = Array.isArray(spec) ? !!spec[1] : false;
    let els;
    try { els = [...document.querySelectorAll(sel)]; } catch (e) { out[k] = 'BAD SELECTOR ' + sel; continue; }
    els = els.filter(el => { const cs = getComputedStyle(el); const r = el.getBoundingClientRect(); return cs.display !== 'none' && (r.width > 0 || r.height > 0); });
    const res = (all ? els.slice(0, 12) : els.slice(0, 1)).map(el => {
      const cs = getComputedStyle(el), r = el.getBoundingClientRect();
      const o = {r: [R(r.x), R(r.y), R(r.width), R(r.height)], t: (el.innerText || el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 70)};
      for (const p of props) o[p] = cs[p];
      o.tap = cs.getPropertyValue('-webkit-tap-highlight-color');
      try { const rg = document.createRange(); rg.selectNodeContents(el); const rr = rg.getBoundingClientRect(); o.tw = R(rr.width); o.th = R(rr.height); } catch (e) {}
      o.cls = String(el.className && el.className.baseVal !== undefined ? el.className.baseVal : el.className || '').slice(0, 90);
      if (el.tagName === 'IMG') o.img = {nw: el.naturalWidth, nh: el.naturalHeight, src: (el.currentSrc || el.src || '').slice(0, 140)};
      if (el.hasAttribute && el.hasAttribute('title')) o.title = el.getAttribute('title');
      if (el.getAttribute && el.getAttribute('translate')) o.translate = el.getAttribute('translate');
      return o;
    });
    out[k] = all ? res : (res[0] || null);
  }
  return out;
}"""


async def measure(pg, mp, props=None):
    return await pg.evaluate(MEASURE_JS, [mp, props or PROPS])


TEXTW_JS = r"""(map) => {
  const out = {};
  for (const [k, sel] of Object.entries(map)) {
    const el = [...document.querySelectorAll(sel)].find(e => { const r = e.getBoundingClientRect(); return r.width > 0 && getComputedStyle(e).display !== 'none'; });
    if (!el) { out[k] = null; continue; }
    const rg = document.createRange(); rg.selectNodeContents(el); const rr = rg.getBoundingClientRect(); const cs = getComputedStyle(el);
    out[k] = {txt: (el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 50), w: Math.round(rr.width * 10) / 10, h: Math.round(rr.height * 10) / 10,
              fs: cs.fontSize, fw: cs.fontWeight, lh: cs.lineHeight, ls: cs.letterSpacing, tt: cs.textTransform, ff: cs.fontFamily.slice(0, 30)};
  }
  return out;
}"""


async def textw(pg, mp):
    return await pg.evaluate(TEXTW_JS, mp)


# ------------------------------------------------------------------ chrome hiding / forced visibility
HIDE_CHROME_JS = r"""([keep, on]) => {
  // one stylesheet + one class on <html>; the fixed/sticky list is marked once per page and refreshed every 20s
  if (!document.getElementById('r2-hide-style')) {
    const st = document.createElement('style'); st.id = 'r2-hide-style';
    st.textContent = 'html.r2-hide [data-r2-hid]{visibility:hidden!important}';
    document.head.appendChild(st);
  }
  if (on && (!window.__r2hidT || Date.now() - window.__r2hidT > 20000)) {
    window.__r2hidT = Date.now();
    const W = document.querySelector('.clx-pk') || document.querySelector('product-info') || document.body;
    const all = document.body.getElementsByTagName('*');
    for (let i = 0; i < all.length; i++) {
      const el = all[i];
      if (el.hasAttribute('data-r2-hid')) continue;
      const pos = getComputedStyle(el).position;
      if (pos !== 'fixed' && pos !== 'sticky') continue;
      if (el.closest(keep) || el.contains(W)) continue;
      el.setAttribute('data-r2-hid', '1');
    }
  }
  document.documentElement.classList.toggle('r2-hide', !!on);
  return document.querySelectorAll('[data-r2-hid]').length;
}"""

KEEP = H.KEEP + ", .t-custom-pack__fs-overlay"


async def ev(pg, js, arg=None, t=20):
    """page.evaluate with a timeout (a busy third-party page must not hang the run)."""
    if arg is None:
        return await asyncio.wait_for(pg.evaluate(js), t)
    return await asyncio.wait_for(pg.evaluate(js, arg), t)


KILL_JS = r"""(keep) => {
  // Late marketing overlays (TC's timed "FALL SALE" email modal) that the harness sweep misses. Probe five points; for the
  // element hit, walk its ancestry (through shadow roots); if the chain has a position:fixed node and ANY node in the chain
  // covers >=40% of the viewport (the fixed wrapper itself can be 0x0 with an overflowing iframe inside), hide the
  // outermost fixed node - never the widget, its popups, or an ancestor of the widget.
  const W = document.querySelector('.clx-pk') || document.querySelector('product-info');
  const out = {hidden: [], chains: []};
  // marketing popup roots that render inside shadow roots (TC: Recart's #recart-popup-root) - hide outright
  for (const r of document.querySelectorAll('#recart-popup-root, [id*="popup-root"], #attentive_overlay, iframe#attentive_creative')) {
    if (r.closest(keep) || (W && r.contains(W)) || r.getAttribute('data-audit-hidden') === '2') continue;
    r.style.setProperty('display', 'none', 'important'); r.setAttribute('data-audit-hidden', '2');
    out.hidden.push((r.tagName + '#' + (r.id || '')).slice(0, 60));
  }
  const deepHit = (x, y) => { let e = document.elementFromPoint(x, y);
    for (let i = 0; i < 6 && e && e.shadowRoot; i++) { const inner = e.shadowRoot.elementFromPoint(x, y); if (!inner || inner === e) break; e = inner; }
    return e; };
  const pts = [[innerWidth / 2, innerHeight / 2], [innerWidth / 2, innerHeight * 0.25], [innerWidth / 2, innerHeight * 0.75], [12, innerHeight / 2], [innerWidth - 12, innerHeight / 2]];
  const VA = innerWidth * innerHeight;
  for (let pass = 0; pass < 4; pass++) {
    let any = false;
    for (const [x, y] of pts) {
      const el = deepHit(x, y);
      if (!el || (el.closest && el.closest(keep))) continue;
      const chain = []; let p = el;
      while (p && p !== document.body && p !== document.documentElement) {
        if (p.nodeType === 1) { const cs = getComputedStyle(p); const r = p.getBoundingClientRect(); chain.push({p, pos: cs.position, area: r.width * r.height}); }
        p = p.parentElement || (p.getRootNode && p.getRootNode() !== document && p.getRootNode().host) || null;
      }
      const fixed = chain.filter(c => c.pos === 'fixed');
      if (!fixed.length) continue;
      const outer = fixed[fixed.length - 1].p;
      if ((outer.closest && outer.closest(keep)) || (W && outer.contains(W))) continue;
      if (!chain.some(c => c.area >= VA * 0.4)) continue;
      out.chains.push(chain.slice(0, 5).map(c => (c.p.tagName + '#' + (c.p.id || '') + '.' + String(c.p.className || '').slice(0, 30) + ' ' + c.pos + ' ' + Math.round(100 * c.area / VA) + '%').slice(0, 100)));
      outer.style.setProperty('display', 'none', 'important'); outer.setAttribute('data-audit-hidden', '2');
      out.hidden.push((outer.tagName + '#' + (outer.id || '') + '.' + String(outer.className || '')).slice(0, 90)); any = true;
    }
    if (!any) break;
  }
  if (!out.hidden.length) return null;
  if (!document.querySelector('.clx-pk-sheet[data-open="true"], .t-custom-pack__fs-overlay[data-open="true"]')) {
    document.documentElement.style.removeProperty('overflow'); document.body.style.removeProperty('overflow');
  }
  return out;
}"""


KILL_KEEP = ".clx-pk, .clx-pk-sheet, t-custom-pack, product-pack-selector, product-colors"   # NOT the harness list: it keeps [class*='pdp-modal']


async def kill_overlays(pg):
    try:
        return await ev(pg, KILL_JS, KILL_KEEP, 20)
    except Exception:
        return None


async def hide_chrome(pg, on=True):
    try:
        return await ev(pg, HIDE_CHROME_JS, [KEEP, on], 25)
    except Exception:
        return -1


VIS_JS = r"""(force) => {
  const els = [...document.querySelectorAll('.clx-pk-anim, .anim-slide-up')].filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && getComputedStyle(e).display !== 'none'; });
  const pending = els.filter(e => !e.classList.contains('is-visible')).map(e => (e.tagName + '.' + String(e.className)).slice(0, 70));
  if (force) els.forEach(e => e.classList.add('is-visible'));
  return pending;
}"""


async def visible(pg, force=False):
    return await pg.evaluate(VIS_JS, force)


# ------------------------------------------------------------------ region screenshots
RECT_JS = r"""(sels) => {
  let top = Infinity, bot = -Infinity, left = Infinity, right = -Infinity, found = [];
  for (const s of sels) {
    const el = [...document.querySelectorAll(s)].find(e => { const r = e.getBoundingClientRect(); return (r.width > 0 || r.height > 0) && getComputedStyle(e).display !== 'none'; });
    if (!el) continue;
    const r = el.getBoundingClientRect(); found.push(s);
    top = Math.min(top, r.top + scrollY); bot = Math.max(bot, r.bottom + scrollY); left = Math.min(left, r.left); right = Math.max(right, r.right);
  }
  return found.length ? {top, bot, left, right, found} : null;
}"""


async def region_shot(pg, sels, name, pad=10, extra_bottom=0, extra_top=0, scroll=True):
    try:
        return await _region_shot(pg, sels, name, pad, extra_bottom, extra_top, scroll)
    except Exception as e:
        print("region_shot failed", name, str(e)[:160])
        try:
            await hide_chrome(pg, False)
        except Exception:
            pass
        return None


async def _region_shot(pg, sels, name, pad=10, extra_bottom=0, extra_top=0, scroll=True):
    """Screenshot the union of the first visible match of each selector (document coords), with padding.
    Fixed/sticky page chrome (headers, sticky bars) is hidden for the shot. scroll=False keeps the page where it is
    (hover states: scrolling would move another element under the cursor)."""
    r = await ev(pg, RECT_JS, sels)
    if not r:
        return None
    vw = await ev(pg, "() => innerWidth")
    vh = await ev(pg, "() => innerHeight")
    top = r["top"] - pad - 14 - extra_top   # 14px room above for the tier badge / Top Seller pill
    h = (r["bot"] + pad + extra_bottom) - top
    left = max(0, r["left"] - pad)
    w = min(vw, r["right"] + pad) - left
    path = os.path.join(SHOT_DIR, name + ".png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    await hide_chrome(pg, True)
    try:
        if not scroll:
            sy = await ev(pg, "() => scrollY")
            y0 = max(0, top - sy)
            await pg.screenshot(path=path, clip={"x": left, "y": y0, "width": w, "height": min(h, vh - y0)})
        elif h <= vh - 4:
            # the page may still be smooth-scrolling on its own (TC's revealTCustomPack): re-check before shooting
            for attempt in range(4):
                y = max(0, top - (vh - h) / 2)
                await ev(pg, "(y) => window.scrollTo({top: y, behavior: 'instant'})", y)
                await pg.wait_for_timeout(250 + 350 * attempt)
                r = await ev(pg, RECT_JS, sels)
                top = r["top"] - pad - 14 - extra_top
                h = (r["bot"] + pad + extra_bottom) - top
                sy = await ev(pg, "() => scrollY")
                if top - sy >= 0 and top - sy + h <= vh:
                    break
            if top - sy >= 0 and top - sy + h <= vh:
                await pg.screenshot(path=path, clip={"x": left, "y": top - sy, "width": w, "height": h})
            else:   # the page is still moving on its own: shoot in document coordinates instead
                await pg.screenshot(path=path, full_page=True, clip={"x": left, "y": max(0, top), "width": w, "height": h})
        else:
            await pg.screenshot(path=path, full_page=True, clip={"x": left, "y": max(0, top), "width": w, "height": h})
    finally:
        await hide_chrome(pg, False)
    return path


async def _el_shot(pg, sel, name, pad=0):
    path = os.path.join(SHOT_DIR, name + ".png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    loc = pg.locator(sel).first
    box = await loc.bounding_box()
    if not box:
        return None
    if pad:
        await pg.screenshot(path=path, clip={"x": max(0, box["x"] - pad), "y": max(0, box["y"] - pad), "width": box["width"] + 2 * pad, "height": box["height"] + 2 * pad})
    else:
        await loc.screenshot(path=path)
    return path


async def _vp_shot(pg, name):
    path = os.path.join(SHOT_DIR, name + ".png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    await pg.screenshot(path=path)
    return path


async def el_shot(pg, sel, name, pad=0):
    try:
        return await _el_shot(pg, sel, name, pad)
    except Exception as e:
        print("el_shot failed", name, str(e)[:160])
        return None


async def vp_shot(pg, name):
    try:
        return await _vp_shot(pg, name)
    except Exception as e:
        print("vp_shot failed", name, str(e)[:160])
        return None


def dump(obj, name):
    path = os.path.join(DATA_DIR, name + ".json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
    return path


async def wait_anims(pg, sel, timeout=2500):
    """Wait until finite CSS animations/transitions on sel's subtree have finished."""
    await pg.evaluate("""async ([s, t]) => {
      const el = document.querySelector(s); if (!el) return;
      const t0 = performance.now();
      while (performance.now() - t0 < t) {
        const run = el.getAnimations({subtree: true}).filter(a => a.playState === 'running' && a.effect && a.effect.getTiming().iterations !== Infinity);
        if (!run.length) break;
        await new Promise(r => setTimeout(r, 50));
      }
    }""", [sel, timeout])
    await pg.wait_for_timeout(120)
