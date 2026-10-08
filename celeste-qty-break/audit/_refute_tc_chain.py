# Adversarial re-verification of the "TC variant switcher event chain" claim.
# Instruments the REAL prototypes on the live True Classic page, clicks each switcher,
# and records which methods actually ran plus how many subtrees were swapped.
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H

PAGES = {
    "tc6_seasonal": "https://www.trueclassictees.com/products/seasonal-classic-crews-neck-6-pack",
    "tc6_staple":   "https://www.trueclassictees.com/products/the-staple-long-sleeve-6-pack",
    "tc3":          "https://www.trueclassictees.com/products/classic-long-sleeve-crew-neck-tee-3-pack",
}

INSTRUMENT = r"""
() => {
  const PI = customElements.get('product-info');
  const PS = customElements.get('product-style');
  window.__log = {calls: [], events: [], vt: 0, vtTargets: [], defined: {
      product_info: !!PI, product_style: !!PS,
      product_pack_selector: !!customElements.get('product-pack-selector')}};
  const wrap = (obj, name, tag) => {
    if (!obj || typeof obj[name] !== 'function') { window.__log.calls.push('MISSING:' + tag); return; }
    const orig = obj[name];
    obj[name] = function (...a) { window.__log.calls.push(tag); return orig.apply(this, a); };
  };
  if (PI) ['handleStyleChange','renderProductInfo','handleDataUpdateBig','renderOptionsPocLength',
           'handleDataUpdate','updateYourCutSelector','updateFamilySelector','updateOptionsPocSources']
          .forEach(n => wrap(PI.prototype, n, n));
  if (window.HTMLUpdateUtility && HTMLUpdateUtility.viewTransition) {
    const o = HTMLUpdateUtility.viewTransition;
    HTMLUpdateUtility.viewTransition = function (oldNode, newNode, ...rest) {
      window.__log.vt++;
      try { window.__log.vtTargets.push((oldNode && (oldNode.tagName||'') + '.' + (oldNode.className||'')).slice(0,70)); } catch(e){}
      return o.call(this, oldNode, newNode, ...rest);
    };
  } else { window.__log.calls.push('MISSING:HTMLUpdateUtility.viewTransition'); }
  for (const ev of ['pdp-options:length-updated','product-info-updated','product-style-updated'])
    document.addEventListener(ev, () => window.__log.events.push(ev));
  const pi = document.querySelector('product-info');
  window.__log.optionsPoc = pi ? (pi.dataset.optionsPoc === undefined ? null : pi.dataset.optionsPoc) : 'no product-info';
  window.__log.pubsub = typeof PUB_SUB_EVENTS !== 'undefined' ? Object.keys(PUB_SUB_EVENTS) : null;
  return window.__log.defined;
}
"""

SURVEY = r"""
() => {
  const out = {product_style_blocks: [], other_switchers: {}};
  document.querySelectorAll('product-style').forEach(ps => {
    const inputs = [...ps.querySelectorAll('input[type=radio]')];
    out.product_style_blocks.push({
      cls: ps.className, dataStyle: ps.dataset.style || null,
      heading: (ps.querySelector('.liquid-pdp__style-toggle-label')||{}).innerText || null,
      inputNames: [...new Set(inputs.map(i => i.name))],
      labelClasses: [...new Set(inputs.map(i => (i.parentNode && i.parentNode.className) || ''))],
      spinners: ps.querySelectorAll('.loading__spinner').length,
      inYourCut: !!ps.closest('.js-your-cut-selector'),
    });
  });
  out.other_switchers.variant_selects = document.querySelectorAll('variant-selects').length;
  out.other_switchers.product_colors  = document.querySelectorAll('product-colors').length;
  out.other_switchers.pack_selector   = document.querySelectorAll('product-pack-selector').length;
  return out;
}
"""

async def click_and_watch(pg, label_sel, nth=0):
    await pg.evaluate("() => { window.__log.calls=[]; window.__log.events=[]; window.__log.vt=0; window.__log.vtTargets=[]; }")
    loc = pg.locator(label_sel).nth(nth)
    n = await pg.locator(label_sel).count()
    if n == 0:
        return {"selector": label_sel, "found": 0}
    await loc.scroll_into_view_if_needed()
    await pg.wait_for_timeout(300)
    before = await loc.get_attribute("class")
    # click the label (the real user gesture); read the class synchronously right after
    await loc.click(force=True, timeout=15000)
    during = await pg.evaluate("""([s,i]) => { const el=document.querySelectorAll(s)[i];
        return el ? {cls: el.className, spinnerHidden: el.querySelector('.loading__spinner')?.classList.contains('hidden')} : null; }""",
                               [label_sel, nth])
    await pg.wait_for_timeout(5000)
    log = await pg.evaluate("() => ({calls: window.__log.calls, events: window.__log.events, vt: window.__log.vt, vtTargets: window.__log.vtTargets})")
    after = await pg.evaluate("""([s,i]) => { const el=document.querySelectorAll(s)[i];
        return el ? {cls: el.className, attached: document.contains(el)} : 'label gone from DOM'; }""", [label_sel, nth])
    return {"selector": label_sel, "nth": nth, "found": n, "class_before": before,
            "class_during": during, "class_after": after, "log": log}


async def main():
    res = {}
    async with H.session() as s:
        for key, url in PAGES.items():
            for vp in ("d", "m"):
                tag = "%s_%s" % (key, vp)
                res[tag] = {}
                try:
                    pg = await s.open("tc6", vp, wait_ms=1000) if False else None
                    # open directly (PAGES urls are not in harness URLS)
                    ctx = await s.browser.new_context(**H.VIEWPORTS[vp]) if s.browser else None
                    if s.browser is None:
                        s.browser = await s.pw.chromium.launch(headless=True)
                        ctx = await s.browser.new_context(**H.VIEWPORTS[vp])
                    s.contexts.append(ctx)
                    pg = await ctx.new_page()
                    await pg.goto(url, wait_until="domcontentloaded", timeout=90000)
                    await pg.wait_for_timeout(6000)
                    await H.sweep(pg)
                    await pg.wait_for_timeout(1500)
                    await H.sweep(pg)
                    res[tag]["url"] = pg.url
                    res[tag]["defined"] = await pg.evaluate(INSTRUMENT)
                    res[tag]["optionsPoc"] = await pg.evaluate("() => window.__log.optionsPoc")
                    res[tag]["pubsub_keys"] = await pg.evaluate("() => window.__log.pubsub")
                    res[tag]["survey"] = await pg.evaluate(SURVEY)
                    res[tag]["clicks"] = []
                    for sel, nth in [(".liquid-pdp__length-toggle-option", 0),
                                     (".liquid-pdp__family-toggle-option", 1)]:
                        try:
                            res[tag]["clicks"].append(await click_and_watch(pg, sel, nth))
                        except Exception as e:
                            res[tag]["clicks"].append({"selector": sel, "error": repr(e)[:300]})
                except Exception as e:
                    res[tag]["error"] = repr(e)[:400]
                print(tag, "done", flush=True)
    print(H.dump(res, "research/_refute_tc_chain"))

asyncio.run(main())
