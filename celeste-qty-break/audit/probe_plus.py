import celeste_qa_ua  # noqa: F401
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import harness as H  # noqa: E402

JS = r"""() => {
  const root = document.querySelector('[data-clx-pk]');
  const sec = document.querySelector('[class*="pp-section-"]');
  const txt = e => e ? (e.innerText||'').replace(/\s+/g,' ').trim() : null;
  const blocks = [...document.querySelectorAll('.clx-pk__block')].map(b => ({cls: b.className, t: txt(b).slice(0,90)}));
  return {
    hasWidget: !!root,
    features: root ? root.getAttribute('data-features') : null,
    sixPrice: root ? root.getAttribute('data-six-price') : null,
    title: txt(document.querySelector('.pdp-product-title')),
    price: [...document.querySelectorAll('.pdp-price-display')].map(e => ({vis: e.offsetParent!==null, t: txt(e)})),
    tiers: [...document.querySelectorAll('[data-pk-tier]')].map(r => r.value),
    tiles: [...document.querySelectorAll('.clx-pk__tile')].length,
    blocks,
    sizes: [...document.querySelectorAll('.pdp-size-option-block .pdp-size-btn')].map(b => txt(b)),
    lens: [...document.querySelectorAll('.pdp-length-option-block .pdp-size-btn')].map(b => txt(b)),
    heads: [...document.querySelectorAll('.pdp-option-heading')].map(e => txt(e)),
    sel: [...document.querySelectorAll('.pdp-option-selected-label')].map(e => txt(e)),
    atc: txt(document.querySelector('.clx-pk__atc')),
    guide: !!document.querySelector('.clx-pk-cmp'),
  };
}"""

async def main():
    async with H.session() as s:
        for vp in ("d","m"):
            pg = await s.open("pkp", vp, wait_ms=8000)
            errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.evaluate("() => window.scrollTo(0,0)"); await pg.wait_for_timeout(800)
            d = await pg.evaluate(JS)
            d["errors"] = errs[:5]
            print("="*30, vp, "="*30)
            print(json.dumps(d, indent=1, ensure_ascii=False)[:3000])
            await H.page_shot(pg, "plus/first_%s" % vp)
asyncio.run(main())
