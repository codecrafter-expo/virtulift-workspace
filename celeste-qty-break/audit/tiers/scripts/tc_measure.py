"""TC tiers: measure <product-pack-selector> on tc1/tc3/tc6 at the given viewports.

usage: python tc_measure.py tc3 m d      (one browser, one load per site x viewport)
"""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import lib as L
H = L.H

CSS_RE = r"pack-selector|best-deal|shop-singles|saving-amount|loading__spinner|\.spinner|\bspinner\b|liquid-pdp__ui\b|pd-style-|visually-hidden|anim-slide-up|product-pack-selector|your-cut|variant-selector-wrapper|product-colors"

MEASURE_JS = r"""() => {
  const T = window.__tm; const pps = document.querySelector('product-pack-selector');
  if (!pps) return {found: false};
  const wrap = pps.querySelector('.liquid-pdp__pack-selector-wrapper');
  const p = wrap && wrap.querySelector(':scope > p');
  const btns = pps.querySelector('.liquid-pdp__pack-selector-buttons');
  const labels = btns ? [...btns.querySelectorAll(':scope > label')] : [];
  const tiers = labels.map(l => {
    const inp = l.querySelector('input');
    const nameEl = l.querySelector(':scope > div:not(.best-deal-badge):not(.loading__spinner), :scope > span');
    return {label: T.m(l, true), labelAttrs: T.attrs(l), checked: !!(inp && inp.checked), input: T.attrs(inp),
            inputCs: inp ? T.pick(inp) : null,
            name: T.m(nameEl), small: T.m(l.querySelector('small')), money: T.m(l.querySelector('small .money')),
            badge: T.m(l.querySelector('.best-deal-badge'), true), spinner: T.m(l.querySelector('.loading__spinner')),
            spinnerSvg: T.m(l.querySelector('.loading__spinner svg'))};
  });
  const prev = T.prevVisible(pps), next = T.nextVisible(pps);
  const col = document.getElementById('liquid-pdp-ui') || pps.parentElement;
  const nb = el => el ? {tag: el.tagName.toLowerCase(), cls: el.getAttribute('class'), rect: T.rect(el), boxes: T.boxes(el),
                         trect: T.textRect(el), cs: T.pick(el), text: (el.innerText || '').trim().replace(/\s+/g, ' ').slice(0, 80)} : null;
  // the first label line + first row of the next block (Colors)
  let nextHead = null, nextRow = null;
  if (next) {
    const h = next.querySelector('p, .liquid-pdp__product-colors-label, [class*=label]'); nextHead = T.m(h);
    const kids = [...next.querySelectorAll('label, button, a, img, [class*=tile], [class*=swatch]')].filter(T.visible);
    if (kids.length) { const top = Math.min(...kids.map(k => k.getBoundingClientRect().top));
      const row = kids.filter(k => Math.abs(k.getBoundingClientRect().top - top) < 4);
      const xs = row.map(k => k.getBoundingClientRect());
      nextRow = {n: row.length, x: Math.min(...xs.map(r => r.left)), r: Math.max(...xs.map(r => r.right)), y: top + scrollY,
                 first: T.m(row[0])}; }
  }
  let prevRow = null;
  if (prev) {
    const kids = [...prev.querySelectorAll('label, button, a, [role=radio], input[type=radio] + label')].filter(T.visible);
    if (kids.length) { const bot = Math.max(...kids.map(k => k.getBoundingClientRect().bottom));
      const row = kids.filter(k => Math.abs(k.getBoundingClientRect().bottom - bot) < 4);
      const xs = row.map(k => k.getBoundingClientRect());
      prevRow = {n: row.length, x: Math.min(...xs.map(r => r.left)), r: Math.max(...xs.map(r => r.right)), b: bot + scrollY,
                 first: T.m(row[0]), last: T.m(row[row.length - 1])}; }
  }
  const vars = {}; const cs = getComputedStyle(pps);
  for (const v of ['--pdp-ui-gap', '--brand-black', '--brand-green', '--brand-red', '--brand-gray-light', '--brand-gray-medium',
                   '--brand-gray-dark', '--light-gray-border', '--brand-gray-medium-dark', '--font-body-family', '--font-heading-family'])
    vars[v] = cs.getPropertyValue(v).trim();
  return {found: true, url: location.pathname, vw: innerWidth, dpr: devicePixelRatio,
    pps: T.m(pps), ppsAttrs: T.attrs(pps), wrap: T.m(wrap), qtyLine: T.m(p), qtyLabel: T.m(p && p.querySelector('span')),
    qtyValue: T.m(pps.querySelector('.liquid-pdp__pack-selector-current-value')),
    buttons: T.m(btns), buttonsAttrs: T.attrs(btns), tiers,
    singlesBtn: T.m(pps.querySelector('.liquid-pdp__shop-singles-btn')),
    col: nb(col), prev: nb(prev), next: nb(next), prevRow, nextRow, nextHead, vars,
    html: pps.outerHTML.replace(/\s{2,}/g, ' ').slice(0, 12000)};
}"""

PRICE_JS = r"""() => { const pr = document.querySelector('.liquid-pdp__price-row'); const t = pr ? pr.innerText.replace(/\s+/g, ' ').trim() : null;
  let meta = null; try { meta = window.ShopifyAnalytics && ShopifyAnalytics.meta && ShopifyAnalytics.meta.product ?
     {id: ShopifyAnalytics.meta.product.id, variants: (ShopifyAnalytics.meta.product.variants || []).slice(0, 3).map(v => ({price: v.price, name: v.name}))} : null; } catch (e) {}
  // colour swatches on the page (for the "N colors" check on the Singles page)
  const pc = document.querySelector('product-colors');
  const sw = pc ? [...pc.querySelectorAll('input[type=radio], [data-color], .liquid-pdp__product-color-swatch, a[href*="/products/"]')] : [];
  const colorAttr = pc ? (pc.getAttribute('data-color-list') || null) : null;
  return {priceRow: t, meta, pcSwatchCount: sw.length, pcSample: sw.slice(0, 3).map(e => e.outerHTML.slice(0, 200)), colorAttr,
          pcText: pc ? pc.innerText.replace(/\s+/g, ' ').slice(0, 200) : null}; }"""


async def run(site, vp, s, first):
    pg = await s.open(site, vp)
    await L.inject(pg)
    await H.to(pg, "product-pack-selector")
    how = await L.wait_visible(pg, "product-pack-selector")
    await L.settle_anims(pg)
    data = await pg.evaluate(MEASURE_JS)
    data["visibleHow"] = how
    data["price"] = await pg.evaluate(PRICE_JS)
    if first:
        data["cssRules"] = await pg.evaluate(L.CSS_RULES_JS, CSS_RE)
        data["elementSource"] = await pg.evaluate("""() => { const C = customElements.get('product-pack-selector');
            return C ? C.toString().slice(0, 60000) : null; }""")
        data["keyframes"] = await pg.evaluate(L.KEYFRAMES_JS, ["spinner", "rotator", "rotate", "dash", "spin", "slideUp", "slide-up", "fadeInUp"])
    H.dump(data, "tiers/tc_%s_%s" % (site, vp))
    # screenshots: the element (pad 8) and a context strip (block above -> first row below)
    await H.shot(pg, "product-pack-selector", "tiers/tc_%s_%s" % (site, vp), pad=8)
    top = data["prev"]["rect"]["y"] if data.get("prev") else data["pps"]["rect"]["y"] - 40
    nr = data.get("nextRow")
    bot = (nr["y"] + 50) if nr else data["pps"]["rect"]["b"] + 60
    col = data["col"]["rect"]
    box = {"x": max(0, col["x"] - 4), "y": top - 6, "w": min(col["w"] + 8, data["vw"] - max(0, col["x"] - 4)), "h": bot - top + 12}
    await pg.evaluate("(b) => window.scrollTo(0, b.y - Math.max(10, (innerHeight - b.h) / 2))", box)
    await pg.wait_for_timeout(500)
    await L.clip_shot(pg, box, "tiers/tc_%s_%s_context" % (site, vp))
    print(site, vp, how, "tiers:", [(t["name"]["text"] if t["name"] else None, t["checked"], t["label"]["rect"]["w"], t["label"]["rect"]["h"]) for t in data["tiers"]],
          "| qty:", data["qtyValue"]["text"] if data.get("qtyValue") else None, "| price:", (data["price"]["priceRow"] or "")[:80])
    await pg.context.close()


async def main():
    site, vps = sys.argv[1], sys.argv[2:]
    async with H.session() as s:
        for i, vp in enumerate(vps):
            await run(site, vp, s, first=(i == 0))

asyncio.run(main())
