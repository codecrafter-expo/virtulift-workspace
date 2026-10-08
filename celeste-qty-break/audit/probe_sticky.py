import celeste_qa_ua  # noqa: F401
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import harness as H  # noqa: E402

JS = r"""() => {
  const r = e => { if(!e) return null; const b=e.getBoundingClientRect(); const cs=getComputedStyle(e);
    return {rect:[Math.round(b.x),Math.round(b.y+scrollY),Math.round(b.width),Math.round(b.height)],
            pos:cs.position, top:cs.top, alignSelf:cs.alignSelf, h:cs.height, maxW:cs.maxWidth, cls:(e.className||'').toString().slice(0,70)}; };
  // find the two-column product shell generically: a grid with 2 columns near the top
  let shell = null;
  for (const e of document.querySelectorAll('div,section,main')) {
    const cs = getComputedStyle(e); if (cs.display !== 'grid' && cs.display !== 'flex') continue;
    const b = e.getBoundingClientRect(); if (b.top + scrollY > 900 || b.height < 500) continue;
    const kids = [...e.children].filter(k => k.getBoundingClientRect().height > 300);
    if (kids.length === 2) { shell = e; break; }
  }
  const kids = shell ? [...shell.children].map(r) : [];
  return {shell: r(shell), cols: shell ? getComputedStyle(shell).gridTemplateColumns : null, kids,
          sticky: [...document.querySelectorAll('*')].filter(e => getComputedStyle(e).position === 'sticky' && e.getBoundingClientRect().height > 300).map(r).slice(0,5)};
}"""

async def main():
    res = {}
    async with H.session() as s:
        for key in ("tc6", "pk_live"):
            pg = await s.open(key, "d", wait_ms=6000)
            res[key] = await pg.evaluate(JS)
            # scroll down 1200 and see if the media stays
            await pg.evaluate("() => window.scrollTo(0, 1200)"); await pg.wait_for_timeout(700)
            res[key]["after_scroll"] = await pg.evaluate("""() => {
              const im = document.querySelector('.liquid-pdp__media, .pdp-media-panel, .clx-tcg-stage, [class*="media"] img');
              if (!im) return null; const b = im.getBoundingClientRect();
              return {y: Math.round(b.y), inView: b.bottom > 0 && b.top < innerHeight}; }""")
            await H.page_shot(pg, "fix3/%s_scrolled" % key)
    H.dump(res, "sticky")
    print(json.dumps(res, indent=1))
asyncio.run(main())
