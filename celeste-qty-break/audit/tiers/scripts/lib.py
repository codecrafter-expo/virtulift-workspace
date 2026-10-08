"""Shared measuring JS for the tiers audit (TC <product-pack-selector> vs Celeste .clx-pk__qty)."""
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
import harness as H  # noqa: E402

PROPS = ["display", "position", "boxSizing", "top", "right", "bottom", "left", "width", "height", "minHeight",
         "maxHeight", "minWidth", "flexGrow", "flexShrink", "flexBasis", "paddingTop", "paddingRight",
         "paddingBottom", "paddingLeft", "marginTop", "marginRight", "marginBottom", "marginLeft", "gap",
         "rowGap", "columnGap", "flexDirection", "flexWrap", "alignItems", "justifyContent", "fontFamily",
         "fontSize", "fontWeight", "fontStyle", "lineHeight", "letterSpacing", "textTransform", "textDecorationLine",
         "textAlign", "whiteSpace", "color", "backgroundColor", "backgroundImage", "borderTopWidth", "borderTopStyle",
         "borderTopColor", "borderRightWidth", "borderRightColor", "borderBottomWidth", "borderBottomColor",
         "borderLeftWidth", "borderLeftColor", "borderTopLeftRadius", "borderTopRightRadius",
         "borderBottomLeftRadius", "borderBottomRightRadius", "boxShadow", "outlineStyle", "outlineWidth",
         "outlineColor", "outlineOffset", "opacity", "transform", "transitionProperty", "transitionDuration",
         "transitionTimingFunction", "transitionDelay", "animationName", "cursor", "pointerEvents", "zIndex",
         "overflow", "verticalAlign", "visibility", "userSelect", "webkitTapHighlightColor", "fontFeatureSettings",
         "fontVariantNumeric", "textRendering", "webkitFontSmoothing"]

# measure helpers, injected once per page as window.__tm
LIB_JS = r"""(PROPS) => {
  const pick = (el, pseudo) => { const cs = getComputedStyle(el, pseudo || null); const o = {};
    for (const p of PROPS) o[p] = cs[p]; if (pseudo) o.content = cs.content; return o; };
  const R = v => Math.round(v * 100) / 100;
  const rect = el => { const r = el.getBoundingClientRect();
    return {x: R(r.x), y: R(r.y + scrollY), w: R(r.width), h: R(r.height), r: R(r.right), b: R(r.bottom + scrollY)}; };
  const textRect = el => {
    const rng = document.createRange(); let u = null;
    const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n;
    while ((n = w.nextNode())) {
      if (!n.textContent.trim()) continue;
      const pe = n.parentElement; if (pe && (pe.closest('.visually-hidden, .clx-pk__vh, [hidden], .hidden') )) continue;
      rng.selectNodeContents(n);
      for (const r of rng.getClientRects()) { if (!r.width) continue;
        u = u ? {x: Math.min(u.x, r.x), y: Math.min(u.y, r.y + scrollY), r: Math.max(u.r, r.right), b: Math.max(u.b, r.bottom + scrollY)}
              : {x: r.x, y: r.y + scrollY, r: r.right, b: r.bottom + scrollY}; }
    }
    return u && {x: R(u.x), y: R(u.y), w: R(u.r - u.x), h: R(u.b - u.y), r: R(u.r), b: R(u.b)};
  };
  const m = (el, withPseudo) => !el ? null : Object.assign({
      tag: el.tagName.toLowerCase(), cls: el.getAttribute('class') || '',
      text: (el.innerText || el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 90),
      rect: rect(el), trect: textRect(el), cs: pick(el)},
      withPseudo ? {before: pick(el, '::before'), after: pick(el, '::after')} : {});
  const visible = el => { if (!el) return false; const cs = getComputedStyle(el); const r = el.getBoundingClientRect();
    return cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 0 && r.height > 0; };
  // union of rects of visible "box" descendants (borders/backgrounds/images/text controls)
  const boxes = (el) => { let u = null; const cr = el.getBoundingClientRect();
    for (const d of el.querySelectorAll('*')) {
      if (!visible(d)) continue; const cs = getComputedStyle(d);
      const isBox = parseFloat(cs.borderTopWidth) > 0 || parseFloat(cs.borderLeftWidth) > 0 || (cs.backgroundColor !== 'rgba(0, 0, 0, 0)' && cs.backgroundColor !== 'transparent') || d.tagName === 'IMG' || d.tagName === 'BUTTON' || d.tagName === 'LABEL';
      if (!isBox) continue; const r = d.getBoundingClientRect();
      if (r.right > cr.right + 40 || r.left < cr.left - 40) continue;   // carousels overflowing the column
      u = u ? {x: Math.min(u.x, r.x), y: Math.min(u.y, r.y + scrollY), r: Math.max(u.r, r.right), b: Math.max(u.b, r.bottom + scrollY)}
            : {x: r.x, y: r.y + scrollY, r: r.right, b: r.bottom + scrollY};
    }
    return u && {x: R(u.x), y: R(u.y), w: R(u.r - u.x), h: R(u.b - u.y), r: R(u.r), b: R(u.b)}; };
  const attrs = el => el ? Object.fromEntries([...el.attributes].map(a => [a.name, a.value.slice(0, 160)])) : null;
  const prevVisible = el => { let s = el.previousElementSibling; while (s && !visible(s)) s = s.previousElementSibling; return s; };
  const nextVisible = el => { let s = el.nextElementSibling; while (s && !visible(s)) s = s.nextElementSibling; return s; };
  window.__tm = {pick, rect, textRect, m, visible, boxes, attrs, prevVisible, nextVisible};
  return true;
}"""

CSS_RULES_JS = r"""(re) => {
  const rx = new RegExp(re, 'i'); const out = [];
  const walk = (rules, ctx, href, parentHit) => {
    for (const r of rules) {
      const isStyle = r.selectorText !== undefined && r.style;
      if (!isStyle && r.cssRules) {
        const cond = r.conditionText || (r.media && r.media.mediaText) || r.name || '';
        walk(r.cssRules, ctx.concat([r.constructor.name.replace(/^CSS|Rule$/g, '') + ' ' + cond]), href, parentHit);
      } else if (isStyle) {
        const hit = parentHit || rx.test(r.selectorText);
        if (hit) out.push({sel: r.selectorText, ctx: ctx.join(' > '), href, css: r.style.cssText});
        if (r.cssRules && r.cssRules.length) walk(r.cssRules, ctx.concat(['& ' + r.selectorText]), href, hit);
      } else if (r.cssText && rx.test(r.cssText) && r.constructor.name === 'CSSKeyframesRule') {
        out.push({sel: '@keyframes ' + r.name, ctx: ctx.join(' > '), href, css: r.cssText.slice(0, 1500)});
      }
    }
  };
  let i = 0;
  for (const ss of document.styleSheets) {
    i++; let rules; try { rules = ss.cssRules; } catch (e) { continue; }
    const on = ss.ownerNode; const where = ss.href ? ss.href.replace(/\?.*$/, '').split('/').slice(-1)[0]
        : ('inline#' + i + (on && on.id ? ':' + on.id : '') + (on && on.closest && on.closest('[id^=shopify-section]') ? '@' + on.closest('[id^=shopify-section]').id.slice(-30) : ''));
    walk(rules, [], where, false);
  }
  return out;
}"""

KEYFRAMES_JS = r"""(names) => { const out = {};
  for (const ss of document.styleSheets) { let rules; try { rules = ss.cssRules; } catch (e) { continue; }
    const walk = rs => { for (const r of rs) { if (r.constructor.name === 'CSSKeyframesRule' && names.includes(r.name)) out[r.name] = r.cssText.slice(0, 2000);
      else if (r.cssRules) walk(r.cssRules); } }; walk(rules); }
  return out; }"""


async def inject(pg):
    await pg.evaluate(LIB_JS, PROPS)


async def wait_visible(pg, sel, timeout_ms=4000):
    """TC fades blocks in (anim-slide-up -> is-visible). Wait for it; force it if the observer never fires."""
    t = 0
    while t < timeout_ms:
        ok = await pg.evaluate("""(s) => { const el = document.querySelector(s); if (!el) return true;
            return !el.classList.contains('anim-slide-up') || el.classList.contains('is-visible'); }""", sel)
        if ok:
            return "natural"
        await pg.wait_for_timeout(250)
        t += 250
    await pg.evaluate("""() => document.querySelectorAll('.anim-slide-up').forEach(e => e.classList.add('is-visible'))""")
    await pg.wait_for_timeout(900)
    return "forced"


async def settle_anims(pg):
    """Let every block above/below finish its slide-up so rects are untransformed."""
    await pg.evaluate("""() => document.querySelectorAll('.anim-slide-up:not(.is-visible)').forEach(e => {
        const r = e.getBoundingClientRect(); if (r.top < innerHeight * 2.5) e.classList.add('is-visible'); })""")
    await pg.wait_for_timeout(1200)


async def unlock(pg):
    """Celeste: a capture popup's scroll-lock leaves <body> position:fixed after the harness sweep, so the
    page cannot scroll at all (screenshots below the fold fail). Undo the lock locally; returns what it found."""
    return await pg.evaluate("""() => { const b = document.body; const cs = getComputedStyle(b);
      const found = {inline: b.getAttribute('style'), pos: cs.position, top: cs.top, cls: b.className};
      if (cs.position === 'fixed') {
        const top = parseFloat(cs.top) || 0;
        b.style.setProperty('position', 'static', 'important'); b.style.setProperty('top', 'auto', 'important');
        if (top < 0) window.scrollTo({top: -top, behavior: 'instant'});
      }
      // the capture modal also leaves html.clc-modal-open and marks the page [inert] (inert = not hit-testable)
      const inert = [...document.querySelectorAll('[inert]')].filter(e => !e.closest('.clx-pk-sheet'));
      found.inert = inert.map(e => e.tagName + '.' + String(e.className).slice(0, 40) + '#' + e.id);
      inert.forEach(e => e.removeAttribute('inert'));
      found.htmlCls = document.documentElement.className;
      document.documentElement.classList.remove('clc-modal-open');
      return found; }""")


async def no_smooth(pg):
    await pg.evaluate("() => { document.documentElement.style.setProperty('scroll-behavior', 'auto', 'important'); document.body && document.body.style.setProperty('scroll-behavior', 'auto', 'important'); }")


async def scroll_center(pg, y, h):
    await pg.evaluate("([y, h]) => window.scrollTo({top: Math.max(0, y - Math.max(10, (innerHeight - h) / 2)), behavior: 'instant'})", [y, h])
    await pg.wait_for_timeout(450)


async def clip_shot(pg, box, name):
    """Screenshot an absolute page-coordinate box (x, y are document coords); scrolls it to the middle first."""
    path = os.path.join(H.SHOTS, name + ".png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    await no_smooth(pg)
    await scroll_center(pg, box["y"], box["h"])
    sy, vh, vw = await pg.evaluate("() => [scrollY, innerHeight, innerWidth]")
    y = max(0, box["y"] - sy)
    clip = {"x": max(0, box["x"]), "y": y, "width": min(box["w"], vw - max(0, box["x"])), "height": min(box["h"], vh - y)}
    await pg.screenshot(path=path, clip=clip)
    return path


async def el_shot(pg, sel, name, pad=8):
    """Element screenshot with padding, robust to smooth scrolling / late layout shifts."""
    r = await pg.evaluate("(s) => { const e = document.querySelector(s); const r = e.getBoundingClientRect(); return {x: r.x, y: r.y + scrollY, w: r.width, h: r.height}; }", sel)
    return await clip_shot(pg, {"x": r["x"] - pad, "y": r["y"] - pad, "w": r["w"] + 2 * pad, "h": r["h"] + 2 * pad}, name)
