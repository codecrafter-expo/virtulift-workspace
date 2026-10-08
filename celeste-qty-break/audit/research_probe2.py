# Read-only: ordered inventory of the product column on PLUS vs PACK (live theme).
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
H.URLS["plus_live"] = "https://celestelamour.com/products/hl-high-waisted-side-pocket-plus-size-shaping-training-7-8-leggings?no_popup=1"
H.CELESTE = tuple(H.CELESTE) + ("plus_live",)

WALK = r"""
(root) => {
  const host = document.querySelector(root);
  if (!host) return null;
  const out = [];
  const walk = (el, depth) => {
    for (const c of el.children) {
      const cs = getComputedStyle(c);
      const r = c.getBoundingClientRect();
      const hidden = cs.display === 'none' || cs.visibility === 'hidden' || (r.width === 0 && r.height === 0);
      const cls = (c.className && c.className.toString ? c.className.toString() : '');
      const txt = (c.innerText || '').replace(/\s+/g,' ').trim().slice(0, 110);
      out.push({depth, tag: c.tagName.toLowerCase(), id: c.id || null, cls, hidden,
                w: Math.round(r.width), h: Math.round(r.height), y: Math.round(r.y + scrollY), text: txt});
      if (depth < 2 && !hidden) walk(c, depth + 1);
    }
  };
  walk(host, 0);
  return out;
}"""

async def main():
    async with H.session() as s:
        out = {}
        for key in ("plus_live", "pk_live"):
            for vp in ("d", "m"):
                pg = await s.open(key, vp)
                out["%s_%s" % (key, vp)] = await pg.evaluate(WALK, ".pdp-info-panel")
                await H.page_shot(pg, "research/%s_%s_full" % (key, vp), full=True)
        H.dump(out, "research/_probe2_outline")
        for k, v in out.items():
            print("="*80); print(k, len(v or []), "nodes")
            for n in (v or []):
                if n["depth"] > 0 and n["hidden"]: continue
                print(("  "*n["depth"]) + ("[hidden] " if n["hidden"] else "") + n["tag"] + ("#"+n["id"] if n["id"] else "") + " ." + n["cls"][:70] + "  | " + str(n["h"]) + "px | " + n["text"][:70])
asyncio.run(main())
