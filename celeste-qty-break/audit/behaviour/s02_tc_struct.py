"""Step 1b - TC structure: DOM of the pack elements, data attributes, button texts, authored CSS for the
pack, plus product-form / variant-selects sources. 3 page loads (tc1, tc3, tc6 at m). Read-only, no clicks."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import harness as H

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tc-src")

STRUCT_JS = r"""() => {
  const pi = document.querySelector('product-info');
  const clip = (el, n) => el ? el.outerHTML.replace(/\s+/g, ' ').slice(0, n || 6000) : null;
  const ds = el => el ? Object.assign({}, el.dataset) : null;
  const out = {};
  out.url = location.href;
  out.piData = pi ? Object.fromEntries(Object.entries(pi.dataset).filter(([k]) => /bundle|pack|size|mode|url|handle|productId|variant|available|manual/i.test(k))) : null;
  const pps = document.querySelector('product-pack-selector');
  out.tiers = pps ? [...pps.querySelectorAll('input[type=radio]')].map(i => ({value: i.value, name: i.name, checked: i.checked, ds: ds(i),
      label: (i.closest('label') || {}).innerText, labelCls: (i.closest('label') || {}).className, tabindex: i.tabIndex,
      inputDisplay: getComputedStyle(i).display, inputOpacity: getComputedStyle(i).opacity, aria: i.getAttribute('aria-label')})) : null;
  out.ppsHtml = clip(pps, 5000);
  out.ppsRole = pps ? [...pps.querySelectorAll('[role]')].map(e => e.tagName + ':' + e.getAttribute('role') + ':' + (e.getAttribute('aria-label')||'')) : null;
  const pcs = [...document.querySelectorAll('product-colors')].map(pc => ({inTcp: !!pc.closest('t-custom-pack'), cls: pc.className,
      html: clip(pc, 9000), inputs: [...pc.querySelectorAll('input[type=radio]')].slice(0, 40).map(i => ({name: i.name, value: i.value, checked: i.checked, cls: i.className,
        colorList: i.dataset.colorList, ds: Object.keys(i.dataset).join(','), label: (i.closest('label')||{}).getAttribute ? (i.closest('label').getAttribute('aria-label') || '') : ''})),
      edit: pc.querySelectorAll('[data-tcp-edit]').length, byo: pc.querySelectorAll('[data-tcp-byo]').length,
      plus: [...pc.querySelectorAll('.curated-packs-show-more-button--tile')].map(b => ({tag: b.tagName, aria: b.getAttribute('aria-expanded'), label: b.getAttribute('aria-label'), text: b.innerText})),
      toggle: [...pc.querySelectorAll('#toggle-colors, .js-hidden-swatches-toggle')].map(b => ({tag: b.tagName, id: b.id, cls: b.className, text: b.innerText, aria: b.getAttribute('aria-expanded'), role: b.getAttribute('role'), more: b.dataset.showMoreText, less: b.dataset.showLessText})),
      colorDisplay: (pc.querySelector('#color-display') || {}).textContent || null }));
  out.productColors = pcs;
  const tcp = document.querySelector('t-custom-pack');
  out.tcp = tcp ? {ds: ds(tcp), wrapperCls: (tcp.closest('.t-custom-pack-wrapper') || {}).className, wrapperDisplay: tcp.closest('.t-custom-pack-wrapper') ? getComputedStyle(tcp.closest('.t-custom-pack-wrapper')).display : null,
      headerHtml: clip(tcp.querySelector('[data-tcp-header-cta]') && tcp.querySelector('[data-tcp-header-cta]').parentElement, 3000),
      slotsHtml: clip(tcp.querySelector('[data-slots-grid]'), 3000), count: (tcp.querySelector('[data-slot-count-display]') || {}).textContent,
      overlay: (() => { const o = tcp.querySelector('[data-fs-overlay]'); if (!o) return null; return {attrs: [...o.attributes].map(a => a.name + '=' + a.value.slice(0, 120)), parentTag: o.parentElement.tagName,
         dialog: [...o.querySelectorAll('[role=dialog],[aria-modal]')].map(e => e.tagName + ' ' + [...e.attributes].map(a => a.name + '=' + a.value.slice(0, 80)).join(' ')),
         html: o.outerHTML.replace(/\s+/g, ' ').slice(0, 12000)}; })() } : null;
  const btn = document.querySelector('product-form form button[type="submit"]');
  out.submit = btn ? {ds: ds(btn), disabled: btn.disabled, text: btn.innerText.trim(), html: clip(btn, 1500), wrapper: clip(document.querySelector('.liquid-pdp__builder-button-wrapper'), 3000)} : null;
  const mainVs = [...document.querySelectorAll('variant-selects')].filter(v => !v.closest('t-custom-pack'));
  out.mainVs = mainVs.map(v => ({display: v.style.display, sizes: [...v.querySelectorAll('input[type=radio]')].map(i => i.value + (i.checked ? '*' : '') + (i.classList.contains('disabled') ? '(x)' : '')),
      header: (v.querySelector('.js-selected-size-display') || {}).textContent, html: clip(v, 2500)}));
  out.priceRow = clip(document.querySelector('.liquid-pdp__price-row'), 3000);
  out.mdc = (() => { const m = document.querySelector('manual-discount-code'); return m ? {ds: ds(m), html: clip(m, 2500)} : null; })();
  out.ship = clip(document.querySelector('.cart-summary__expected-shipping'), 1500);
  out.sticky = clip(document.querySelector('sticky-add-to-cart'), 1200);
  out.qtySel = clip(document.querySelector('pdp-quantity-selector'), 1500);
  // product JSON summary
  try {
    const j = pi && pi.jsonData;
    if (j) {
      out.jsonKeys = Object.keys(j).map(k => k + ':' + (Array.isArray(j[k]) ? j[k].length : typeof j[k]));
      out.packs = (j.packs_data_json || []).map(p => ({id: p.id, handle: p.handle, pack: p.pack_size, colors: p.color_list || p.colors || null, keys: Object.keys(p).join(',')})).slice(0, 30);
      out.bundles = (j.bundle_products_data_json || []).map(p => JSON.stringify(p).slice(0, 400));
      out.singlesCount = (j.singles_data_json || []).length;
      const s0 = (j.singles_data_json || [])[0];
      out.single0 = s0 ? {handle: s0.handle, keys: Object.keys(s0).join(','), variants: (s0.variants || []).map(v => v.title + ':' + v.available), media: (s0.media || []).length} : null;
    }
  } catch (e) { out.jsonErr = String(e); }
  return out;
}"""

CSS_JS = r"""() => {
  const want = /t-custom-pack|tcp-|is-shaking|fs-overlay|slots-grid|custom-pack|curated-packs-show-more|colors-buttons-expanded|builder-button|pack-selector|product-colors-button|toggle-colors|singles-swatches__toggle|pdp-discount-code|liquid-pdp__atc|product-form__submit/;
  const rules = []; const kf = {}; const errs = [];
  for (const sh of document.styleSheets) {
    let list; try { list = sh.cssRules; } catch (e) { errs.push(sh.href); continue; }
    const walk = (rs, media) => { for (const r of rs) {
      if (r.cssRules && !(r instanceof CSSKeyframesRule)) { walk(r.cssRules, (r.conditionText || r.media && r.media.mediaText || '') ); continue; }
      if (r instanceof CSSKeyframesRule) { kf[r.name] = r.cssText; continue; }
      if (r.selectorText && want.test(r.selectorText)) rules.push((media ? '@media ' + media + ' { ' : '') + r.cssText + (media ? ' }' : '') + '   /* ' + (sh.href || 'inline').split('/').pop().split('?')[0] + ' */');
    } };
    walk(list, '');
  }
  return {rules, kf, errs};
}"""


async def main():
    out = {}
    async with H.session() as s:
        for site in ("tc3", "tc1", "tc6"):
            pg = await s.open(site, "m")
            out[site] = await pg.evaluate(STRUCT_JS)
            if site == "tc3":
                css = await pg.evaluate(CSS_JS)
                used = set()
                import re
                for r in css["rules"]:
                    for m in re.finditer(r"animation(?:-name)?:\s*([\w-]+)", r):
                        used.add(m.group(1))
                with open(os.path.join(SRC, "css__pack-rules.css"), "w", encoding="utf-8") as f:
                    f.write("/* TC authored CSS rules matching the pack selectors, read from document.styleSheets on tc3 (m) */\n")
                    f.write("\n".join(css["rules"]))
                    f.write("\n\n/* keyframes referenced */\n")
                    for k, v in css["kf"].items():
                        if k in used or re.search(r"shake|bounce|tcp|pack|nudge|wiggle", k, re.I):
                            f.write(v + "\n")
                out["css_counts"] = {"rules": len(css["rules"]), "kf": len(css["kf"]), "errs": css["errs"][:10], "used_kf": sorted(used)}
                for name in ("product-form", "variant-selects", "size-chart-modal-tiles", "general-modal", "product-gallery", "sticky-add-to-cart", "mobile-bottom-bar", "delivery-promise-wc"):
                    src = await pg.evaluate("(n) => { const c = customElements.get(n); return c ? c.toString() : null; }", name)
                    if src:
                        with open(os.path.join(SRC, "ctor__%s.js" % name), "w", encoding="utf-8") as f:
                            f.write(src)
            await pg.context.close()
    H.dump(out, "behaviour/s02_tc_struct")
    for site in ("tc3", "tc1", "tc6"):
        o = out[site]
        print("==", site, o["url"])
        print(" piData", json.dumps(o["piData"])[:900])
        print(" tiers", json.dumps([(t["value"].split('/')[-1], t["ds"], t["checked"]) for t in (o["tiers"] or [])])[:900])
        print(" submit", json.dumps({k: o["submit"][k] for k in ("ds", "disabled", "text")} if o["submit"] else None)[:600])
        print(" mainVs", json.dumps([{k: v[k] for k in ("display", "sizes", "header")} for v in o["mainVs"]])[:400])
        print(" tcp", json.dumps({k: (o["tcp"] or {}).get(k) for k in ("ds", "wrapperCls", "wrapperDisplay", "count")})[:600])
        for pc in o["productColors"]:
            print(" pc inTcp=%s edit=%s byo=%s plus=%s toggle=%s display=%r inputs=%d" % (pc["inTcp"], pc["edit"], pc["byo"], pc["plus"], pc["toggle"], pc["colorDisplay"], len(pc["inputs"])))
        print(" packs", json.dumps(o.get("packs"))[:700])
        print(" bundles", json.dumps(o.get("bundles"))[:500])
        print(" jsonKeys", o.get("jsonKeys"))
    print("css", out.get("css_counts"))

asyncio.run(main())
