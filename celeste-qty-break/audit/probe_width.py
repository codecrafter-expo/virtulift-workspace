import celeste_qa_ua  # noqa: F401
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import harness as H  # noqa: E402

JS = r"""() => {
  const out = [];
  let e = document.querySelector('.pdp-option-button-grid');
  while (e && e !== document.documentElement) {
    const cs = getComputedStyle(e), b = e.getBoundingClientRect();
    out.push({tag:e.tagName.toLowerCase(), cls:(e.className||'').toString().slice(0,100), id:e.id,
              w:Math.round(b.width), x:Math.round(b.x), maxW:cs.maxWidth, width:cs.width, pl:cs.paddingLeft, pr:cs.paddingRight,
              ml:cs.marginLeft, mr:cs.marginRight, display:cs.display, cols:cs.gridTemplateColumns});
    e = e.parentElement;
  }
  return out;
}"""

async def main():
    async with H.session() as s:
        pg = await s.open("pk_live", "d", wait_ms=6000)
        rows = await pg.evaluate(JS)
    for r in rows:
        print("%-9s %-52s w=%-5d x=%-5d maxW=%-10s width=%-10s pad=%s/%s m=%s/%s %s" % (
            r["tag"], (("#"+r["id"]) if r["id"] else r["cls"])[:52], r["w"], r["x"], r["maxW"], r["width"], r["pl"], r["pr"], r["ml"], r["mr"], r["display"]))
asyncio.run(main())
