# ADVERSARIAL re-check of the "live size-chart strip is identical across lengths" claim.
# Read-only. Nothing written to any theme, nothing added to cart.
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H

INV = r"""() => {
  const vis = el => {
    const cs = getComputedStyle(el); const r = el.getBoundingClientRect();
    return {off: !!el.offsetParent, disp: cs.display, visb: cs.visibility, op: cs.opacity,
            w: Math.round(r.width), h: Math.round(r.height), y: Math.round(r.y),
            inDialog: !!el.closest('dialog,[role=dialog],.pdp-modal,[class*=drawer],[class*=sheet]')};
  };
  const out = {theme: (window.Shopify&&Shopify.theme)?{id:Shopify.theme.id,role:Shopify.theme.role}:null,
               href: location.href, vw: innerWidth};
  // ALL buttons that look like a Length control, with where they live
  out.len_btns = [...document.querySelectorAll('[data-option-position]')]
    .filter(b => /7\/8|full/i.test(b.dataset.optionValue||''))
    .map(b => ({val: b.dataset.optionValue, pos: b.dataset.optionPosition,
                active: b.classList.contains('active'), aria: b.getAttribute('aria-checked'),
                cls: b.className.slice(0,90), parent: (b.parentElement&&b.parentElement.className||'').slice(0,70),
                vis: vis(b)}));
  // ALL size buttons
  out.size_btns = [...document.querySelectorAll('.pdp-size-option-block .pdp-size-btn')]
    .map(b => ({val: b.dataset.optionValue, txt:(b.innerText||'').trim().slice(0,12),
                active: b.classList.contains('active'), cls: b.className.slice(0,70), vis: vis(b)}));
  // the strip
  out.strip = [...document.querySelectorAll('.bsc-size-measure, .bsc-size-measure__row')]
    .map(e => ({id: e.id||e.className, hidden: e.hidden,
                t: (e.innerText||'').replace(/\s+/g,' ').trim().slice(0,160), vis: vis(e)}));
  return out;
}"""

READ = r"""() => [...document.querySelectorAll('.bsc-size-measure, .bsc-size-measure__row')]
  .map(e => {const cs=getComputedStyle(e); const r=e.getBoundingClientRect();
    return {id: e.id||e.className, hidden: e.hidden, off: !!e.offsetParent, disp: cs.display,
            w: Math.round(r.width), h: Math.round(r.height),
            t: (e.innerText||'').replace(/\s+/g,' ').trim().slice(0,160)};})"""

# state of the length option + whatever the theme thinks the current variant is
STATE = r"""() => {
  const act = [...document.querySelectorAll('[data-option-position="2"]')]
    .map(b => ({val: b.dataset.optionValue, active: b.classList.contains('active'),
                sel: b.classList.contains('is-selected'), aria: b.getAttribute('aria-checked')}));
  const inp = document.querySelector('form[action*="/cart/add"] [name="id"]');
  return {opt2: act, variant_input: inp ? inp.value : null, url: location.search,
          len_label: (document.querySelector('[data-option-label="2"], .pdp-option-group:nth-of-type(2) .pdp-option-value')||{}).innerText || null};
}"""

async def main():
    res = {}
    async with H.session() as s:
        for vp in ("d", "m"):
            pg = await s.open("pk_live", vp)
            await H.sweep(pg); await pg.wait_for_timeout(1500)
            r = {"inventory_before_any_click": await pg.evaluate(INV)}
            r["state_fresh"] = await pg.evaluate(STATE)
            r["strip_fresh"] = await pg.evaluate(READ)

            # --- step 1: click the VISIBLE size S button (by text, not index) ---
            r["size_click"] = await pg.evaluate(r"""async () => {
              const btns = [...document.querySelectorAll('.pdp-size-option-block .pdp-size-btn')]
                 .filter(b => (b.dataset.optionValue||'').trim() === 'S' && b.offsetParent);
              if (!btns.length) return {clicked: false, reason: 'no visible S button'};
              btns[0].click(); await new Promise(r=>setTimeout(r,900));
              return {clicked: true, n_visible_S: btns.length};
            }""")
            r["after_size_strip"] = await pg.evaluate(READ)
            r["after_size_state"] = await pg.evaluate(STATE)

            # --- step 2: click each Length value that is actually VISIBLE, verifying state changed ---
            walk = []
            for want in ("7/8", "Full"):
                step = await pg.evaluate(r"""async (want) => {
                  const btns = [...document.querySelectorAll('[data-option-position="2"]')]
                    .filter(b => new RegExp('^'+want.replace('/','\/'),'i').test(b.dataset.optionValue||''));
                  const visB = btns.filter(b => b.offsetParent);
                  const target = visB[0] || btns[0];
                  if (!target) return {clicked:false, want, n_total:btns.length};
                  const before = {active: target.classList.contains('active'),
                                  visible: !!target.offsetParent};
                  target.click(); await new Promise(r=>setTimeout(r,1200));
                  return {clicked:true, want, val: target.dataset.optionValue,
                          n_total: btns.length, n_visible: visB.length, used_visible: !!visB.length,
                          before, after_active: target.classList.contains('active')};
                }""", want)
                step["strip"] = await pg.evaluate(READ)
                step["state"] = await pg.evaluate(STATE)
                walk.append(step)
            r["length_walk"] = walk

            # --- step 3: does the strip's own JS have a length-aware updater? ---
            r["updater"] = await pg.evaluate(r"""() => {
              const el = document.querySelector('.bsc-size-measure');
              return {has_dataset: el ? Object.assign({}, el.dataset) : null,
                      fn: typeof window.bscSizeMeasure, 
                      globals: Object.keys(window).filter(k=>/bsc|sizechart|sizeMeasure/i.test(k)).slice(0,20)};
            }""")
            await H.page_shot(pg, "sizechart_verify/pk_live_%s" % vp, full=False)
            res[vp] = r
    H.dump(res, "research/verify_sizechart_claim")
    print(json.dumps(res, indent=1, ensure_ascii=False)[:20000])

asyncio.run(main())
