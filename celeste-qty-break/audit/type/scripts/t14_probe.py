"""Code-row geometry (TC tc6 m vs Celeste us m @ 6-Pack) + where Celeste's leaked values come from (CDP matched rules).
2 page loads. Read-only: no Apply Code, no add to cart."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tinv as T
H = T.H

GEO_JS = r"""(sels) => { const o = {};
  for (const [k, s] of Object.entries(sels)) { const el = document.querySelector(s); if (!el) { o[k] = null; continue; }
    const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
    o[k] = {x: Math.round(r.x*100)/100, w: Math.round(r.width*100)/100, h: Math.round(r.height*100)/100, gap: cs.columnGap, flex: cs.flex,
            ws: cs.whiteSpace, pad: cs.paddingLeft + ' ' + cs.paddingRight, mt: cs.marginTop, lines: (() => { const rg = document.createRange(); rg.selectNodeContents(el); return rg.getClientRects().length; })()}; }
  return o; }"""


async def matched(cdp, selector):
    doc = await cdp.send('DOM.getDocument', {'depth': 0})
    q = await cdp.send('DOM.querySelector', {'nodeId': doc['root']['nodeId'], 'selector': selector})
    if not q.get('nodeId'):
        return None
    m = await cdp.send('CSS.getMatchedStylesForNode', {'nodeId': q['nodeId']})
    out = []
    for rm in m.get('matchedCSSRules', []):
        rule = rm['rule']; props = [p for p in rule['style']['cssProperties'] if p['name'] in ('line-height', 'text-underline-offset', 'text-rendering', 'font-size', 'letter-spacing') and p.get('value')]
        if props:
            out.append({'selector': rule['selectorList']['text'][:120], 'origin': rule.get('origin'), 'sheet': (rule.get('styleSheetId') or '')[:12],
                        'props': {p['name']: p['value'] for p in props}})
    inh = []
    for i, ie in enumerate(m.get('inherited', [])):
        for rm in ie.get('matchedCSSRules', []):
            rule = rm['rule']; props = [p for p in rule['style']['cssProperties'] if p['name'] in ('line-height', 'text-rendering') and p.get('value')]
            if props:
                inh.append({'depth': i + 1, 'selector': rule['selectorList']['text'][:120], 'props': {p['name']: p['value'] for p in props}})
    return {'own': out, 'inherited': inh[:8]}


async def main():
    res = {}
    async with H.session() as s:
        pg = await s.open("tc6", "m")
        await H.to(pg, "manual-discount-code")
        res["tc6_m"] = await pg.evaluate(GEO_JS, {"row": "manual-discount-code .pdp-discount-code__content", "details": "manual-discount-code .pdp-discount-code__details",
                                                   "name": "manual-discount-code .pdp-discount-code__name", "price": "manual-discount-code .pdp-discount-code__details .pdp-discount-code__price",
                                                   "offer": "manual-discount-code .pdp-discount-code__offer", "btn": "manual-discount-code .pdp-discount-code__button",
                                                   "ship": ".cart-summary__expected-shipping", "shipText": ".cart-summary__expected-shipping .expected-shipping__text"})
        pg2 = await s.open("us", "m")
        await H.sweep(pg2)
        await pg2.evaluate("() => { const i = document.querySelector('.clx-pk [data-pk-tier][value=\"6\"]'); i.closest('label').click(); }")
        await pg2.wait_for_timeout(1200)
        await H.to(pg2, ".clx-pk__dc")
        res["us_m_t6"] = await pg2.evaluate(GEO_JS, {"row": ".clx-pk__dc-content", "details": ".clx-pk__dc-details", "name": ".clx-pk__dc-name", "price": ".clx-pk__dc-details .clx-pk__dc-price",
                                                     "offer": ".clx-pk__dc-offer", "btn": ".clx-pk__dc-btn", "ship": ".clx-pk__ship", "shipText": ".clx-pk__ship-text"})
        cdp = await T.cdp_for(pg2)
        res["matched"] = {k: await matched(cdp, sel) for k, sel in {
            "toggle(+N More)": ".clx-pk [data-pk-colors-toggle]", "ship-free": ".clx-pk__ship-free", "ship-text": ".clx-pk__ship-text",
            "atc": ".clx-pk__atc", "price pk-t": "[data-pk-total]"}.items()}
        # popup nodes live on <body>
        await pg2.evaluate("() => { const b = document.querySelector('.clx-pk [data-pk-byo]'); b.click(); }")
        await pg2.wait_for_timeout(800)
        await pg2.evaluate("() => { const b = document.querySelector('.clx-pk [data-pk-slot-empty]'); b.click(); }")
        await pg2.wait_for_timeout(1200)
        res["matched"].update({k: await matched(cdp, sel) for k, sel in {
            "size guide": ".clx-pk-sheet__guide", "chip": ".clx-pk-sheet__chip", "confirm": ".clx-pk-sheet__confirm"}.items()})
        res["sheet_parent"] = await pg2.evaluate("() => document.querySelector('.clx-pk-sheet').parentElement.tagName")
        await pg2.evaluate("() => { const b = document.querySelector('.clx-pk-sheet [data-pk-close]'); if (b) b.click(); }")
    H.dump(res, "type/probe_coderow_and_sources")
    print(json.dumps({k: res[k] for k in ("tc6_m", "us_m_t6")}, indent=0))
    for k, v in res["matched"].items():
        print("==", k)
        if not v: print("  none"); continue
        for r in v["own"]: print("   own", r["origin"], r["selector"][:90], r["props"])
        for r in v["inherited"]: print("   inh", r["depth"], r["selector"][:90], r["props"])

asyncio.run(main())
