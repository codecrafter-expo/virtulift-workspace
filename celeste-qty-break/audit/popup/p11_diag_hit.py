"""Diagnostic: on Celeste desktop, can a REAL pointer reach the bundle slots? (Playwright reported
<body> intercepting.) Checks hit-testing at the slot centre, pointer-events up the ancestor chain, and
whether the body scroll lock is back. Same check on mobile for contrast. Read-only."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pk_common as C
H = C.H

PROBE = """([sel]) => { const el = document.querySelector(sel); if (!el) return 'none';
  el.scrollIntoView({block: 'center'}); const r = el.getBoundingClientRect();
  const cx = r.x + r.width / 2, cy = r.y + r.height / 2; const hit = document.elementFromPoint(cx, cy);
  const chain = []; let p = el; while (p) { const cs = getComputedStyle(p); if (cs.pointerEvents !== 'auto' || cs.visibility !== 'visible' || cs.position === 'fixed' || cs.position === 'sticky' || parseFloat(cs.opacity) < 1 || cs.transform !== 'none') chain.push({el: (p.tagName + '.' + String(p.className).slice(0, 60)), pe: cs.pointerEvents, vis: cs.visibility, pos: cs.position, op: cs.opacity, tf: cs.transform.slice(0, 40), z: cs.zIndex}); p = p.parentElement; }
  const hitChain = []; let h = hit; while (h && hitChain.length < 6) { hitChain.push(h.tagName + '.' + String(h.className).slice(0, 50)); h = h.parentElement; }
  return {rect: [r.x, r.y, r.width, r.height], vw: innerWidth, vh: innerHeight, sy: scrollY, hit: hit ? (hit.tagName + '.' + String(hit.className).slice(0, 80)) : null,
          hitIsSlot: !!(hit && (hit === el || el.contains(hit))), hitChain, chain,
          body: {style: document.body.getAttribute('style'), pos: getComputedStyle(document.body).position, pe: getComputedStyle(document.body).pointerEvents, cls: document.body.className},
          html: {cls: document.documentElement.className, pe: getComputedStyle(document.documentElement).pointerEvents}}; }"""


async def run(s, vp):
    pg = await s.open("us", vp)
    await pg.route("**/cart/add*", lambda r: r.abort())
    out = {}
    out["before_unlock"] = await pg.evaluate("() => ({style: document.body.getAttribute('style'), html: document.documentElement.className})")
    await pg.evaluate("""() => { document.documentElement.classList.remove('clc-modal-open'); ['position','top','left','right','width','overflow'].forEach(p => document.body.style.removeProperty(p)); }""")
    await pg.evaluate("""() => document.querySelector('label[for^="clx-pk-t3-"]').click()""")
    await pg.wait_for_timeout(500)
    await pg.evaluate("""() => document.querySelector('[data-pk-byo]').click()""")
    await pg.wait_for_timeout(800)
    out["slot_empty"] = await pg.evaluate(PROBE, [".clx-pk__slot--empty"])
    out["tile"] = await pg.evaluate(PROBE, ["[data-pk-byo]"])
    out["tier"] = await pg.evaluate(PROBE, ['label[for^="clx-pk-t6-"]'])
    out["atc"] = await pg.evaluate(PROBE, ["[data-pk-atc]"])
    # does a real mouse click open the popup?
    r = out["slot_empty"]
    if isinstance(r, dict):
        cx, cy = r["rect"][0] + r["rect"][2] / 2, r["rect"][1] + r["rect"][3] / 2
        await pg.mouse.click(cx, cy)
        await pg.wait_for_timeout(700)
        out["real_click_opened"] = await pg.evaluate("() => document.querySelector('.clx-pk-sheet').getAttribute('data-open')")
    await H.page_shot(pg, "popup/diag_hit_us_%s" % vp)
    print(vp, json.dumps(out, indent=1)[:3500])
    return out


async def main():
    async with H.session() as s:
        res = {"d": await run(s, "d")}
    C.save_json(res, "diag_hit_us")

asyncio.run(main())
