"""Tear down True Classic's cross-product option rows (Length / Hem) - markup, styles, behaviour.

Writes audit/data/research/tc_switchers.json and audit/shots/research/*.png .
True Classic needs no CelesteQAbot tag (not a Celeste host) but harness imports it anyway.
Run:  python audit/probe_tc_switchers.py
"""
import celeste_qa_ua  # noqa: F401
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import harness as H  # noqa: E402

# the three pages asked for; classic-crew-neck-tee 404s so a real single stands in
H.URLS["tcp6"] = "https://www.trueclassictees.com/products/seasonal-classic-crews-neck-6-pack"
H.URLS["tcs"] = "https://www.trueclassictees.com/products/black-short-classic-crew-neck"
H.URLS["tc404"] = "https://www.trueclassictees.com/products/classic-crew-neck-tee"

OUT = os.path.join(HERE, "data", "research")
SHOT = os.path.join(HERE, "shots", "research")

PROPS = ["display", "position", "flexDirection", "alignItems", "justifyContent", "gap", "rowGap", "columnGap",
         "gridTemplateColumns", "width", "height", "minHeight", "padding", "margin", "marginBottom", "marginTop",
         "fontFamily", "fontSize", "fontWeight", "lineHeight", "letterSpacing", "textTransform",
         "textDecorationLine", "textAlign", "color", "backgroundColor", "borderTopWidth", "borderTopStyle",
         "borderTopColor", "borderBottomWidth", "borderBottomColor", "borderLeftWidth", "borderRightWidth",
         "borderColor", "borderRadius", "boxShadow", "opacity", "cursor", "flex", "flexGrow", "flexBasis",
         "whiteSpace", "overflow", "transition", "zIndex", "visibility", "pointerEvents", "aspectRatio",
         "objectFit", "objectPosition", "maxWidth", "maxHeight", "inset", "transform"]

MEASURE = r"""(props) => {
  const num = n => Math.round(n * 100) / 100;
  const cs = e => { const o = {}; const s = getComputedStyle(e); for (const p of props) o[p] = s[p]; return o; };
  const rect = e => { const r = e.getBoundingClientRect();
    return {x: num(r.x), y: num(r.y + scrollY), w: num(r.width), h: num(r.height)}; };
  const attrs = e => { const o = {}; for (const a of e.attributes) o[a.name] = a.value.length > 160 ? a.value.slice(0,160)+'...' : a.value; return o; };
  const node = e => e ? {tag: e.tagName.toLowerCase(), attrs: attrs(e), text: (e.innerText||'').replace(/\s+/g,' ').trim().slice(0,90),
                         rect: rect(e), css: cs(e)} : null;
  const pb = (e, w) => { const s = getComputedStyle(e, w); const o = {content: s.content}; for (const p of props) o[p] = s[p]; return o; };

  const out = {url: location.href, vw: innerWidth, rows: [], order: [], modals: [], sizeRow: null, packRow: null,
               colorRow: null, productInfo: null, hasOptionsPoc: null};

  const pi = document.querySelector('product-info');
  if (pi) { out.productInfo = {attrs: attrs(pi)}; out.hasOptionsPoc = pi.dataset.optionsPoc || null; }

  // every cross-product option row
  for (const ps of document.querySelectorAll('product-style')) {
    const heading = ps.querySelector('[class*="toggle-heading"]');
    const labelP  = ps.querySelector('.liquid-pdp__style-toggle-label');
    const strong  = labelP ? labelP.querySelector('strong') : null;
    const link    = ps.querySelector('open-length-comparison, .liquid-pdp__compare-lengths-link');
    const linkTtl = link ? link.querySelector('.liquid-pdp__compare-link-title') : null;
    const sw      = ps.querySelector('[role="radiogroup"]');
    const opts    = [...ps.querySelectorAll('label')];
    out.rows.push({
      ariaLabel: sw ? sw.getAttribute('aria-label') : null,
      inputName: ps.querySelector('input') ? ps.querySelector('input').name : null,
      wrapper: node(ps),
      heading: node(heading),
      labelP:  node(labelP),
      strong:  node(strong),
      link:    node(link),
      linkTitle: node(linkTtl),
      linkBefore: link ? pb(link, '::before') : null,
      linkAfter:  link ? pb(link, '::after')  : null,
      switch:  node(sw),
      options: opts.map(l => { const i = l.querySelector('input'); const sp = l.querySelector('span');
        return {label: node(l), span: node(sp), labelBefore: pb(l,'::before'), labelAfter: pb(l,'::after'),
                checked: i ? i.checked : null, disabled: i ? i.disabled : null,
                ariaDisabled: l.getAttribute('aria-disabled'),
                input: i ? {attrs: attrs(i), css: cs(i)} : null,
                spinner: !!l.querySelector('.loading__spinner'),
                spinnerHidden: l.querySelector('.loading__spinner') ? l.querySelector('.loading__spinner').classList.contains('hidden') : null}; }),
      outerHTML: ps.outerHTML.replace(/\s+/g, ' ').slice(0, 7000)
    });
  }

  // size / pack / colour rows for ordering + state
  const sizeWrap = document.querySelector('.liquid-pdp__variant-selector-wrapper');
  if (sizeWrap) out.sizeRow = {node: node(sizeWrap),
    chips: [...sizeWrap.querySelectorAll('label')].map(l => { const i=l.querySelector('input');
      return {v: i?i.value:null, checked: i?i.checked:null, disabled: i?i.disabled:null,
              ariaDisabled: l.getAttribute('aria-disabled'), cls: l.className,
              css: cs(l), rect: rect(l)}; })};
  const pk = document.querySelector('product-pack-selector');
  if (pk) out.packRow = {node: node(pk),
    chips: [...pk.querySelectorAll('label')].map(l => { const i=l.querySelector('input');
      return {size: i?i.dataset.size:null, v: i?i.value:null, checked: i?i.checked:null, cls: l.className}; })};
  const pc = document.querySelector('product-colors');
  if (pc) out.colorRow = {node: node(pc), checked: (() => { const i = pc.querySelector('input:checked');
      return i ? {value: i.value, productId: i.dataset.productId, colorPack: i.dataset.colorPack,
                  colorList: (i.dataset.colorList||'').slice(0,200)} : null; })(),
      count: pc.querySelectorAll('input').length};

  // DOM + visual order of the five blocks
  const marks = [['Size', '.liquid-pdp__variant-selector-wrapper'],
                 ['YourCutWrapper', '.js-your-cut-selector'],
                 ['Quantity', 'product-pack-selector'],
                 ['Colors', 'product-colors'],
                 ['CustomPack', '.t-custom-pack-wrapper'],
                 ['Form', 'product-form']];
  for (const [name, sel] of marks) {
    const e = document.querySelector(sel); if (!e) continue;
    out.order.push({name, sel, y: num(e.getBoundingClientRect().y + scrollY), display: getComputedStyle(e).display});
  }
  for (const ps of document.querySelectorAll('product-style')) {
    const sw = ps.querySelector('[role="radiogroup"]');
    out.order.push({name: 'ProductStyle:' + (sw ? sw.getAttribute('aria-label') : '?'),
                    sel: 'product-style', y: num(ps.getBoundingClientRect().y + scrollY),
                    display: getComputedStyle(ps).display});
  }
  out.order.sort((a, b) => a.y - b.y);

  for (const m of document.querySelectorAll('length-comparison-modal')) {
    const img = m.querySelector('img');
    out.modals.push({type: m.dataset.comparisonType, node: node(m),
      content: node(m.querySelector('.length-comparison-modal__content')),
      top: node(m.querySelector('.length-comparison-modal__top')),
      close: node(m.querySelector('.length-comparison-modal__close')),
      body: node(m.querySelector('.length-comparison-modal__body')),
      img: node(img),
      imgNatural: img ? {w: img.naturalWidth, h: img.naturalHeight, src: img.getAttribute('src'),
                         alt: img.alt, sizes: img.getAttribute('sizes'),
                         style: img.getAttribute('style')} : null,
      innerText: (m.innerText || '').replace(/\s+/g, ' ').trim(),
      outerHTML: m.outerHTML.replace(/\s+/g, ' ').slice(0, 2500)});
  }
  return out;
}"""

STATE = r"""() => {
  const pi = document.querySelector('product-info');
  const g = s => { const e = document.querySelector(s); return e ? (e.innerText||'').replace(/\s+/g,' ').trim() : null; };
  const checked = sel => { const i = document.querySelector(sel); return i ? i.value : null; };
  const rows = {};
  for (const ps of document.querySelectorAll('product-style')) {
    const sw = ps.querySelector('[role="radiogroup"]');
    const i = ps.querySelector('input:checked');
    const lab = ps.querySelector('.liquid-pdp__style-toggle-label');
    rows[sw ? sw.getAttribute('aria-label') : '?'] = {
      label: lab ? (lab.innerText||'').replace(/\s+/g,' ').trim() : null,
      checkedValue: i ? i.value : null,
      checkedDataValue: i ? i.parentNode.dataset.value : null,
      checkedProductId: i ? i.dataset.productId : null,
      checkedDataSize: i ? i.dataset.size : null,
      optionValues: [...ps.querySelectorAll('label')].map(l => l.dataset.value),
      optionTargets: [...ps.querySelectorAll('input')].map(i2 => i2.value)};
  }
  const pcIn = document.querySelector('product-colors input:checked');
  return {
    href: location.href,
    title: g('.liquid-pdp__product-title') || g('h1'),
    selectedSize: pi ? pi.dataset.selectedSize : null,
    productId: pi ? pi.dataset.productId : null,
    productHandle: pi ? pi.dataset.productHandle : null,
    productPackSize: pi ? pi.dataset.productPackSize : null,
    packQuantity: pi ? pi.dataset.packQuantity : null,
    variantId: pi ? pi.dataset.variantId : null,
    price: pi ? pi.dataset.productPriceFormatted || pi.dataset.productPrice : null,
    colorPack: pi ? pi.dataset.colorPack : null,
    formVariantInput: checked('product-form input[name="id"]'),
    sizeChecked: (() => { const i = document.querySelector('.liquid-pdp__variant-selector-buttons input:checked'); return i ? i.value : null; })(),
    sizeChips: [...document.querySelectorAll('.liquid-pdp__variant-selector-buttons label')].map(l => {
      const i = l.querySelector('input');
      return {v: i ? i.value : null, checked: i ? i.checked : null, disabled: i ? i.disabled : null,
              ariaDisabled: l.getAttribute('aria-disabled'), cls: l.className,
              opacity: getComputedStyle(l).opacity, display: getComputedStyle(l).display,
              textDecoration: getComputedStyle(l).textDecorationLine}; }),
    packChecked: (() => { const i = document.querySelector('product-pack-selector input:checked');
      return i ? {size: i.dataset.size, value: i.value, productId: i.dataset.productId} : null; })(),
    packOptions: [...document.querySelectorAll('product-pack-selector input')].map(i => i.dataset.size),
    colorChecked: pcIn ? {value: pcIn.value, productId: pcIn.dataset.productId,
                          colorPack: pcIn.dataset.colorPack,
                          colorList: (pcIn.dataset.colorList || '').slice(0, 260)} : null,
    colorCount: document.querySelectorAll('product-colors input').length,
    atcText: g('product-form button[type="submit"]'),
    rows: rows};
}"""


async def measure(s, key, vp):
    pg = await s.open(key, vp, wait_ms=7000)
    # scroll the option block into view so rects are real
    await pg.evaluate("() => { const e = document.querySelector('product-style'); if (e) e.scrollIntoView({block:'center'}); }")
    await pg.wait_for_timeout(1200)
    data = await pg.evaluate(MEASURE, PROPS)
    data["state"] = await pg.evaluate(STATE)
    os.makedirs(SHOT, exist_ok=True)
    try:
        await H.shot(pg, ".js-your-cut-selector", "research/%s_%s_rows" % (key, vp))
    except Exception as e:
        data["shot_err"] = repr(e)[:200]
    await H.page_shot(pg, "research/%s_%s_page" % (key, vp))
    return pg, data


async def click_switch(pg, aria_label, data_value, tag):
    """Click an option chip in the product-style row named aria_label; return before/after state + network."""
    reqs = []
    def on_req(r):
        if "trueclassictees.com" in r.url and r.resource_type in ("fetch", "xhr", "document"):
            reqs.append({"method": r.method, "url": r.url[:300], "type": r.resource_type})
    pg.on("request", on_req)
    nav = {"happened": False}
    pg.on("framenavigated", lambda f: nav.__setitem__("happened", True) if f == pg.main_frame else None)

    before = await pg.evaluate(STATE)
    sel = ("product-style:has([role=\"radiogroup\"][aria-label=\"%s\"]) label[data-value=\"%s\"]"
           % (aria_label, data_value))
    found = await pg.evaluate("(s) => !!document.querySelector(s)", sel)
    if not found:
        pg.remove_listener("request", on_req)
        return {"tag": tag, "error": "chip not found: " + sel, "before": before}
    reqs.clear()
    loading_seen = {"v": None}
    await pg.evaluate("""(s) => { const l = document.querySelector(s);
        window.__ldg = null;
        const mo = new MutationObserver(() => { if (l.classList.contains('loading')) window.__ldg = l.className; });
        mo.observe(l, {attributes: true, attributeFilter: ['class']});
        window.__mo = mo; }""", sel)
    await pg.locator(sel).first.scroll_into_view_if_needed()
    await pg.wait_for_timeout(300)
    await pg.locator(sel).first.click()
    await pg.wait_for_timeout(300)
    loading_seen["v"] = await pg.evaluate("() => window.__ldg")
    await pg.wait_for_timeout(5000)
    after = await pg.evaluate(STATE)
    pg.remove_listener("request", on_req)
    return {"tag": tag, "clicked": {"ariaLabel": aria_label, "dataValue": data_value, "selector": sel},
            "navigated_full_page": nav["happened"], "loading_class_during": loading_seen["v"],
            "requests": reqs[:25], "before": before, "after": after}


async def main():
    res = {"generated": "2026-10-08", "note": "True Classic cross-product option rows (Length / Hem)"}
    async with H.session() as s:
        # 0. the single-tee URL the brief named
        pg0 = await s.browser.new_page() if s.browser else None
        res["pages"] = {}

        for key in ("tcp6", "tc6", "tcs"):
            res["pages"][key] = {}
            for vp in ("d", "m"):
                pg, data = await measure(s, key, vp)
                res["pages"][key][vp] = data
                await pg.close()

        # behaviour: desktop, on the 6-pack
        pg, _ = await measure(s, "tcp6", "d")
        beh = []
        beh.append(await click_switch(pg, "Hem", "Classic Curved Hem", "hem_straight_to_curved"))
        await H.page_shot(pg, "research/tcp6_after_hem_curved")
        beh.append(await click_switch(pg, "Length", "Tall", "length_regular_to_tall"))
        await H.page_shot(pg, "research/tcp6_after_length_tall")
        res["behaviour_desktop"] = beh
        await pg.close()

        # availability: pick the biggest size first, then switch Length
        pg, _ = await measure(s, "tcp6", "d")
        pre = {}
        for size in ("3XL", "2XL", "XS"):
            ok = await pg.evaluate("""(sz) => { const l = [...document.querySelectorAll('.liquid-pdp__variant-selector-buttons label')]
                .find(x => (x.innerText||'').trim() === sz); if (!l) return false; l.click(); return true; }""", size)
            if ok:
                await pg.wait_for_timeout(3500)
                pre[size] = await pg.evaluate(STATE)
                break
        res["availability"] = {"size_preselect": pre}
        res["availability"]["switch_with_big_size"] = await click_switch(pg, "Length", "Short", "size3xl_then_length_short")
        await H.page_shot(pg, "research/tcp6_size_then_length")
        await pg.close()

        # compare modals
        pg, _ = await measure(s, "tcp6", "d")
        mod = {}
        for typ, label in (("hem", "Hem"), ("length", "Length")):
            await pg.evaluate("""(t) => { const b = document.querySelector(`open-length-comparison[data-comparison-type='${t}']`);
                if (b) b.click(); }""", typ)
            await pg.wait_for_timeout(1400)
            mod[typ] = await pg.evaluate(r"""(t) => {
              const m = document.querySelector(`length-comparison-modal[data-comparison-type='${t}']`);
              if (!m) return null; const num = n => Math.round(n*100)/100;
              const pick = e => { if (!e) return null; const s = getComputedStyle(e); const r = e.getBoundingClientRect();
                return {rect: {x:num(r.x), y:num(r.y), w:num(r.width), h:num(r.height)},
                        display: s.display, position: s.position, inset: s.inset, zIndex: s.zIndex,
                        background: s.backgroundColor, backdropFilter: s.backdropFilter, padding: s.padding,
                        borderRadius: s.borderRadius, maxWidth: s.maxWidth, width: s.width, height: s.height,
                        maxHeight: s.maxHeight, overflow: s.overflow, boxShadow: s.boxShadow,
                        objectFit: s.objectFit, objectPosition: s.objectPosition, aspectRatio: s.aspectRatio,
                        opacity: s.opacity, transform: s.transform, transition: s.transition,
                        alignItems: s.alignItems, justifyContent: s.justifyContent, flexDirection: s.flexDirection}; };
              return {isOpen: m.classList.contains('is-open'), inert: m.hasAttribute('inert'),
                      role: m.getAttribute('role'), ariaModal: m.getAttribute('aria-modal'),
                      ariaLabel: m.getAttribute('aria-label'),
                      modal: pick(m), content: pick(m.querySelector('.length-comparison-modal__content')),
                      top: pick(m.querySelector('.length-comparison-modal__top')),
                      close: pick(m.querySelector('.length-comparison-modal__close')),
                      body: pick(m.querySelector('.length-comparison-modal__body')),
                      img: pick(m.querySelector('img')),
                      innerText: (m.innerText||'').replace(/\s+/g,' ').trim(),
                      bodyScrollLocked: getComputedStyle(document.body).overflow};
            }""", typ)
            try:
                await H.page_shot(pg, "research/tcp6_modal_%s_d" % typ)
            except Exception:
                pass
            await pg.keyboard.press("Escape")
            await pg.wait_for_timeout(700)
        res["modals_desktop"] = mod
        await pg.close()

        # same modal on phone
        pg, _ = await measure(s, "tcp6", "m")
        await pg.evaluate("""() => { const b = document.querySelector("open-length-comparison[data-comparison-type='hem']"); if (b) b.click(); }""")
        await pg.wait_for_timeout(1400)
        res["modal_hem_mobile"] = await pg.evaluate(r"""() => {
          const m = document.querySelector("length-comparison-modal[data-comparison-type='hem']");
          if (!m) return null; const num = n => Math.round(n*100)/100;
          const pick = e => { if (!e) return null; const s = getComputedStyle(e); const r = e.getBoundingClientRect();
            return {rect:{x:num(r.x),y:num(r.y),w:num(r.width),h:num(r.height)}, position:s.position, inset:s.inset,
                    background:s.backgroundColor, padding:s.padding, borderRadius:s.borderRadius,
                    maxWidth:s.maxWidth, width:s.width, maxHeight:s.maxHeight, objectFit:s.objectFit,
                    objectPosition:s.objectPosition, zIndex:s.zIndex}; };
          return {isOpen:m.classList.contains('is-open'), modal:pick(m),
                  content:pick(m.querySelector('.length-comparison-modal__content')),
                  close:pick(m.querySelector('.length-comparison-modal__close')),
                  img:pick(m.querySelector('img')), innerText:(m.innerText||'').replace(/\s+/g,' ').trim()}; }""")
        try:
            await H.page_shot(pg, "research/tcp6_modal_hem_m")
        except Exception:
            pass
        await pg.close()

        # 404 check for the brief's single-tee URL
        pg = await s.browser.new_page()
        r = await pg.goto(H.URLS["tc404"], wait_until="domcontentloaded", timeout=60000)
        res["brief_single_url"] = {"url": H.URLS["tc404"], "status": r.status if r else None,
                                   "title": await pg.title()}
        await pg.close()

    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, "tc_switchers.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, ensure_ascii=False)
    print("wrote", p, os.path.getsize(p))


asyncio.run(main())
