# Round 2: fresh page per click, UNCHECKED target only, real subtree-replacement count
# via MutationObserver + a patch on the lexical global HTMLUpdateUtility (not window.*).
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H

PAGES = {
    "tc6_seasonal": "https://www.trueclassictees.com/products/seasonal-classic-crews-neck-6-pack",
    "tc3":          "https://www.trueclassictees.com/products/classic-long-sleeve-crew-neck-tee-3-pack",
}

INSTRUMENT = r"""
() => {
  const L = window.__log = {calls: [], args: [], events: [], vt: 0, vtTargets: [],
                            mutRemoved: 0, mutRemovedTags: [], notes: []};
  const PI = customElements.get('product-info');
  const wrap = (o, n, tag, grab) => {
    if (!o || typeof o[n] !== 'function') { L.notes.push('MISSING:' + tag); return; }
    const orig = o[n];
    o[n] = function (...a) { L.calls.push(tag); if (grab) L.args.push([tag, a[1] === undefined ? null : String(a[1])]); return orig.apply(this, a); };
  };
  if (PI) {
    wrap(PI.prototype, 'handleStyleChange', 'handleStyleChange');
    wrap(PI.prototype, 'renderProductInfo', 'renderProductInfo');
    wrap(PI.prototype, 'handleDataUpdateBig', 'handleDataUpdateBig', true);
    wrap(PI.prototype, 'renderOptionsPocLength', 'renderOptionsPocLength');
    wrap(PI.prototype, 'prepareFullProductInfoHtml', 'prepareFullProductInfoHtml');
  } else L.notes.push('MISSING:product-info class');
  // HTMLUpdateUtility is a top-level class declaration in global.js -> lexical global, NOT window.*
  try {
    const H = HTMLUpdateUtility; const o = H.viewTransition;
    H.viewTransition = function (oldNode, newContent, ...rest) {
      L.vt++;
      try { L.vtTargets.push(((oldNode.tagName||'') + '.' + (typeof oldNode.className === 'string' ? oldNode.className : '')).slice(0,72)); } catch(e){}
      return o.call(this, oldNode, newContent, ...rest);
    };
    L.notes.push('patched HTMLUpdateUtility.viewTransition (lexical global); window.HTMLUpdateUtility=' + (typeof window.HTMLUpdateUtility));
  } catch (e) { L.notes.push('viewTransition patch FAILED: ' + e.message); }
  const pi = document.querySelector('product-info');
  L.optionsPoc = pi ? (pi.dataset.optionsPoc === undefined ? null : pi.dataset.optionsPoc) : 'no product-info';
  L.hasUnsub = pi ? typeof pi.onStyleChangeUnsubscriber : 'n/a';
  if (pi) new MutationObserver(ms => {
    for (const m of ms) for (const n of m.removedNodes)
      if (n.nodeType === 1) { L.mutRemoved++;
        if (L.mutRemovedTags.length < 60) L.mutRemovedTags.push(((n.tagName||'') + '.' + (typeof n.className === 'string' ? n.className : '')).slice(0,60)); }
  }).observe(pi, {childList: true, subtree: true});
  for (const ev of ['pdp-options:length-updated','product-info-updated','product-style-updated'])
    document.addEventListener(ev, () => L.events.push(ev));
  return {notes: L.notes, optionsPoc: L.optionsPoc, hasUnsub: L.hasUnsub};
}
"""

PICK = r"""
(cls) => {
  const labels = [...document.querySelectorAll('.' + cls)];
  const rows = labels.map((l, i) => { const inp = l.querySelector('input'); const r = l.getBoundingClientRect();
    return {i, text: (l.innerText||'').trim().slice(0,20), checked: !!(inp && inp.checked),
            name: inp ? inp.name : null, value: inp ? inp.value : null,
            w: Math.round(r.width), h: Math.round(r.height)}; });
  return {count: labels.length, rows, firstUnchecked: (rows.find(r => !r.checked) || {i: -1}).i};
}
"""

async def run(s, url, vp, cls):
    ctx = await s.browser.new_context(**H.VIEWPORTS[vp]); s.contexts.append(ctx)
    pg = await ctx.new_page()
    await pg.goto(url, wait_until="domcontentloaded", timeout=90000)
    await pg.wait_for_timeout(6000)
    await H.sweep(pg); await pg.wait_for_timeout(1500); await H.sweep(pg)
    out = {"url": url, "vp": vp, "cls": cls}
    out["instrument"] = await pg.evaluate(INSTRUMENT)
    out["pick"] = await pg.evaluate(PICK, cls)
    idx = out["pick"]["firstUnchecked"]
    if idx < 0:
        out["skip"] = "no unchecked label"; return out
    # click the INPUT (what a real tap on the label does) to guarantee a change event
    await pg.evaluate("([c,i]) => document.querySelectorAll('.'+c)[i].scrollIntoView({block:'center'})", [cls, idx])
    await pg.wait_for_timeout(400)
    await pg.evaluate("() => { const L=window.__log; L.calls=[];L.args=[];L.events=[];L.vt=0;L.vtTargets=[];L.mutRemoved=0;L.mutRemovedTags=[]; }")
    try:
        await pg.locator("." + cls).nth(idx).click(force=True, timeout=12000)
        out["click"] = "label click ok"
    except Exception as e:
        out["click"] = "label click failed (%s) - falling back to input.click()" % repr(e)[:90]
        await pg.evaluate("([c,i]) => document.querySelectorAll('.'+c)[i].querySelector('input').click()", [cls, idx])
    out["during"] = await pg.evaluate("""([c,i]) => { const el=document.querySelectorAll('.'+c)[i]; if(!el) return null;
        return {cls: el.className, spinnerHidden: el.querySelector('.loading__spinner')?.classList.contains('hidden'),
                formLoading: document.querySelector('product-info product-form')?.classList.contains('loading')}; }""", [cls, idx])
    await pg.wait_for_timeout(1200)
    out["t1200"] = await pg.evaluate("() => ({calls: window.__log.calls.slice(), vt: window.__log.vt, mutRemoved: window.__log.mutRemoved})")
    await pg.wait_for_timeout(6000)
    out["final"] = await pg.evaluate("""() => { const L=window.__log;
        return {calls: L.calls, args: L.args, events: L.events, vt: L.vt, vtTargets: L.vtTargets,
                mutRemoved: L.mutRemoved, mutRemovedTags: L.mutRemovedTags, notes: L.notes}; }""")
    out["label_after"] = await pg.evaluate("""([c,i]) => { const el=document.querySelectorAll('.'+c)[i];
        return el ? {cls: el.className, attached: document.contains(el)} : 'gone'; }""", [cls, idx])
    out["pick_after"] = await pg.evaluate(PICK, cls)
    return out

async def main():
    res = {}
    async with H.session() as s:
        s.browser = await s.pw.chromium.launch(headless=True)
        for key, url in PAGES.items():
            for vp in ("d", "m"):
                for cls in ("liquid-pdp__length-toggle-option", "liquid-pdp__family-toggle-option"):
                    tag = "%s|%s|%s" % (key, vp, cls.split("__")[1])
                    try:
                        res[tag] = await run(s, url, vp, cls)
                    except Exception as e:
                        res[tag] = {"error": repr(e)[:400]}
                    print(tag, "done", flush=True)
    print(H.dump(res, "research/_refute_tc_chain2"))

asyncio.run(main())
