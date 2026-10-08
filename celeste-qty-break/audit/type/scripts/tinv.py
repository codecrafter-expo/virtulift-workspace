"""Shared helpers for the typography audit: text-node inventory, platform fonts (CDP), region shots."""
import asyncio, json, os, sys
sys.path.insert(0, r"C:/Users/keita/OneDrive/Desktop/celeste-qty-break/audit")
import harness as H

TYPE_PROPS = ['fontFamily', 'fontSize', 'fontWeight', 'fontStyle', 'lineHeight', 'letterSpacing', 'wordSpacing',
              'textTransform', 'color', 'fontFeatureSettings', 'fontVariantNumeric', 'fontVariantLigatures',
              'fontVariantCaps', 'fontKerning', 'textRendering', 'fontStretch', 'fontVariationSettings',
              'fontSynthesis', 'fontOpticalSizing', 'textDecorationLine', 'textDecorationColor',
              'textDecorationThickness', 'textUnderlineOffset', 'webkitFontSmoothing', 'whiteSpace', 'textAlign',
              'verticalAlign', 'opacity', 'visibility', 'display']

INV_JS = r"""([roots, state, startId, props]) => {
  const out = []; let id = startId; const seen = new Set();
  const pathOf = (el, root) => { const a = []; let n = el;
    while (n) { let s = n.tagName.toLowerCase();
      const c = (typeof n.className === 'string') ? n.className.trim().split(/\s+/).filter(x => x && !/^(is-|anim-|swiper-slide-|rainbow)/.test(x)).slice(0, 3) : [];
      if (c.length) s += '.' + c.join('.');
      if (n.id && n.id.length < 30) s += '#' + n.id;
      a.unshift(s); if (n === root) break; n = n.parentElement; }
    return a.join(' > '); };
  const effOpacity = el => { let o = 1, n = el; while (n && n.nodeType === 1) { o *= parseFloat(getComputedStyle(n).opacity); n = n.parentElement; } return Math.round(o * 100) / 100; };
  const R = v => Math.round(v * 100) / 100;
  for (const rs of roots) {
    for (const root of document.querySelectorAll(rs)) {
      const tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
      let t;
      while ((t = tw.nextNode())) {
        const txt = t.textContent.replace(/\s+/g, ' ').trim();
        if (!txt) continue;
        const el = t.parentElement;
        if (!el || ['SCRIPT', 'STYLE', 'TEMPLATE', 'NOSCRIPT', 'OPTION'].includes(el.tagName)) continue;
        if (seen.has(t)) continue; seen.add(t);
        const r = document.createRange(); r.selectNodeContents(t); const rr = r.getBoundingClientRect();
        if (rr.width === 0 && rr.height === 0) continue;
        const cs = getComputedStyle(el);
        if (cs.visibility === 'hidden') continue;
        const er = document.createRange(); er.selectNodeContents(el); const ee = er.getBoundingClientRect();
        const o = {id: id++, state, root: rs, path: pathOf(el, root), tag: el.tagName.toLowerCase(), text: txt,
                   elText: (el.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 120),
                   tw: R(rr.width), th: R(rr.height), tx: R(rr.x), ty: R(rr.y + scrollY), ew: R(ee.width), eh: R(ee.height),
                   lines: r.getClientRects().length,
                   vh: !!el.closest('.visually-hidden, .clx-pk__vh, .sr-only, .visually-hidden-focusable'),
                   effOpacity: effOpacity(el)};
        for (const p of props) o[p] = cs[p];
        el.setAttribute('data-tinv', String(o.id));
        out.push(o);
      }
      // pseudo-element text and form controls
      for (const el of root.querySelectorAll('*')) {
        for (const w of ['::before', '::after']) {
          const ps = getComputedStyle(el, w); const c = ps.content;
          if (c && c !== 'none' && c !== 'normal' && c !== '""' && /^".+"$/.test(c) && ps.display !== 'none') {
            const o = {id: id++, state, root: rs, path: pathOf(el, root) + ' ' + w, tag: 'pseudo', text: c, elText: c, pseudo: true};
            for (const p of props) o[p] = ps[p]; out.push(o);
          }
        }
        if (el.tagName === 'SELECT') {
          const cs = getComputedStyle(el); const b = el.getBoundingClientRect();
          if (b.width > 0) { const o = {id: id++, state, root: rs, path: pathOf(el, root), tag: 'select', text: el.options[el.selectedIndex] ? el.options[el.selectedIndex].text : '', elText: '', ew: R(b.width), eh: R(b.height)};
            for (const p of props) o[p] = cs[p]; el.setAttribute('data-tinv', String(o.id)); out.push(o); }
        }
      }
    }
  }
  return out;
}"""


async def cdp_for(pg):
    cdp = await pg.context.new_cdp_session(pg)
    await cdp.send('DOM.enable')
    await cdp.send('CSS.enable')
    return cdp


async def platform_fonts(cdp):
    """{data-tinv id: [{familyName, postScriptName, isCustomFont, glyphCount}]} for every tagged element."""
    doc = await cdp.send('DOM.getDocument', {'depth': -1})
    q = await cdp.send('DOM.querySelectorAll', {'nodeId': doc['root']['nodeId'], 'selector': '[data-tinv]'})
    out = {}
    for nid in q['nodeIds']:
        try:
            a = (await cdp.send('DOM.getAttributes', {'nodeId': nid}))['attributes']
            tid = a[a.index('data-tinv') + 1]
            pf = await cdp.send('CSS.getPlatformFontsForNode', {'nodeId': nid})
            out[tid] = [{k: f.get(k) for k in ('familyName', 'postScriptName', 'isCustomFont', 'glyphCount')} for f in pf['fonts']]
        except Exception as e:  # noqa
            pass
    return out


async def inventory(pg, cdp, roots, state, start_id=0):
    inv = await pg.evaluate(INV_JS, [roots, state, start_id, TYPE_PROPS])
    pf = await platform_fonts(cdp)
    for o in inv:
        o['platformFonts'] = pf.get(str(o['id']))
    await pg.evaluate("() => document.querySelectorAll('[data-tinv]').forEach(e => e.removeAttribute('data-tinv'))")
    return inv


async def region_shot(pg, sels, name, pad=10, max_h=4000):
    """Screenshot the union rect of the visible matches of sels (page coordinates)."""
    box = await pg.evaluate("""(sels) => { let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;
      for (const s of sels) for (const el of document.querySelectorAll(s)) { const r = el.getBoundingClientRect();
        if (r.width < 2 || r.height < 2) continue; x0=Math.min(x0,r.left); y0=Math.min(y0,r.top+scrollY); x1=Math.max(x1,r.right); y1=Math.max(y1,r.bottom+scrollY); }
      return x0 < 1e9 ? {x:x0,y:y0,w:x1-x0,h:y1-y0} : null; }""", sels)
    if not box:
        return None
    path = os.path.join(H.SHOTS, name + ".png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    clip = {"x": max(0, box["x"] - pad), "y": max(0, box["y"] - pad), "width": box["w"] + 2 * pad, "height": min(max_h, box["h"] + 2 * pad)}
    await pg.screenshot(path=path, clip=clip, full_page=True)
    return path


async def click_text(pg, scope_sel, text, exclude_sel=None, tags="button,label,a,span,div,li"):
    """Click the first visible element inside scope whose trimmed innerText == text."""
    return await pg.evaluate("""([scope, text, excl, tags]) => {
      const scopes = [...document.querySelectorAll(scope)];
      for (const sc of scopes) for (const el of sc.querySelectorAll(tags)) {
        if (excl && el.closest(excl)) continue;
        const r = el.getBoundingClientRect(); if (r.width < 4 || r.height < 4) continue;
        if ((el.innerText || '').trim() === text) { el.scrollIntoView({block: 'center'}); el.click(); return el.tagName + '.' + el.className; }
      }
      return null; }""", [scope_sel, text, exclude_sel, tags])
