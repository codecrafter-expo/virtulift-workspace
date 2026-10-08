import celeste_qa_ua  # noqa: F401
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import harness as H  # noqa: E402
JS = """() => [...document.querySelectorAll('.pdp-promo-pill')].map(e => {
  const b = e.getBoundingClientRect();
  return {host: (e.parentElement.className||'').toString().slice(0,60), txt:(e.innerText||'').trim().slice(0,30),
          vis: e.offsetParent !== null && b.height > 0, y: Math.round(b.y + scrollY)}; })"""
async def main():
    async with H.session() as s:
        for vp in ("d","m"):
            pg = await s.open("pk", vp, wait_ms=7000)
            print("--", vp, "initial"); [print("   ", p) for p in await pg.evaluate(JS)]
            await pg.click('.pdp-size-option-block .pdp-size-btn:not(.bsc-family__tile) >> nth=1'); await pg.wait_for_timeout(1800)
            print("--", vp, "after a size click"); [print("   ", p) for p in await pg.evaluate(JS)]
asyncio.run(main())
