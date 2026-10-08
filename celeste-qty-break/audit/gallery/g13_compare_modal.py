"""Desktop: open <open-length-comparison data-comparison-type=length|hem> directly (element.click(), after the
ReCart overlay root is hidden) and record the modal's media + markup. Read-only."""
import asyncio, json, sys
from gal import *
from act import Run, NOSMOOTH

SNAP_MODAL = r"""() => { const vis = e => { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return r.width > 150 && r.height > 120 && cs.display !== 'none' && cs.visibility !== 'hidden' && cs.opacity !== '0'; };
  const hosts = [...document.querySelectorAll('dynamic-modal, general-modal, [class*=modal], dialog, [open], [class*=comparison]')].filter(vis).filter(e => !e.closest('product-info') || /comparison|modal/i.test(e.className));
  hosts.sort((a, b) => (b.getBoundingClientRect().width * b.getBoundingClientRect().height) - (a.getBoundingClientRect().width * a.getBoundingClientRect().height));
  const R = el => { const r = el.getBoundingClientRect(); return [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]; };
  return hosts.slice(0, 3).map(m => ({tag: m.tagName, cls: String(m.className).slice(0, 140), rect: R(m), text: m.innerText.replace(/\s+/g, ' ').trim().slice(0, 700),
    media: [...m.querySelectorAll('img, video, iframe')].filter(i => i.getBoundingClientRect().width > 20).map(i => ({tag: i.tagName, src: (i.currentSrc || i.src || '').replace(/^https?:/, ''), alt: i.alt || '', nat: [i.naturalWidth || i.videoWidth || 0, i.naturalHeight || i.videoHeight || 0], rect: R(i)})).slice(0, 16)})); }"""


async def main():
    run = Run("g13", "d")
    async with H.session() as s:
        pg = await gopen(s, TC + "the-staple-6-pack?variant=41191650525256", "d")
        await pg.evaluate(NOSMOOTH)
        els = await pg.evaluate("() => [...document.querySelectorAll('open-length-comparison')].map(e => ({type: e.dataset.comparisonType, text: e.innerText.trim(), cls: e.className, attrs: [...e.attributes].map(a => a.name + '=' + a.value).join(' ')}))")
        print("elements:", els)
        defined = await pg.evaluate("() => !!customElements.get('open-length-comparison')")
        print("defined:", defined)
        run.log.append({"step": "elements", "els": els, "defined": defined})
        for typ in ("length", "hem"):
            await run.desweep(pg)
            await pg.evaluate("() => { const r = document.getElementById('recart-popup-root'); if (r) r.style.setProperty('display', 'none', 'important'); }")
            await pg.evaluate("(t) => { const e = document.querySelector(`open-length-comparison[data-comparison-type='${t}']`); e.scrollIntoView({block: 'center', behavior: 'instant'}); e.click(); }", typ)
            await pg.wait_for_timeout(3000)
            m = await pg.evaluate(SNAP_MODAL)
            run.log.append({"step": "modal_" + typ, "modal": m})
            print("\n## modal", typ, json.dumps(m)[:3000])
            await H.page_shot(pg, "gallery/g13_d_compare_" + typ)
            await pg.keyboard.press("Escape")
            await pg.wait_for_timeout(1000)
            await pg.evaluate("() => { for (const b of document.querySelectorAll('dynamic-modal [class*=close], general-modal [class*=close], [class*=modal] [class*=close]')) { if (b.getBoundingClientRect().width > 2) { try { b.click(); } catch (e) {} } } }")
            await pg.wait_for_timeout(800)
        run.save("g13_compare_modal_d")


if __name__ == "__main__":
    asyncio.run(main())
