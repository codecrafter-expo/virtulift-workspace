"""Shared helpers for the popup/builder audit (area: popup). Read-only measurements only."""
import os, sys, json, asyncio
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import harness as H

AREA = "popup"
DATA = os.path.join(H.ROOT, "data", AREA)

TREE_PROPS = ["display", "position", "width", "height", "minHeight", "maxHeight", "paddingTop", "paddingRight",
              "paddingBottom", "paddingLeft", "marginTop", "marginRight", "marginBottom", "marginLeft", "gap",
              "gridTemplateColumns", "flexDirection", "alignItems", "justifyContent", "fontFamily", "fontSize",
              "fontWeight", "lineHeight", "letterSpacing", "textTransform", "textDecorationLine", "color",
              "backgroundColor", "borderTopWidth", "borderTopStyle", "borderTopColor", "borderRadius", "boxShadow",
              "outlineWidth", "outlineStyle", "outlineColor", "outlineOffset", "opacity", "transform", "transition",
              "overflowX", "overflowY", "objectFit", "objectPosition", "aspectRatio", "zIndex", "backdropFilter",
              "top", "right", "bottom", "left", "textAlign", "whiteSpace", "cursor", "animation"]

TREE_JS = r"""([rootSel, props, maxNodes, maxDepth]) => {
  const root = typeof rootSel === 'string' ? document.querySelector(rootSel) : rootSel;
  if (!root) return null;
  const out = []; let n = 0;
  const label = el => {
    let s = el.tagName.toLowerCase();
    if (el.id) s += '#' + String(el.id).trim().slice(0, 40);
    const c = (el.getAttribute('class') || '').trim().split(/\s+/).filter(Boolean).slice(0, 4);
    if (c.length) s += '.' + c.join('.');
    for (const a of el.getAttributeNames()) if (/^data-(tcp|pk|slot|fs|open|selected|value|option|color|mode|state)/.test(a) || a === 'aria-checked' || a === 'disabled' || a === 'aria-disabled' || a === 'role' || a === 'type') s += `[${a}${el.getAttribute(a) ? '=' + el.getAttribute(a).slice(0, 30) : ''}]`;
    return s;
  };
  const walk = (el, depth, path) => {
    if (n >= maxNodes || depth > maxDepth) return;
    const cs = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    const vis = cs.display !== 'none' && cs.visibility !== 'hidden' && (r.width > 0 || r.height > 0);
    if (!vis) return;
    const o = {d: depth, el: label(el), rect: [Math.round(r.x*10)/10, Math.round(r.y*10)/10, Math.round(r.width*10)/10, Math.round(r.height*10)/10]};
    const own = [...el.childNodes].filter(c => c.nodeType === 3).map(c => c.textContent.trim()).join(' ').trim();
    if (own) o.text = own.slice(0, 60);
    const st = {}; for (const p of props) st[p] = cs[p]; o.s = st;
    if (el.tagName === 'IMG') { o.img = {src: (el.currentSrc || el.src || '').slice(0, 160), nw: el.naturalWidth, nh: el.naturalHeight}; }
    out.push(o); n++;
    if (el.tagName === 'svg' || el.tagName === 'SVG') { o.svg = {vb: el.getAttribute('viewBox'), w: el.getAttribute('width'), h: el.getAttribute('height'), html: el.innerHTML.replace(/\s+/g,' ').slice(0, 300)}; return; }
    let kids = [...el.children];
    // keep swipers short
    if (/swiper-wrapper/.test(el.className || '')) kids = kids.slice(0, 3);
    for (const k of kids) walk(k, depth + 1);
  };
  walk(root, 0);
  return out;
}"""

CSSOM_JS = r"""([pat]) => {
  const re = new RegExp(pat);
  const out = [];
  const walk = (rules, ctx, src) => {
    for (const r of rules) {
      try {
        if (r.type === 1 || r.selectorText !== undefined) {           // style rule (maybe with nested)
          if (re.test(r.selectorText)) out.push({src, ctx: ctx.join(' >> '), sel: r.selectorText, css: r.style.cssText});
          if (r.cssRules && r.cssRules.length) walk(r.cssRules, ctx.concat([r.selectorText]), src);
        } else if (r.cssRules) {                                         // @media / @container / @supports / @layer
          const head = r.conditionText !== undefined ? ((r.constructor.name.replace('CSS','').replace('Rule','')) + ' ' + r.conditionText) : (r.cssText || '').split('{')[0].trim();
          walk(r.cssRules, ctx.concat([head]), src);
        } else if (r.type === 7) {                                       // keyframes
          if (re.test(r.name)) out.push({src, ctx: ctx.join(' >> '), sel: '@keyframes ' + r.name, css: r.cssText.slice(0, 600)});
        } else if (r.type === 5) {                                       // font-face
          if (re.test(r.cssText)) out.push({src, ctx: '', sel: '@font-face', css: r.cssText.slice(0, 400)});
        } else if (r.constructor && r.constructor.name === 'CSSNestedDeclarations') {
          if (re.test(ctx[ctx.length - 1] || '')) out.push({src, ctx: ctx.join(' >> '), sel: '(nested decls)', css: r.style.cssText});
        }
      } catch (e) {}
    }
  };
  [...document.styleSheets].forEach((ss, i) => {
    let rules; try { rules = ss.cssRules; } catch (e) { return; }
    const src = ss.href ? ss.href.split('/').pop().split('?')[0] : ('inline#' + i);
    walk(rules, [], src);
  });
  return out;
}"""


async def tree(pg, root_sel, max_nodes=400, max_depth=14, props=None):
    return await pg.evaluate(TREE_JS, [root_sel, props or TREE_PROPS, max_nodes, max_depth])


async def cssom(pg, pattern):
    return await pg.evaluate(CSSOM_JS, [pattern])


def save_json(obj, name):
    return H.dump(obj, AREA + "/" + name)


def save_text(txt, name):
    p = os.path.join(DATA, name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(txt)
    return p


def fmt_cssom(rules):
    return "\n".join("[%s] %s%s { %s }" % (r["src"], (r["ctx"] + " >> ") if r["ctx"] else "", r["sel"], r["css"]) for r in rules)


async def wait_anim(pg, sel, timeout=3000):
    """Wait until no running CSS transitions/animations on sel and its subtree (popup open)."""
    await pg.evaluate("""async ([s, t]) => {
      const el = document.querySelector(s); if (!el) return;
      const t0 = performance.now();
      while (performance.now() - t0 < t) {
        const running = el.getAnimations({subtree: true}).filter(a => a.playState === 'running' && !(a.effect && a.effect.getTiming && a.effect.getTiming().iterations === Infinity));
        if (!running.length) break;
        await new Promise(r => setTimeout(r, 50));
      }
    }""", [sel, timeout])
    await pg.wait_for_timeout(150)
