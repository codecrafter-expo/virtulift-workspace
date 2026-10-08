"""Re-measure the Compare Hems / Compare Lengths modal with real rects.

harness.sweep() treats any big fixed z>=10 node as a popup and sets display:none, which zeroed the
modal's rects in probe_tc_switchers.py. Here the modal is un-hidden before measuring.
Run:  python audit/probe_tc_switchers3.py
"""
import celeste_qa_ua  # noqa: F401
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import harness as H  # noqa: E402

H.URLS["tcp6"] = "https://www.trueclassictees.com/products/seasonal-classic-crews-neck-6-pack"
OUT = os.path.join(HERE, "data", "research")

UNHIDE = """() => {
  let n = 0;
  for (const m of document.querySelectorAll('length-comparison-modal')) {
    m.removeAttribute('data-audit-hidden'); m.style.removeProperty('display'); n++;
    for (const d of m.querySelectorAll('[data-audit-hidden]')) { d.removeAttribute('data-audit-hidden'); d.style.removeProperty('display'); }
  }
  return n; }"""

MEAS = r"""(t) => {
  const m = document.querySelector(`length-comparison-modal[data-comparison-type='${t}']`);
  if (!m) return null; const num = n => Math.round(n * 100) / 100;
  const pick = e => { if (!e) return null; const s = getComputedStyle(e); const r = e.getBoundingClientRect();
    return {rect: {x: num(r.x), y: num(r.y), w: num(r.width), h: num(r.height)},
            display: s.display, visibility: s.visibility, opacity: s.opacity, position: s.position,
            inset: s.inset, zIndex: s.zIndex, background: s.backgroundColor, padding: s.padding,
            borderRadius: s.borderRadius, width: s.width, maxWidth: s.maxWidth, height: s.height,
            maxHeight: s.maxHeight, overflow: s.overflow, boxShadow: s.boxShadow, border: s.border,
            objectFit: s.objectFit, objectPosition: s.objectPosition, aspectRatio: s.aspectRatio,
            alignItems: s.alignItems, justifyContent: s.justifyContent, flexDirection: s.flexDirection,
            transition: s.transition, color: s.color, fontSize: s.fontSize, fontWeight: s.fontWeight,
            margin: s.margin, inlineSize: s.inlineSize}; };
  const img = m.querySelector('img');
  return {isOpen: m.classList.contains('is-open'), inert: m.hasAttribute('inert'),
          innerText: (m.innerText || '').replace(/\s+/g, ' ').trim(),
          textNodes: [...m.querySelectorAll('*')].filter(e => e.children.length === 0 && (e.textContent||'').trim())
                       .map(e => [e.tagName.toLowerCase(), e.className.toString().slice(0,50), (e.textContent||'').trim().slice(0,60)]),
          bodyOverflow: getComputedStyle(document.body).overflow,
          htmlOverflow: getComputedStyle(document.documentElement).overflow,
          activeElement: document.activeElement ? document.activeElement.tagName + '.' + document.activeElement.className.toString().slice(0,40) : null,
          modal: pick(m), content: pick(m.querySelector('.length-comparison-modal__content')),
          top: pick(m.querySelector('.length-comparison-modal__top')),
          close: pick(m.querySelector('.length-comparison-modal__close')),
          closeSvg: pick(m.querySelector('.length-comparison-modal__close svg')),
          body: pick(m.querySelector('.length-comparison-modal__body')),
          img: pick(img),
          imgNatural: img ? {w: img.naturalWidth, h: img.naturalHeight, attrW: img.getAttribute('width'),
                             attrH: img.getAttribute('height'), src: img.getAttribute('src'), alt: img.alt,
                             sizes: img.getAttribute('sizes'), loading: img.getAttribute('loading'),
                             inlineStyle: img.getAttribute('style')} : null}; }"""


async def main():
    res = {}
    async with H.session() as s:
        for vp in ("d", "m"):
            pg = await s.open("tcp6", vp, wait_ms=7000)
            res[vp] = {}
            n = await pg.evaluate(UNHIDE)
            res[vp]["_unhidden"] = n
            for typ in ("hem", "length", "regular-tall"):
                await pg.evaluate("""(t) => { const b = document.querySelector(`open-length-comparison[data-comparison-type='${t}']`);
                    if (b) { b.click(); return true; }
                    const m = document.querySelector(`length-comparison-modal[data-comparison-type='${t}']`);
                    if (m && m.open) { m.open(); return 'direct'; } return false; }""", typ)
                await pg.wait_for_timeout(1500)
                await pg.evaluate(UNHIDE)
                await pg.wait_for_timeout(400)
                res[vp][typ] = await pg.evaluate(MEAS, typ)
                if res[vp][typ] and res[vp][typ]["isOpen"]:
                    try:
                        await H.page_shot(pg, "research/tc_modal_%s_%s" % (typ, vp))
                    except Exception as e:
                        res[vp][typ]["shot_err"] = repr(e)[:160]
                await pg.keyboard.press("Escape")
                await pg.wait_for_timeout(700)
            # does Escape close it, and does the trigger regain focus
            res[vp]["escape_closes"] = await pg.evaluate(
                """() => { const m = document.querySelector("length-comparison-modal[data-comparison-type='hem']");
                   return m ? {isOpen: m.classList.contains('is-open'), inert: m.hasAttribute('inert')} : null; }""")
            # click the backdrop
            await pg.evaluate("""() => { const b = document.querySelector("open-length-comparison[data-comparison-type='hem']"); if (b) b.click(); }""")
            await pg.wait_for_timeout(1000)
            await pg.evaluate("""() => { const m = document.querySelector("length-comparison-modal[data-comparison-type='hem']"); if (m) m.click(); }""")
            await pg.wait_for_timeout(600)
            res[vp]["backdrop_click_closes"] = await pg.evaluate(
                """() => { const m = document.querySelector("length-comparison-modal[data-comparison-type='hem']");
                   return m ? m.classList.contains('is-open') === false : null; }""")
            await pg.close()

    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, "tc_switchers_modal.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, ensure_ascii=False)
    print("wrote", p, os.path.getsize(p))


asyncio.run(main())
