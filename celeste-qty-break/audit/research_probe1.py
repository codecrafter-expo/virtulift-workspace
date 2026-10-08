# Read-only discovery: structure of the PLUS page vs the PACK page (live theme).
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H

H.URLS["plus_live"] = "https://celestelamour.com/products/hl-high-waisted-side-pocket-plus-size-shaping-training-7-8-leggings?no_popup=1"
H.CELESTE = tuple(H.CELESTE) + ("plus_live",)

OUTLINE_JS = r"""
() => {
  const info = {theme: window.Shopify && Shopify.theme && {id:Shopify.theme.id, role:Shopify.theme.role, name:Shopify.theme.name},
                url: location.href, title: document.title};
  // candidate product-column containers
  const cands = [];
  for (const sel of ['.product__info-wrapper','.product__info-container','.hl-pdp__info','[class*="product__info"]','[class*="pdp__right"]','[class*="pdp-info"]','product-info','.hl-pdp-right']) {
    document.querySelectorAll(sel).forEach(el=>{
      const r=el.getBoundingClientRect();
      cands.push({sel, cls: el.className && el.className.toString(), tag: el.tagName, w:Math.round(r.width), h:Math.round(r.height), y:Math.round(r.y+scrollY)});
    });
  }
  info.candidates = cands;
  // all sections on the page
  info.sections = [...document.querySelectorAll('[id^="shopify-section-"]')].map(s=>({id:s.id, firstChildCls:(s.firstElementChild&&s.firstElementChild.className||'').toString().slice(0,120), h:Math.round(s.getBoundingClientRect().height)}));
  return info;
}"""

async def main():
    async with H.session() as s:
        out = {}
        for key in ("plus_live", "pk_live"):
            pg = await s.open(key, "d")
            out[key] = await pg.evaluate(OUTLINE_JS)
        print(json.dumps(out, indent=1)[:12000])
        H.dump(out, "research/_probe1")

asyncio.run(main())
