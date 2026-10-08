"""Image-bearing extras around the pack gallery (mobile staple 6-Pack): family cards row (+ Curved Hem),
Compare (Length) / Compare (Hem) / Size Guide modals, sticky bar. Read-only clicks; never Add to Cart."""
import asyncio, json, sys
from gal import *
from act import Run, NOSMOOTH

PFC_JS = r"""() => { const R = el => { const r = el.getBoundingClientRect(); return [Math.round(r.x), Math.round(r.y + scrollY), Math.round(r.width), Math.round(r.height)]; };
  const box = document.querySelector('.product-family-cards-container') || document.querySelector('[class*=pfc]');
  if (!box) return null;
  const cards = [...box.querySelectorAll('img')].slice(0, 12).map(im => { const a = im.closest('a, button, [class*=card], [class*=slide], li') || im.parentElement;
    return {href: a.getAttribute('href') || (a.querySelector('a') && a.querySelector('a').getAttribute('href')), tag: a.tagName, rect: R(a), text: a.innerText.replace(/\s+/g, ' ').trim().slice(0, 80), img: (im.currentSrc || im.src).replace(/^https?:/, ''), alt: im.alt, nat: [im.naturalWidth, im.naturalHeight], imgRect: R(im), cls: String(a.className).slice(0, 80)}; });
  return {cls: box.className, rect: R(box), cards}; }"""

MODAL_JS = r"""() => { const vis = e => { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return r.width > 40 && r.height > 40 && cs.visibility !== 'hidden' && cs.display !== 'none' && cs.opacity !== '0'; };
  const cands = [...document.querySelectorAll('[open], [aria-modal=true], .is-open, .active, [class*=modal], dialog')].filter(vis).filter(e => /modal|dialog|drawer|popup/i.test(e.tagName + ' ' + e.className));
  const m = cands.sort((a, b) => (b.getBoundingClientRect().width * b.getBoundingClientRect().height) - (a.getBoundingClientRect().width * a.getBoundingClientRect().height))[0];
  if (!m) return null;
  const R = el => { const r = el.getBoundingClientRect(); return [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]; };
  return {tag: m.tagName, cls: String(m.className).slice(0, 120), id: m.id, rect: R(m), text: m.innerText.replace(/\s+/g, ' ').trim().slice(0, 600),
          imgs: [...m.querySelectorAll('img')].filter(vis).map(i => ({src: (i.currentSrc || i.src).replace(/^https?:/, ''), alt: i.alt, nat: [i.naturalWidth, i.naturalHeight], rect: R(i)})).slice(0, 12),
          videos: [...m.querySelectorAll('video')].map(v => ({src: v.currentSrc || v.src, rect: R(v)}))}; }"""

LINKS_JS = r"""() => [...document.querySelectorAll('a, button')].filter(a => { const r = a.getBoundingClientRect(); return r.width > 2 && /^(compare|compare lengths|compare hems|size guide)$/i.test(a.innerText.trim()); })
  .map(a => ({text: a.innerText.trim(), tag: a.tagName, cls: String(a.className).slice(0, 100), href: a.getAttribute('href'), data: {...a.dataset}, near: (a.parentElement && a.parentElement.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 60)}))"""


MARK_JS = r"""() => { const out = {}; const els = [...document.querySelectorAll('a, button, span, div, p, label, u')].filter(a => a.getBoundingClientRect().width > 2 && a.children.length <= 1 && /^(compare( lengths| hems)?|size guide)$/i.test((a.innerText || '').trim()));
  const up = (e, n) => { let t = e; for (let i = 0; i < n && t.parentElement; i++) t = t.parentElement; return (t.innerText || ''); };
  for (const a of els) { const t = a.innerText.trim();
    if (/^compare( lengths)?$/i.test(t) && /Length:/i.test(up(a, 3)) && !out.length) { a.dataset.auditTarget = 'length'; out.length = t; continue; }
    if (/^compare( hems)?$/i.test(t) && /Hem:/i.test(up(a, 3)) && !out.hem) { a.dataset.auditTarget = 'hem'; out.hem = t; continue; }
    if (/^size guide$/i.test(t) && !out.size) { a.dataset.auditTarget = 'size'; out.size = t; continue; }
    if (/^compare$/i.test(t) && !out.top && a.closest('[class*=breadcrumb]')) { a.dataset.auditTarget = 'top'; out.top = t; continue; } }
  return out; }"""


async def open_and_capture(run, pg, name, sel):
    ok = await run.click(pg, name, sel, 0.5, 2500)
    m = await pg.evaluate(MODAL_JS)
    run.log.append({"step": "modal_" + name, "modal": m})
    print("\n## modal", name, json.dumps(m)[:1500])
    await H.page_shot(pg, "gallery/g10_m_modal_" + name)
    await pg.keyboard.press("Escape")
    await pg.wait_for_timeout(800)
    # close buttons if Escape did not
    await pg.evaluate("() => { for (const b of document.querySelectorAll('[class*=close], [aria-label*=lose]')) { const r = b.getBoundingClientRect(); if (r.width > 2 && getComputedStyle(b).visibility !== 'hidden') { try { b.click(); } catch (e) {} } } }")
    await pg.wait_for_timeout(600)


async def main():
    run = Run("g10", "m")
    async with H.session() as s:
        pg = await gopen(s, TC + "the-staple-6-pack?variant=41191650525256", "m")
        await pg.evaluate(NOSMOOTH)
        pfc = await pg.evaluate(PFC_JS)
        run.log.append({"step": "pfc", "pfc": pfc})
        print("pfc:", json.dumps(pfc)[:2500])
        links = await pg.evaluate(LINKS_JS)
        run.log.append({"step": "links", "links": links})
        print("links:", json.dumps(links)[:1500])
        marks = await pg.evaluate(MARK_JS)
        run.log.append({"step": "marks", "marks": marks})
        print("marks:", marks)
        for key in ("length", "hem", "size", "top"):
            if key in marks:
                await open_and_capture(run, pg, "open_" + key, "[data-audit-target='%s']" % key)
        # sticky bar after scrolling past the ATC
        await pg.evaluate("() => window.scrollTo(0, 2600)")
        await pg.wait_for_timeout(1200)
        await run.desweep(pg)
        sticky = await pg.evaluate("""() => [...document.querySelectorAll('body *')].filter(e => { const cs = getComputedStyle(e); const r = e.getBoundingClientRect(); return (cs.position === 'fixed' || cs.position === 'sticky') && r.bottom >= innerHeight - 2 && r.height > 30 && r.height < 200 && r.width > 300; })
             .slice(0, 3).map(e => ({tag: e.tagName, cls: String(e.className).slice(0, 100), text: e.innerText.replace(/\\s+/g, ' ').trim().slice(0, 120), imgs: [...e.querySelectorAll('img')].map(i => i.src)}))""")
        run.log.append({"step": "sticky", "sticky": sticky})
        print("sticky:", json.dumps(sticky)[:800])
        await H.page_shot(pg, "gallery/g10_m_sticky")
        run.save("g10_extras_m")


if __name__ == "__main__":
    asyncio.run(main())
