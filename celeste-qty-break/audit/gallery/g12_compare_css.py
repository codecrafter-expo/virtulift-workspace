"""Desktop: locate the CSS-generated 'Compare Lengths' / 'Compare Hems' triggers (content: in ::before/::after
or text near 'Length:'/'Hem:' headers), click, and record the media that become visible. Read-only."""
import asyncio, json, sys
from gal import *
from act import Run, NOSMOOTH

CONTENT_RULES = r"""() => { const out = []; const walk = (rules, media) => { for (const r of rules) { if (r.cssRules && (r.media || r.conditionText)) { walk(r.cssRules, (r.media && r.media.mediaText) || r.conditionText); continue; }
    if (r.style && /compare/i.test(r.style.content || '')) out.push((media ? '@media ' + media + ' ' : '') + r.cssText.slice(0, 300)); } };
  for (const sh of document.styleSheets) { let rs; try { rs = sh.cssRules; } catch (e) { continue; } if (rs) walk(rs, null); } return out; }"""

HEADERS_JS = r"""() => { const out = []; for (const lab of ['Length:', 'Hem:']) {
    const h = [...document.querySelectorAll('div, p, span, legend, label, h3, h4')].find(e => e.children.length < 6 && (e.textContent || '').trim().startsWith(lab) && e.getBoundingClientRect().width > 2);
    if (!h) { out.push({lab, found: false}); continue; }
    const row = h.parentElement; const cands = [...row.querySelectorAll('a, button, [data-modal], [class*=compare], [class*=Compare]')].filter(e => e.getBoundingClientRect().width > 2);
    const tgt = cands[0]; if (tgt) tgt.dataset.auditTarget = lab.replace(':', '').toLowerCase();
    const ps = tgt ? ['::before', '::after'].map(p => getComputedStyle(tgt, p).content) : null;
    out.push({lab, found: true, rowHtml: row.outerHTML.replace(/\s+/g, ' ').slice(0, 900), target: tgt ? {tag: tgt.tagName, cls: String(tgt.className).slice(0, 120), data: {...tgt.dataset}, pseudo: ps, href: tgt.getAttribute('href')} : null}); }
  return out; }"""

VIS = r"""() => [...document.querySelectorAll('img, video')].filter(i => { const r = i.getBoundingClientRect(); const cs = getComputedStyle(i); return r.width > 30 && r.height > 30 && r.bottom > 0 && r.top < innerHeight && cs.visibility !== 'hidden' && cs.opacity !== '0'; })
  .map(i => ({tag: i.tagName, src: (i.currentSrc || i.src || '').replace(/^https?:/, ''), alt: i.alt || '', nat: [i.naturalWidth || i.videoWidth, i.naturalHeight || i.videoHeight], rect: (r => [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)])(i.getBoundingClientRect())}))"""


async def main():
    run = Run("g12", "d")
    async with H.session() as s:
        pg = await gopen(s, TC + "the-staple-6-pack?variant=41191650525256", "d")
        await pg.evaluate(NOSMOOTH)
        rules = await pg.evaluate(CONTENT_RULES)
        print("content rules:", json.dumps(rules)[:1500])
        hd = await pg.evaluate(HEADERS_JS)
        print("headers:", json.dumps(hd)[:2500])
        run.log.append({"step": "content_rules", "rules": rules})
        run.log.append({"step": "headers", "headers": hd})
        for key in ("length", "hem"):
            sel = "[data-audit-target='%s']" % key
            if not await pg.evaluate("(s) => !!document.querySelector(s)", sel):
                continue
            await pg.evaluate("(s) => document.querySelector(s).scrollIntoView({block: 'center', behavior: 'instant'})", sel)
            await pg.wait_for_timeout(500)
            before = await pg.evaluate(VIS)
            await run.click(pg, "compare_" + key, sel, 0.5, 2500)
            after = await pg.evaluate(VIS)
            bset = {(b["src"], tuple(b["rect"])) for b in before}
            new = [a for a in after if (a["src"], tuple(a["rect"])) not in bset]
            txt = await pg.evaluate(r"""() => { const m = [...document.querySelectorAll('[class*=modal], dialog, [class*=drawer], [open]')].filter(e => { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return r.width > 200 && r.height > 150 && cs.display !== 'none' && cs.visibility !== 'hidden' && r.top < innerHeight && r.bottom > 0; });
                m.sort((a, b) => b.getBoundingClientRect().width * b.getBoundingClientRect().height - a.getBoundingClientRect().width * a.getBoundingClientRect().height);
                return m.slice(0, 2).map(e => ({tag: e.tagName, cls: String(e.className).slice(0, 120), text: e.innerText.replace(/\s+/g, ' ').trim().slice(0, 500)})); }""")
            run.log.append({"step": "open_" + key, "newMedia": new, "modal": txt})
            print("NEW media", key, json.dumps(new)[:2200])
            print("modal:", json.dumps(txt)[:900])
            await H.page_shot(pg, "gallery/g12_d_compare_" + key)
            await pg.keyboard.press("Escape")
            await pg.wait_for_timeout(900)
        run.save("g12_compare_d")


if __name__ == "__main__":
    asyncio.run(main())
