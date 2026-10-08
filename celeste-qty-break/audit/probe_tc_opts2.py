import celeste_qa_ua  # noqa: F401
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import harness as H  # noqa: E402

JS = r"""() => {
  const pick = e => { const cs=getComputedStyle(e); const b=e.getBoundingClientRect();
    return {txt:(e.innerText||'').replace(/\s+/g,' ').trim().slice(0,36), tag:e.tagName.toLowerCase(), cls:(e.className||'').toString().slice(0,80),
            rect:[Math.round(b.x),Math.round(b.y+scrollY),Math.round(b.width),Math.round(b.height)],
            display:cs.display, cols:cs.gridTemplateColumns, gap:cs.gap, fs:cs.fontSize, fw:cs.fontWeight, lh:cs.lineHeight,
            ls:cs.letterSpacing, td:cs.textDecorationLine, col:cs.color, bg:cs.backgroundColor, br:cs.borderRadius,
            bw:cs.borderTopWidth, bc:cs.borderTopColor, ff:cs.fontFamily.split(',')[0].replace(/"/g,''), pad:cs.padding,
            mb:cs.marginBottom, jc:cs.justifyContent, ai:cs.alignItems}; };
  // anchor on the label, walk up two levels, dump that whole block
  const lab = document.querySelector('.liquid-pdp__style-toggle-label');
  const blocks = [];
  let root = lab;
  for (let i = 0; i < 3 && root && root.parentElement; i++) root = root.parentElement;
  const dump = (e, d) => { if (d > 4) return; blocks.push({d, ...pick(e)}); for (const c of e.children) dump(c, d+1); };
  if (root) dump(root, 0);
  // size buttons: find every element whose text is exactly a size token
  const sizes = [...document.querySelectorAll('button,label,a,div')].filter(e => /^(XS|S|M|L|XL|2XL|3XL|4XL)$/.test((e.innerText||'').trim()) && e.getBoundingClientRect().height > 20).map(pick);
  const sizeRow = sizes.length ? pick(document.querySelector('button,label,a,div') && [...document.querySelectorAll('*')].find(e => { const k=[...e.children]; return k.length>=5 && k.every(c=>/^(XS|S|M|L|XL|2XL|3XL|4XL)$/.test((c.innerText||'').trim())); }) || document.body) : null;
  return {blocks, sizes, sizeRow};
}"""

async def main():
    res = {}
    async with H.session() as s:
        for key in ("tc6", "tc1"):
            pg = await s.open(key, "d", wait_ms=6000)
            res[key] = await pg.evaluate(JS)
    H.dump(res, "tc_opts2")
    print("ok")
asyncio.run(main())
