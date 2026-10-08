"""Measure True Classic's Size / Length rows (desktop + phone) for exact parity."""
import celeste_qa_ua  # noqa: F401
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import harness as H  # noqa: E402

JS = r"""() => {
  const pick = e => { if(!e) return null; const cs=getComputedStyle(e); const b=e.getBoundingClientRect();
    return {txt:(e.innerText||'').replace(/\s+/g,' ').trim().slice(0,40), tag:e.tagName.toLowerCase(), cls:(e.className||'').toString().slice(0,90),
            rect:[Math.round(b.x),Math.round(b.y+scrollY),Math.round(b.width),Math.round(b.height)],
            display:cs.display, cols:cs.gridTemplateColumns, gap:cs.gap, fs:cs.fontSize, fw:cs.fontWeight, lh:cs.lineHeight,
            ls:cs.letterSpacing, tt:cs.textTransform, td:cs.textDecorationLine, col:cs.color, bg:cs.backgroundColor,
            br:cs.borderRadius, bw:cs.borderTopWidth, bc:cs.borderTopColor, ff:cs.fontFamily.split(',')[0].replace(/"/g,''),
            mb:cs.marginBottom, mt:cs.marginTop, pad:cs.padding, ai:cs.alignItems, jc:cs.justifyContent}; };
  const out = {rows: [], groups: []};
  // TC renders each option as a labelled group; find rows whose text starts with Size:/Length:/Hem:
  for (const el of document.querySelectorAll('div,section,fieldset')) {
    const t = (el.innerText||'').trim();
    if (!/^(Size|Length|Hem)\s*:/.test(t)) continue;
    if (el.querySelectorAll('button,label,a').length > 14) continue;
    const r = el.getBoundingClientRect(); if (r.height === 0 || r.height > 260) continue;
    out.groups.push({...pick(el), kids: [...el.children].map(pick)});
  }
  // the label line + its link
  for (const el of document.querySelectorAll('*')) {
    const t = (el.innerText||'').trim();
    if (!/^(Size|Length|Hem):\s*\S+$/.test(t)) continue;
    const r = el.getBoundingClientRect(); if (r.height === 0 || r.height > 60) continue;
    out.rows.push({...pick(el), kids: [...el.childNodes].map(n => n.nodeType===3 ? {text:n.nodeValue} : pick(n))});
  }
  out.links = [...document.querySelectorAll('a,button')].filter(e => /^(Size Guide|Compare Lengths|Compare Hems)$/i.test((e.innerText||'').trim())).map(pick);
  out.chips = [];
  for (const g of document.querySelectorAll('div')) {
    const kids = [...g.children];
    if (kids.length < 2 || kids.length > 9) continue;
    const texts = kids.map(k => (k.innerText||'').trim());
    if (!/^(S|XS|Short|Straight)$/i.test(texts[0])) continue;
    const r = g.getBoundingClientRect(); if (r.height === 0 || r.height > 120) continue;
    out.chips.push({...pick(g), kids: kids.map(pick)});
  }
  return out;
}"""

async def main():
    res = {}
    async with H.session() as s:
        for vp in ("d", "m"):
            pg = await s.open("tc6", vp, wait_ms=6000)
            res[vp] = await pg.evaluate(JS)
            await H.page_shot(pg, "fix3/tc6_%s_top" % vp)
    H.dump(res, "tc_opts")
    print("ok")
asyncio.run(main())
