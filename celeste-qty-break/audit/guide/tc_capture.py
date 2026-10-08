"""Read-only capture of True Classic's Length "Compare" link + popup and its "Size Guide" popup, at 390 and 1440.
Writes audit/data/guide/tc_<vp>.json (every element in each popup: rect, text, the CSS that matters) and screenshots
to audit/shots/guide/. Never adds to cart.

    python audit/guide/tc_capture.py
"""
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import harness as H  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), "data", "guide")
URL = "https://www.trueclassictees.com/products/classic-long-sleeve-crew-neck-tee-3-pack"
PROPS = ["display", "position", "zIndex", "width", "height", "maxWidth", "maxHeight", "padding", "margin", "gap", "rowGap", "columnGap",
         "gridTemplateColumns", "flexDirection", "alignItems", "justifyContent", "fontFamily", "fontSize", "fontWeight", "fontStyle",
         "lineHeight", "letterSpacing", "textTransform", "textDecorationLine", "textUnderlineOffset", "textAlign", "color",
         "backgroundColor", "backgroundImage", "border", "borderTop", "borderRadius", "boxShadow", "opacity", "overflow", "objectFit",
         "aspectRatio", "cursor", "transform", "transition", "backdropFilter", "inset", "top", "right", "bottom", "left"]

DUMP_JS = """([root, props]) => {
  const el = root; if (!el) return null;
  const out = [];
  const walk = (n, depth) => {
    if (!(n instanceof Element) || depth > 14) return;
    const cs = getComputedStyle(n); if (cs.display === 'none') return;
    const r = n.getBoundingClientRect();
    const o = {tag: n.tagName, cls: (n.className && n.className.baseVal === undefined ? String(n.className) : '').slice(0, 120), id: n.id || '',
               depth, rect: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)],
               text: [...n.childNodes].filter(c => c.nodeType === 3).map(c => c.textContent.trim()).join(' ').slice(0, 120)};
    if (n.tagName === 'IMG') { o.src = n.currentSrc || n.src; o.nat = [n.naturalWidth, n.naturalHeight]; o.alt = n.alt; }
    if (n.tagName === 'svg') o.svg = n.outerHTML.slice(0, 600);
    for (const p of props) o[p] = cs[p];
    const before = getComputedStyle(n, '::before'), after = getComputedStyle(n, '::after');
    if (before.content && before.content !== 'none') o.before = {content: before.content, border: before.border, width: before.width, height: before.height, bg: before.backgroundColor};
    if (after.content && after.content !== 'none') o.after = {content: after.content, border: after.border, width: after.width, height: after.height, bg: after.backgroundColor};
    out.push(o);
    for (const c of n.children) walk(c, depth + 1);
  };
  walk(el, 0);
  return out;
}"""

FIND_MODAL_JS = """(needle) => {
  // the visible element containing the needle text, then up to the outermost fixed/absolute layer below <body>
  const all = [...document.querySelectorAll('body *')].filter(e => e.offsetParent !== null || getComputedStyle(e).position === 'fixed');
  const hit = all.find(e => [...e.childNodes].some(c => c.nodeType === 3 && c.textContent.trim().toLowerCase().includes(needle.toLowerCase())));
  if (!hit) return null;
  let n = hit, layer = null;
  while (n && n !== document.body) { const cs = getComputedStyle(n); if (cs.position === 'fixed' || n.tagName === 'DIALOG') layer = n; n = n.parentElement; }
  (layer || hit).setAttribute('data-cap-layer', '1');
  hit.setAttribute('data-cap-hit', '1');
  return {layer: !!layer, tag: (layer || hit).tagName, cls: String((layer || hit).className).slice(0, 100)};
}"""


async def run(vp):
    res = {"vp": vp, "url": URL}
    async with H.session() as s:
        if s.browser is None:
            s.browser = await s.pw.chromium.launch(headless=True)
        ctx = await s.browser.new_context(**H.VIEWPORTS[vp]); s.contexts.append(ctx)
        pg = await ctx.new_page()
        await pg.goto(URL, wait_until="domcontentloaded", timeout=90000)
        await pg.wait_for_timeout(6000)
        # no popup sweep here: it hides TC's own modals. Decline cookies only (privacy-preserving choice).
        await pg.evaluate("() => { const b = document.querySelector('#shopify-pc__banner__btn-decline'); if (b) b.click(); }")
        await pg.wait_for_timeout(800)
        # ---- the Length row and its Compare link
        res["length_row"] = await pg.evaluate("""() => {
          const c = document.querySelector('open-length-comparison[data-comparison-type="regular-tall"], open-length-comparison[data-comparison-type="length"], .liquid-pdp__length-toggle-heading .liquid-pdp__compare-lengths-link');
          if (!c) return null;
          c.scrollIntoView({block: 'center'});
          const row = c.parentElement; row.setAttribute('data-cap-lenrow', '1'); c.setAttribute('data-cap-compare', '1');
          return {row: row.outerHTML.slice(0, 1500)};
        }""")
        await pg.wait_for_timeout(600)
        res["length_row_css"] = await pg.evaluate(DUMP_JS, [await pg.evaluate_handle("() => document.querySelector('[data-cap-lenrow]')"), PROPS]) if res["length_row"] else None
        await H.shot(pg, "[data-cap-lenrow]", "guide/tc_%s_length_row" % vp, pad=12) if res["length_row"] else None
        # ---- open the length comparison
        if res["length_row"]:
            await pg.locator("[data-cap-compare]").click()
            await pg.wait_for_timeout(2500)
            res["compare_layer"] = await pg.evaluate(FIND_MODAL_JS, "")  # placeholder, replaced below
            res["compare_dialog"] = await pg.evaluate("""() => {
              const lm = document.querySelector('length-comparison-modal.is-open'); if (lm) { lm.setAttribute('data-cap-cmp', '1'); lm.setAttribute('data-cap-cmp-top', '1'); return {tag: lm.tagName, cls: String(lm.className), html: lm.outerHTML.slice(0, 2500)}; }
              const cand = [...document.querySelectorAll('dialog[open], [role=dialog], [aria-modal=true], [class*=modal], [class*=comparison], [class*=drawer]')].filter(e => { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return r.width > 150 && r.height > 150 && cs.visibility !== 'hidden' && cs.display !== 'none' && +cs.opacity > 0.05 && r.bottom > 0 && r.top < innerHeight; });
              const withImg = cand.filter(e => e.querySelector('img'));
              const el = (withImg[withImg.length - 1] || cand[cand.length - 1]); if (!el) return null;
              el.setAttribute('data-cap-cmp', '1');
              let top = el; while (top.parentElement && top.parentElement !== document.body) top = top.parentElement; top.setAttribute('data-cap-cmp-top', '1');
              return {tag: el.tagName, cls: String(el.className).slice(0, 120), html: el.outerHTML.slice(0, 2500)};
            }""")
            if res["compare_dialog"]:
                res["compare_css"] = await pg.evaluate(DUMP_JS, [await pg.evaluate_handle("() => document.querySelector('[data-cap-cmp-top]')"), PROPS])
                await H.page_shot(pg, "guide/tc_%s_compare_open" % vp)
            await pg.evaluate("() => { const x = document.querySelector('length-comparison-modal.is-open .js-close'); if (x) x.click(); }")
            await pg.wait_for_timeout(800)
        # ---- the Size Guide
        res["size_link"] = await pg.evaluate("""() => {
          const m = document.querySelector('length-comparison-modal.is-open'); if (m) { const x = m.querySelector('.js-close'); if (x) x.click(); }
          const el = document.querySelector('open-size-chart.liquid-pdp__size-chart-button'); if (!el) return null;
          el.scrollIntoView({block: 'center'}); el.setAttribute('data-cap-sizelink', '1');
          const row = el.closest('.liquid-pdp__size-heading, .size-options-wrapper, div'); if (row) row.setAttribute('data-cap-sizerow', '1');
          return {tag: el.tagName, cls: String(el.className).slice(0, 120), html: el.outerHTML.slice(0, 600)};
        }""")
        await pg.wait_for_timeout(900)
        if res["size_link"]:
            res["size_row_css"] = await pg.evaluate(DUMP_JS, [await pg.evaluate_handle("() => document.querySelector('[data-cap-sizerow]')"), PROPS])
            await pg.locator("[data-cap-sizelink]").click()
            await pg.wait_for_timeout(2500)
            res["size_dialog"] = await pg.evaluate("""() => {
              const sm = document.querySelector('size-chart-modal-tiles'); if (sm && getComputedStyle(sm).display !== 'none') { sm.setAttribute('data-cap-size', '1'); sm.setAttribute('data-cap-size-top', '1'); return {tag: sm.tagName, cls: String(sm.className), html: sm.outerHTML.slice(0, 8000)}; }
              const all = [...document.querySelectorAll('body *')];
              const hit = all.find(e => [...e.childNodes].some(c => c.nodeType === 3 && /find your size at a glance/i.test(c.textContent)) && e.getBoundingClientRect().height > 0 && e.getBoundingClientRect().top < innerHeight && e.getBoundingClientRect().bottom > 0);
              if (!hit) return null;
              let n = hit, card = null;
              while (n && n !== document.body) { const cs = getComputedStyle(n); const r = n.getBoundingClientRect();
                if (!card && cs.backgroundColor !== 'rgba(0, 0, 0, 0)' && r.width > 250) card = n; n = n.parentElement; }
              let top = hit; while (top.parentElement && top.parentElement !== document.body) top = top.parentElement;
              (card || hit).setAttribute('data-cap-size', '1'); top.setAttribute('data-cap-size-top', '1');
              return {tag: (card || hit).tagName, cls: String((card || hit).className).slice(0, 120), html: (card || hit).outerHTML.slice(0, 6000)};
            }""")
            if res["size_dialog"]:
                res["size_css"] = await pg.evaluate(DUMP_JS, [await pg.evaluate_handle("() => document.querySelector('[data-cap-size-top]')"), PROPS])
                await H.page_shot(pg, "guide/tc_%s_size_open" % vp)
                # KGS
                await pg.evaluate("""() => { const b = [...document.querySelectorAll('[data-cap-size] button, [data-cap-size] label, [data-cap-size] [role=tab], [data-cap-size] span')].find(e => /^\\s*kgs\\s*$/i.test(e.textContent)); if (b) b.click(); }""")
                await pg.wait_for_timeout(700)
                res["size_kgs_text"] = await pg.evaluate("() => document.querySelector('[data-cap-size]').innerText")
                await H.page_shot(pg, "guide/tc_%s_size_kgs" % vp)
    return res


async def main():
    os.makedirs(OUT, exist_ok=True)
    for vp in ("m", "d"):
        r = await run(vp)
        json.dump(r, open(os.path.join(OUT, "tc_%s.json" % vp), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(vp, "length row:", bool(r.get("length_row")), "| compare popup:", bool(r.get("compare_dialog")),
              "| size link:", bool(r.get("size_link")), "| size popup:", bool(r.get("size_dialog")))


if __name__ == "__main__":
    asyncio.run(main())
