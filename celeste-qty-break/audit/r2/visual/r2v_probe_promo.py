"""Diagnose TC's late "FALL SALE" promo (one page load, read-only): what sits at the centre of the screen once it shows."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2common as C
H = C.H

PROBE = r"""() => {
  const VA = innerWidth * innerHeight, out = {};
  const desc = n => n ? (n.tagName + '#' + (n.id || '') + '.' + String(n.className && n.className.baseVal !== undefined ? n.className.baseVal : n.className || '').slice(0, 50)) : null;
  const el = document.elementFromPoint(innerWidth / 2, innerHeight / 2);
  const chain = []; let p = el;
  while (p) { if (p.nodeType === 1) { const cs = getComputedStyle(p); const r = p.getBoundingClientRect(); chain.push(desc(p) + ' pos=' + cs.position + ' z=' + cs.zIndex + ' pe=' + cs.pointerEvents + ' ' + Math.round(100 * r.width * r.height / VA) + '% shadow=' + !!p.shadowRoot); }
    p = p.parentElement || (p.getRootNode && p.getRootNode() !== document && p.getRootNode().host) || null; }
  out.center = chain.slice(0, 14);
  out.fixedBig = [...document.querySelectorAll('body *')].filter(e => { const cs = getComputedStyle(e); if (cs.position !== 'fixed' || cs.display === 'none' || cs.visibility === 'hidden') return false; const r = e.getBoundingClientRect(); return r.width * r.height > VA * 0.3; })
    .map(e => desc(e) + ' z=' + getComputedStyle(e).zIndex + ' audit=' + e.getAttribute('data-audit-hidden')).slice(0, 20);
  out.iframes = [...document.querySelectorAll('iframe')].map(f => { const r = f.getBoundingClientRect(); return desc(f) + ' ' + (f.src || '').slice(0, 90) + ' ' + Math.round(100 * r.width * r.height / VA) + '% ' + getComputedStyle(f).position; }).filter(s => !/ 0% /.test(s)).slice(0, 12);
  out.shadowHosts = [...document.querySelectorAll('body *')].filter(e => e.shadowRoot).map(e => desc(e)).slice(0, 20);
  out.text = [...document.querySelectorAll('body *')].filter(e => e.children.length === 0 && /FALL SALE|No, thanks|Yes, please|Enter your email/i.test(e.textContent || '') && e.getBoundingClientRect().width > 0)
    .map(e => { let q = e, top = null; while (q) { if (getComputedStyle(q).position === 'fixed') top = q; q = q.parentElement; } return desc(e) + ' <- fixedTop ' + desc(top) + ' audit=' + (top && top.getAttribute('data-audit-hidden')); }).slice(0, 10);
  return out;
}"""


async def main():
    async with H.session() as s:
        pg = await C.open_init(s, "tc3", "m", init_js=None)
        await pg.route("**/cart/add*", lambda r: r.abort())
        res = {}
        await pg.evaluate("() => { const el = document.querySelector('product-colors'); if (el) el.scrollIntoView({block: 'center'}); }")
        for i in range(16):                       # up to ~2 min: probe every 8s
            await pg.wait_for_timeout(8000)
            try:
                r = await asyncio.wait_for(pg.evaluate(PROBE), 25)
            except Exception as e:
                r = {"err": str(e)[:200]}
            res["t%03d" % ((i + 1) * 8)] = r
            hit = json.dumps(r)
            print(i, (r.get("center") or ["?"])[0][:120] if isinstance(r, dict) else r, "| text:", len(r.get("text") or []) if isinstance(r, dict) else '')
            if isinstance(r, dict) and r.get("text"):
                await C.vp_shot(pg, "tc3_m/_promo_probe")
                # one more read after the harness sweep + kill, to see what survives
                await H.sweep(pg)
                k = await C.kill_overlays(pg)
                res["afterKill"] = {"kill": k, "probe": await asyncio.wait_for(pg.evaluate(PROBE), 25)}
                await C.vp_shot(pg, "tc3_m/_promo_probe_after")
                break
        C.dump(res, "_promo_probe")
        print(json.dumps(res.get("afterKill"), indent=1)[:3000])

asyncio.run(main())
