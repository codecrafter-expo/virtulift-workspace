import celeste_qa_ua  # noqa: F401
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import harness as H  # noqa: E402
async def main():
    async with H.session() as s:
        pg = await s.open("pkp", "d", wait_ms=8000)
        await pg.evaluate("() => window.scrollTo(0,0)"); await pg.wait_for_timeout(700)
        d = await pg.evaluate("""() => ({
          family: [...document.querySelectorAll('.bsc-family a, .bsc-family__tile')].map(a => ({t:(a.innerText||'').trim(), href:(a.getAttribute('href')||'').split('?')[0].split('/').pop()})),
          lenVisible: [...document.querySelectorAll('.pdp-length-option-block .pdp-size-btn')].filter(b=>b.offsetParent!==null).map(b=>(b.innerText||'').trim()),
          sizeRows: new Set([...document.querySelectorAll('.pdp-size-option-block .pdp-size-btn')].filter(b=>b.offsetParent!==null).map(b=>Math.round(b.getBoundingClientRect().y))).size,
          tiers: [...document.querySelectorAll('.clx-pk__tier')].map(t=>(t.innerText||'').replace(/\s+/g,' ').trim())
        })""")
        print(json.dumps(d, indent=1, ensure_ascii=False))
        await H.page_shot(pg, "plus/after_links_d")
asyncio.run(main())
