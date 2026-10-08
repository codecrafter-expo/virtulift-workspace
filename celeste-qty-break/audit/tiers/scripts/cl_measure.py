"""Celeste tiers: measure .clx-pk__qty on us/sc, default state + each tier clicked in-page.

usage: python cl_measure.py us m d [--interact]
"""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import lib as L
H = L.H

MEASURE_JS = r"""() => {
  const T = window.__tm; const root = document.querySelector('.clx-pk');
  if (!root) return {found: false};
  const qty = root.querySelector('.clx-pk__qty');
  const lab = qty.querySelector(':scope > .clx-pk__label');
  const row = qty.querySelector('.clx-pk__tiers');
  const labels = [...row.querySelectorAll(':scope > label')];
  const tiers = labels.map(l => { const inp = l.querySelector('input');
    return {label: T.m(l, true), labelAttrs: T.attrs(l), checked: !!(inp && inp.checked), input: T.attrs(inp), inputCs: inp ? T.pick(inp) : null,
            name: T.m(l.querySelector('.clx-pk__tier-name')), small: T.m(l.querySelector('small')),
            badge: T.m(l.querySelector('.clx-pk__tierbadge'), true)}; });
  // what sits above the widget: walk up until an ancestor has a visible previous sibling
  let a = root, prev = null, hops = 0;
  while (a && a !== document.body && !prev && hops < 8) { prev = T.prevVisible(a); if (!prev) { a = a.parentElement; hops++; } }
  const nb = el => el ? {tag: el.tagName.toLowerCase(), cls: el.getAttribute('class'), id: el.id, rect: T.rect(el), boxes: T.boxes(el),
                         trect: T.textRect(el), cs: T.pick(el), text: (el.innerText || '').trim().replace(/\s+/g, ' ').slice(0, 100)} : null;
  // the theme's own pickers above (size / length rows) - last visible row above the widget
  const sid = root.getAttribute('data-section-id');
  const opts = [...document.querySelectorAll('.pdp-option-selector[data-section-id="' + sid + '"]')].filter(T.visible)
                 .filter(b => b.getBoundingClientRect().bottom <= root.getBoundingClientRect().top + 1);
  let pickRow = null, pickRows = [];
  if (opts.length) {
    const byPos = {}; opts.forEach(b => { const p = b.getAttribute('data-option-position'); (byPos[p] = byPos[p] || []).push(b); });
    pickRows = Object.entries(byPos).map(([p, bs]) => { const rs = bs.map(b => b.getBoundingClientRect());
      return {pos: p, n: bs.length, x: Math.min(...rs.map(r => r.left)), r: Math.max(...rs.map(r => r.right)),
              y: Math.min(...rs.map(r => r.top)) + scrollY, b: Math.max(...rs.map(r => r.bottom)) + scrollY,
              h: rs[0].height, first: T.m(bs[0])}; });
    pickRow = pickRows.reduce((m, r) => (!m || r.b > m.b) ? r : m, null);
  }
  const colors = root.querySelector('.clx-pk__colors');
  const colorsLabel = colors && colors.querySelector('.clx-pk__label');
  const firstRowEl = colors && [...colors.querySelectorAll('.clx-pk__sw, .clx-pk__tile, .clx-pk__plus, .clx-pk__more')].filter(T.visible);
  let nextRow = null;
  if (firstRowEl && firstRowEl.length) { const top = Math.min(...firstRowEl.map(k => k.getBoundingClientRect().top));
    const rw = firstRowEl.filter(k => Math.abs(k.getBoundingClientRect().top - top) < 4); const rs = rw.map(k => k.getBoundingClientRect());
    nextRow = {n: rw.length, x: Math.min(...rs.map(r => r.left)), r: Math.max(...rs.map(r => r.right)), y: top + scrollY, h: rs[0].height}; }
  const col = root.closest('.pdp-info-panel') || root.parentElement;
  return {found: true, url: location.pathname, vw: innerWidth, dpr: devicePixelRatio, mode: root.getAttribute('data-mode'),
    root: T.m(root), qty: T.m(qty), qtyLine: T.m(lab), qtyLabel: T.m(lab && lab.querySelector('pk-t')),
    qtyValue: T.m(lab && lab.querySelector('strong')), buttons: T.m(row), buttonsAttrs: T.attrs(row), tiers,
    prev: nb(prev), prevHops: hops, pickRows, pickRow, colors: nb(colors), colorsLabel: T.m(colorsLabel), nextRow, col: nb(col),
    rootData: T.attrs(root), html: qty.outerHTML.replace(/\s{2,}/g, ' ').slice(0, 6000)};
}"""

COUNT_JS = r"""async () => {
  const root = document.querySelector('.clx-pk'); const sid = root.getAttribute('data-section-id');
  const out = {widgetSw: document.querySelectorAll('.clx-pk__sw').length, widgetSwOff: document.querySelectorAll('.clx-pk__sw.is-off').length,
               themeSw: document.querySelectorAll('.pdp-color-swatch[data-section-id="' + sid + '"]').length,
               singlesText: (root.querySelector('label[for^="clx-pk-t1"] small') || {}).textContent};
  try {
    const p = await (await fetch('/products/' + root.getAttribute('data-handle') + '.js', {headers: {Accept: 'application/json'}})).json();
    const ci = p.options.findIndex(o => /colou?r/i.test(o.name || o));
    const vals = (p.options[ci] && p.options[ci].values) || [];
    const avail = new Set(p.variants.filter(v => v.available).map(v => v.options[ci]));
    const anyv = new Set(p.variants.map(v => v.options[ci]));
    out.product = {title: p.title, variants: p.variants.length, colourValues: vals.length, coloursWithVariants: anyv.size,
                   coloursAvailable: avail.size, unavailable: vals.filter(v => !avail.has(v)), prices: [...new Set(p.variants.map(v => v.price))],
                   compareAt: [...new Set(p.variants.map(v => v.compare_at_price))], options: p.options.map(o => (o.name || o))};
  } catch (e) { out.err = String(e); }
  try {   // exact availability from the page's own variant JSON + the >250 matrix, as the widget reads them
    const j = id => { const el = document.getElementById(id + '-' + sid); return el ? JSON.parse(el.textContent) : null; };
    const V = j('ProductJson') || [], O = j('ProductOptionsJson') || [], M = j('ProductMatrixJson');
    const ca = Math.max(0, O.findIndex(o => /colou?r/i.test(String(o)))); const rows = {};
    V.forEach(v => { rows[v.id] = {c: (v.options || String(v.title).split(' / '))[ca], a: !!v.available}; });
    if (M && M.v) { const names = M.n || [], dicts = M.o || [], p = 1 + names.length;
      M.v.forEach(r => { if (rows[r[0]]) return; const ix = r[1 + ca]; rows[r[0]] = {c: (dicts[ca] || [])[ix], a: r[p + 2] === 1}; }); }
    const all = Object.values(rows); const cols = {}; all.forEach(x => { cols[x.c] = cols[x.c] || {n: 0, a: 0}; cols[x.c].n++; if (x.a) cols[x.c].a++; });
    out.exact = {options: O, variantsSeen: all.length, colours: Object.keys(cols).length,
                 coloursWithStock: Object.values(cols).filter(x => x.a > 0).length,
                 soldOutColours: Object.entries(cols).filter(([k, x]) => x.a === 0).map(([k]) => k),
                 offSwatches: [...document.querySelectorAll('.clx-pk__sw.is-off')].map(b => b.getAttribute('data-pk-sw') || b.getAttribute('aria-label'))};
  } catch (e) { out.exactErr = String(e); }
  return out; }"""


async def measure(pg, site, vp, state):
    await H.sweep(pg)
    await L.unlock(pg)
    await H.to(pg, ".clx-pk__qty")
    d = await pg.evaluate(MEASURE_JS)
    d["state"] = state
    H.dump(d, "tiers/cl_%s_%s_%s" % (site, vp, state))
    await L.el_shot(pg, ".clx-pk__qty", "tiers/cl_%s_%s_%s" % (site, vp, state), pad=8)
    # context strip: from the picker row (or block) above -> first colours row + 50
    top = d["pickRow"]["y"] - 30 if d.get("pickRow") else (d["prev"]["rect"]["y"] if d.get("prev") else d["qty"]["rect"]["y"] - 40)
    nr = d.get("nextRow")
    bot = (nr["y"] + nr["h"] + 8) if nr else d["qty"]["rect"]["b"] + 60
    c = d["root"]["rect"]
    box = {"x": max(0, c["x"] - 8), "y": top - 6, "w": min(c["w"] + 16, d["vw"] - max(0, c["x"] - 8)), "h": bot - top + 12}
    await L.clip_shot(pg, box, "tiers/cl_%s_%s_%s_context" % (site, vp, state))
    print(site, vp, state, "mode", d["mode"], [(t["name"]["text"], t["checked"], t["label"]["rect"]["w"], t["label"]["rect"]["h"], t["small"]["text"]) for t in d["tiers"]],
          "| qty:", d["qtyValue"]["text"])
    return d


async def click_tier(pg, value):
    sel = '.clx-pk__tier:has(input[value="%s"])' % value
    await H.to(pg, ".clx-pk__qty")
    await pg.click(sel)
    await L.no_smooth(pg)
    await pg.wait_for_timeout(700)


async def interact(pg, site, vp):
    """hover / :active / focus-visible on an unselected tier, plus frames right after a click."""
    out = {}
    T = '.clx-pk__tier:has(input[value="%s"])'
    await H.to(pg, ".clx-pk__qty")
    sty = lambda s: pg.evaluate("(s) => { const el = document.querySelector(s); const cs = getComputedStyle(el); return {border: cs.borderTopColor, bw: cs.borderTopWidth, outline: cs.outlineStyle + ' ' + cs.outlineWidth + ' ' + cs.outlineColor, off: cs.outlineOffset, bg: cs.backgroundColor, cursor: cs.cursor, shadow: cs.boxShadow, transition: cs.transitionProperty + ' ' + cs.transitionDuration, transform: cs.transform, fw: cs.fontWeight, tap: cs.webkitTapHighlightColor}; }", s)
    # current state: Singles selected (default) -> hover 3-Pack
    out["rest_3"] = await sty(T % 3)
    await pg.hover(T % 3)
    await pg.wait_for_timeout(250)
    out["hover_3"] = await sty(T % 3)
    await L.el_shot(pg, ".clx-pk__tiers", "tiers/cl_%s_%s_hover3" % (site, vp), pad=12)
    box = await pg.locator(T % 3).bounding_box()
    await pg.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    await pg.mouse.down()
    await pg.wait_for_timeout(120)
    out["active_3"] = await sty(T % 3)
    await L.el_shot(pg, ".clx-pk__tiers", "tiers/cl_%s_%s_active3" % (site, vp), pad=12)
    await pg.mouse.up()
    # frames straight after the click (is there any loading/transition?)
    frames = []
    for ms in (0, 60, 200):
        await pg.wait_for_timeout(ms)
        frames.append(await pg.evaluate("() => [...document.querySelectorAll('.clx-pk__tier')].map(l => ({chk: l.querySelector('input').checked, cls: l.className, op: getComputedStyle(l).opacity, color: getComputedStyle(l).color}))"))
    out["after_click_frames"] = frames
    await pg.mouse.move(5, 5)
    # keyboard focus: focus the element before the radiogroup, then Tab into it
    await pg.evaluate("""() => { const r = document.querySelector('.clx-pk__tiers'); const all = [...document.querySelectorAll('a[href], button, input, select, [tabindex]')]
        .filter(e => !e.disabled && e.tabIndex >= 0 && (e.offsetParent || e.getClientRects().length));
      const firstIn = all.findIndex(e => r.contains(e)); const before = all[firstIn - 1]; if (before) before.focus(); }""")
    await pg.keyboard.press("Tab")
    await pg.wait_for_timeout(200)
    out["focus"] = await pg.evaluate("""() => { const a = document.activeElement; const l = a && a.closest('label');
        const cs = l ? getComputedStyle(l) : null;
        return {active: a ? a.outerHTML.slice(0, 160) : null, focusVisible: a ? a.matches(':focus-visible') : null,
                labelOutline: cs ? cs.outlineStyle + ' ' + cs.outlineWidth + ' ' + cs.outlineColor + ' off ' + cs.outlineOffset : null,
                inputOutline: a ? getComputedStyle(a).outlineStyle + ' ' + getComputedStyle(a).outlineWidth : null}; }""")
    await L.el_shot(pg, ".clx-pk__tiers", "tiers/cl_%s_%s_focus" % (site, vp), pad=12)
    # arrow key (markup-level check only: does the native radio group move selection?)
    await pg.keyboard.press("ArrowLeft")
    await pg.wait_for_timeout(400)
    out["after_arrowleft"] = await pg.evaluate("() => [...document.querySelectorAll('.clx-pk__tier input')].map(i => i.value + (i.checked ? '*' : '') + (i === document.activeElement ? '(focus)' : ''))")
    await pg.keyboard.press("ArrowRight")
    await pg.wait_for_timeout(400)
    out["after_arrowright"] = await pg.evaluate("() => [...document.querySelectorAll('.clx-pk__tier input')].map(i => i.value + (i.checked ? '*' : '') + (i === document.activeElement ? '(focus)' : ''))")
    H.dump(out, "tiers/cl_%s_%s_interact" % (site, vp))
    print("interact", json.dumps(out)[:1500])


async def run(site, vp, s, do_interact):
    pg = await s.open(site, vp)
    await L.inject(pg)
    lock = await L.unlock(pg)
    print("body lock found:", lock)
    await L.no_smooth(pg)
    res = {"default": await measure(pg, site, vp, "default")}
    if vp == "m" or vp == "m375":
        res["counts"] = await pg.evaluate(COUNT_JS)
        H.dump(res["counts"], "tiers/cl_%s_counts" % site)
        print("counts", json.dumps(res["counts"])[:900])
    for v, name in (("6", "t6"), ("3", "t3"), ("1", "t1")):
        await click_tier(pg, v)
        res[name] = await measure(pg, site, vp, name)
    if do_interact:
        await interact(pg, site, vp)
    await pg.context.close()


async def main():
    site = sys.argv[1]
    vps = [a for a in sys.argv[2:] if not a.startswith("--")]
    do_i = "--interact" in sys.argv
    async with H.session() as s:
        for vp in vps:
            await run(site, vp, s, do_i and vp in ("d", "m"))

asyncio.run(main())
