"""Measure the live dev-theme tile geometry (read-only, own headless browser via harness.py)."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import harness as H

JS = r"""() => {
  const R = document.querySelector('.clx-pk');
  const r = el => { if (!el) return null; const b = el.getBoundingClientRect(); return {x: +b.x.toFixed(1), y: +b.y.toFixed(1), w: +b.width.toFixed(2), h: +b.height.toFixed(2)}; };
  const tile = R.querySelector('.clx-pk__tile'), btn = R.querySelector('.clx-pk__tile-btn:not(.is-custom)'),
        edit = R.querySelector('.clx-pk__tile-edit'), cust = R.querySelector('.clx-pk__tile-btn.is-custom'),
        media = R.querySelector('.clx-pk__tile-media');
  const css = [...document.querySelectorAll('link[rel=stylesheet],script[src]')].map(e => e.href || e.src).filter(u => /\/cdn\/shop\/t\/\d+\/assets\//.test(u));
  return {tile: r(tile), btn: r(btn), edit: r(edit), editFont: edit && getComputedStyle(edit).fontSize, media: r(media),
          mediaTransform: media && getComputedStyle(media).transform, custom: r(cust),
          brand: r(R.querySelector('.clx-pk__custom-brand')), label: r(R.querySelector('.clx-pk__custom-label')),
          brandFont: getComputedStyle(R.querySelector('.clx-pk__custom-brand')).fontSize,
          labelFont: getComputedStyle(R.querySelector('.clx-pk__custom-label')).fontSize,
          assetPrefix: css.length ? css[0].replace(/assets\/.*$/, 'assets/') : null, theme: Shopify.theme.id};
}"""

async def main():
    out = {}
    async with H.session() as s:
        for vp in ("m", "d"):
            pg = await s.open("us", vp)
            await H.to(pg, ".clx-pk__tiers")
            await pg.locator(".clx-pk__tier").nth(1).click(); await pg.wait_for_timeout(700)   # 3-Pack
            await H.to(pg, ".clx-pk__tiles")
            out[vp] = await pg.evaluate(JS)
    print(json.dumps(out, indent=1))
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "measure_tiles.json"), "w"), indent=1)

asyncio.run(main())
