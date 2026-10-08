"""Reproduce the owner's three reports on the LIVE pack page (read-only)."""
import celeste_qa_ua  # noqa: F401
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import harness as H  # noqa: E402

PRICE_JS = """() => {
  const sec = document.querySelector('[class*="pp-section-"]');
  const els = [...document.querySelectorAll('.pdp-price-display')];
  return els.map(e => ({cls: e.className, txt: (e.innerText||'').replace(/\s+/g,' ').trim(), mine: e.getAttribute('data-pk-mine') ? 1 : 0,
                        vis: e.offsetParent !== null, y: Math.round(e.getBoundingClientRect().y)}));
}"""
PROMO_JS = """() => {
  const out = [];
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = walk.nextNode())) {
    if (!/buy\s*2/i.test(n.nodeValue || '')) continue;
    const el = n.parentElement; if (!el) continue;
    const r = el.getBoundingClientRect();
    out.push({txt: (n.nodeValue||'').trim().slice(0,90), tag: el.tagName, cls: (el.className||'').toString().slice(0,110),
              vis: el.offsetParent !== null && r.width > 0, y: Math.round(r.y + scrollY),
              path: (function(e){const p=[];while(e&&e!==document.body){p.unshift(e.tagName.toLowerCase()+(e.className&&e.className.toString?'.'+e.className.toString().trim().split(/\s+/).slice(0,2).join('.'):''));e=e.parentElement;}return p.slice(-4).join(' > ');})(el)});
  }
  return out;
}"""
OPT_JS = """() => {
  const out = {};
  for (const sel of ['.pdp-option-row', '.pdp-option-label', '.pdp-size-grid', '.pdp-option-value', '[data-pk-size]', '[data-pk-len]']) {
    const els = [...document.querySelectorAll(sel)];
    out[sel] = els.slice(0, 3).map(e => { const cs = getComputedStyle(e); const r = e.getBoundingClientRect();
      return {txt: (e.innerText||'').replace(/\s+/g,' ').trim().slice(0,90), rect: [Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)],
              display: cs.display, cols: cs.gridTemplateColumns, br: cs.borderRadius, bw: cs.borderTopWidth, bc: cs.borderTopColor,
              bg: cs.backgroundColor, color: cs.color, fs: cs.fontSize, fw: cs.fontWeight, ff: cs.fontFamily.split(',')[0]}; });
  }
  return out;
}"""


async def main():
    out = {}
    async with H.session() as s:
        pg = await s.open("pk_live", "d", wait_ms=7000)
        await H.to(pg, ".clx-pk")
        out["price_initial"] = await pg.evaluate(PRICE_JS)
        out["promo"] = await pg.evaluate(PROMO_JS)
        out["opts"] = await pg.evaluate(OPT_JS)
        # what size / length controls exist?
        out["controls"] = await pg.evaluate("""() => {
          const g = s => [...document.querySelectorAll(s)].map(e => ({t:(e.innerText||e.value||'').trim().slice(0,24), cls:(e.className||'').toString().slice(0,80), tag:e.tagName, sel: e.getAttribute('aria-checked')||e.getAttribute('aria-pressed')||(e.checked?'checked':'')}));
          return {size: g('[data-pk-size], .pdp-size-option, .pdp-size-grid button, .pdp-size-grid label'),
                  len: g('[data-pk-len], .pdp-length-option, .pdp-option-length button, .pdp-option-length label')};
        }""")
        await H.page_shot(pg, "fix1/live_d_top")
        await H.page_shot(pg, "fix1/live_d_full", full=True)
    H.dump(out, "fix1_probe")
    print(json.dumps(out, indent=1)[:7000])

asyncio.run(main())
