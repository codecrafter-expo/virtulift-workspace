import celeste_qa_ua  # noqa: F401
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import harness as H  # noqa: E402

JS = r"""() => {
  const out = [];
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = walk.nextNode())) {
    const v = (n.nodeValue||'').trim();
    if (!/^buy 2, get 1 free$/i.test(v)) continue;
    const el = n.parentElement; const b = el.getBoundingClientRect();
    const inSec = !!el.closest('[class*="pp-section-"]');
    const inCross = !!el.closest('.pdp-cross-sell-card, .celeste-stl, .pdp-cross-sell-tabs, [class*="cross-sell"], [class*="stl__"]');
    out.push({cls:(el.className||'').toString().slice(0,80), tag:el.tagName, vis: el.offsetParent!==null && b.height>0,
              y: Math.round(b.y+scrollY), inSec, inCross,
              anc: (function(e){const p=[];let k=e;while(k&&k!==document.body&&p.length<5){p.unshift(k.tagName.toLowerCase()+(k.className&&k.className.toString?('.'+k.className.toString().trim().split(/\s+/).slice(0,2).join('.')):''));k=k.parentElement;}return p.join(' > ');})(el)});
  }
  return out;
}"""

async def main():
    async with H.session() as s:
        pg = await s.open("pk_live", "d", wait_ms=7000)
        rows = await pg.evaluate(JS)
    seen=set()
    for r in rows:
        k=(r["cls"], r["inCross"], r["vis"])
        if k in seen: continue
        seen.add(k)
        print("vis=%-5s y=%-6d inSec=%-5s cross=%-5s %s" % (r["vis"], r["y"], r["inSec"], r["inCross"], r["anc"][:150]))
asyncio.run(main())
