import celeste_qa_ua  # noqa: F401
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import harness as H  # noqa: E402

JS = r"""() => {
  const main = document.querySelector('.pdp-product-info, .main-product__blocks, [class*="pp-section-"]') || document.body;
  const out = [];
  const walk = el => {
    for (const c of el.children) {
      const cs = getComputedStyle(c), r = c.getBoundingClientRect();
      const cls = (c.className && c.className.toString ? c.className.toString() : '');
      if (/option|variant|size|length|swatch|promo|price|clx-pk|qty|pack/i.test(cls + ' ' + c.tagName)) {
        out.push({tag: c.tagName.toLowerCase(), cls: cls.slice(0,120), y: Math.round(r.y+scrollY), h: Math.round(r.height),
                  vis: c.offsetParent!==null && r.height>0, txt: (c.innerText||'').replace(/\s+/g,' ').trim().slice(0,70)});
      }
      if (r.height > 0 && out.length < 400) walk(c);
    }
  };
  walk(main);
  return out;
}"""

async def main():
    async with H.session() as s:
        pg = await s.open("pk_live", "d", wait_ms=7000)
        rows = await pg.evaluate(JS)
        H.dump(rows, "fix2_dom")
        for r in rows:
            if r["vis"] and r["y"] < 1400:
                print("%5d h=%-4d %-14s %-62s %s" % (r["y"], r["h"], r["tag"], r["cls"][:62], r["txt"][:50]))
asyncio.run(main())
