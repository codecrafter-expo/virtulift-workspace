"""Desktop: what the 'Compare Lengths' / 'Compare Hems' / 'Size Guide' links open (images that become
visible after the click). Read-only; never Add to Cart."""
import asyncio, json, sys
from gal import *
from act import Run, NOSMOOTH

VIS_IMGS = r"""() => [...document.querySelectorAll('img, video')].filter(i => { const r = i.getBoundingClientRect(); const cs = getComputedStyle(i); return r.width > 30 && r.height > 30 && r.bottom > 0 && r.top < innerHeight && cs.visibility !== 'hidden' && cs.opacity !== '0'; })
  .map(i => ({tag: i.tagName, src: (i.currentSrc || i.src || '').replace(/^https?:/, ''), alt: i.alt || '', nat: [i.naturalWidth || i.videoWidth, i.naturalHeight || i.videoHeight], rect: (r => [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)])(i.getBoundingClientRect()),
         host: (i.closest('[class*=modal], dialog, [class*=drawer], [class*=popup]') || {}).className || ''}))"""

FIND_JS = r"""(label) => { const norm = t => (t || '').replace(/\s+/g, ' ').trim().toLowerCase(); const els = [...document.querySelectorAll('a, button, span, div, p, label, u, modal-opener, [data-modal]')].filter(a => { const r = a.getBoundingClientRect(); return r.width > 2 && norm(a.textContent).includes(label.toLowerCase()) && norm(a.textContent).length < label.length + 12; });
  els.sort((a, b) => a.querySelectorAll('*').length - b.querySelectorAll('*').length); const e = els[0]; if (!e) return null; const host = e.closest('a, button, modal-opener, [data-modal], [role=button]') || e; if (host !== e) { host.dataset.auditTarget = label.replace(/\s+/g, '-').toLowerCase(); } e.dataset.auditTarget = label.replace(/\s+/g, '-').toLowerCase(); return {tag: e.tagName, cls: String(e.className).slice(0, 100), data: {...e.dataset}, n: els.length, host: host.tagName + '.' + String(host.className).slice(0, 80), outer: (e.parentElement ? e.parentElement.outerHTML : e.outerHTML).replace(/\s+/g, ' ').slice(0, 700)}; }"""


async def main():
    run = Run("g11", "d")
    async with H.session() as s:
        pg = await gopen(s, TC + "the-staple-6-pack?variant=41191650525256", "d")
        await pg.evaluate(NOSMOOTH)
        for label in ("Compare Lengths", "Compare Hems"):
            await run.desweep(pg)
            f = await pg.evaluate(FIND_JS, label)
            print("find", label, f)
            if not f:
                continue
            key = label.replace(" ", "-").lower()
            await pg.evaluate("(k) => document.querySelector(`[data-audit-target='${k}']`).scrollIntoView({block: 'center', behavior: 'instant'})", key)
            await pg.wait_for_timeout(500)
            before = await pg.evaluate(VIS_IMGS)
            await run.click(pg, key, "[data-audit-target='%s']" % key, 0.5, 2500)
            after = await pg.evaluate(VIS_IMGS)
            bset = {(b["src"], tuple(b["rect"])) for b in before}
            new = [a for a in after if (a["src"], tuple(a["rect"])) not in bset]
            txt = await pg.evaluate("""() => { const m = [...document.querySelectorAll('[class*=modal], dialog, [class*=drawer]')].filter(e => { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return r.width > 200 && r.height > 150 && cs.display !== 'none' && cs.visibility !== 'hidden' && r.top < innerHeight && r.bottom > 0; });
                    m.sort((a, b) => b.getBoundingClientRect().width * b.getBoundingClientRect().height - a.getBoundingClientRect().width * a.getBoundingClientRect().height);
                    return m.slice(0, 2).map(e => ({tag: e.tagName, cls: String(e.className).slice(0, 120), text: e.innerText.replace(/\\s+/g, ' ').trim().slice(0, 500)})); }""")
            run.log.append({"step": "open_" + key, "find": f, "newMedia": new, "modalText": txt})
            print("NEW media after", label, json.dumps(new)[:2000])
            print("modal text:", json.dumps(txt)[:900])
            await H.page_shot(pg, "gallery/g11_d_" + key)
            await pg.keyboard.press("Escape")
            await pg.wait_for_timeout(900)
        run.save("g11_compare_d")


if __name__ == "__main__":
    asyncio.run(main())
