"""My own look at the three new builds on dev, both pack pages."""
import celeste_qa_ua  # noqa: F401
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import harness as H  # noqa: E402

STATE = r"""() => {
  const t = e => e ? (e.innerText||'').replace(/\s+/g,' ').trim() : null;
  const vis = e => !!e && e.offsetParent !== null && e.getBoundingClientRect().height > 0;
  const fam = [...document.querySelectorAll('[class*="clx-pk-fam"] a, [class*="clx-fam"] a, .clx-pk-family a')];
  return {
    familyRow: { present: !!document.querySelector('[class*="fam"]'),
                 cards: fam.map(a => ({t: t(a).slice(0,70), href:(a.getAttribute('href')||'').split('?')[0].split('/').pop()})) },
    sizeChartLink: t(document.querySelector('.pdp-size-chart-link')),
    sizeChartAttr: (document.querySelector('.pdp-size-chart-link')||{}).outerHTML ? (document.querySelector('.pdp-size-chart-link').outerHTML.slice(0,160)) : null,
    disabledChips: [...document.querySelectorAll('.pdp-size-btn[aria-disabled="true"], .pdp-size-btn[data-clx-av]')]
       .map(b => ({t:t(b), av:b.getAttribute('data-clx-av'), dis:b.getAttribute('aria-disabled')})),
    strip: t(document.querySelector('.pdp-size-measure, [class*="measure"]')),
    errors: null
  };
}"""

async def main():
    out = {}
    async with H.session() as s:
        for key, label in (("pk","straight"), ("pkp","plus")):
            pg = await s.open(key, "d", wait_ms=9000)
            errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.evaluate("() => window.scrollTo(0,0)"); await pg.wait_for_timeout(900)
            d = await pg.evaluate(STATE); d["errors"] = errs[:6]
            out[label] = d
            await H.page_shot(pg, "review/%s_top" % label)
            # open the size chart
            try:
                await pg.click(".pdp-size-chart-link", timeout=8000); await pg.wait_for_timeout(1800)
                await H.page_shot(pg, "review/%s_sizechart" % label)
                d["chartOpened"] = await pg.evaluate("() => { const m=document.querySelector('.clx-sc, [class*=\"clx-sc\"]'); return !!(m && m.offsetParent!==null); }")
                d["chartSections"] = await pg.evaluate("""() => [...document.querySelectorAll('.clx-sc h2, .clx-sc h3, [class*="clx-sc"] h2, [class*="clx-sc"] h3')].map(h=>(h.innerText||'').trim()).filter(Boolean).slice(0,8)""")
                await pg.keyboard.press("Escape"); await pg.wait_for_timeout(600)
            except Exception as e:
                d["chartOpened"] = "click failed: %s" % str(e)[:90]
            # family row
            await pg.evaluate("() => { const e=document.querySelector('[class*=\"fam\"]'); if(e) e.scrollIntoView({block:'center'}); }")
            await pg.wait_for_timeout(700)
            await H.page_shot(pg, "review/%s_family" % label)
    H.dump(out, "review_all")
    print(json.dumps(out, indent=1, ensure_ascii=False)[:3500])
asyncio.run(main())
