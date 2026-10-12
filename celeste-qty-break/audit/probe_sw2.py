import celeste_qa_ua  # noqa: F401
import asyncio, os, sys, json
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import harness as H
async def main():
    async with H.session() as s:
        for key,lab in (("pkp","plus"),("pk","straight")):
            pg = await s.open(key,"d", wait_ms=9000)
            d = await pg.evaluate("""() => {
              const sw=[...document.querySelectorAll('.pdp-color-swatch')];
              const laid = sw.filter(b => b.offsetParent !== null && b.getBoundingClientRect().height > 0);
              const grid = document.querySelector('.pdp-color-swatch-grid');
              return {total: sw.length, laidOut: laid.length,
                      gridDisplay: grid ? getComputedStyle(grid).display : 'no grid',
                      blockDisplay: (()=>{const b=document.querySelector('.pdp-color-option-block'); return b?getComputedStyle(b).display:'none';})(),
                      offMarked: document.querySelectorAll('.pdp-color-swatch.clx-av-off').length};}""")
            print("%-9s %s" % (lab, json.dumps(d)))
asyncio.run(main())
