import celeste_qa_ua  # noqa: F401
import asyncio, os, sys, json
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import harness as H
async def main():
    async with H.session() as s:
        pg = await s.open("pkp","d", wait_ms=9000)
        errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
        # go to Singles so the widget's own swatch row shows, then choose Full Length
        await pg.evaluate("() => { const r=document.querySelector('[data-pk-tier][value=\"1\"]'); if(r) r.click(); }")
        await pg.wait_for_timeout(1400)
        await pg.evaluate("""() => { const b=[...document.querySelectorAll('.pdp-length-option-block .pdp-size-btn')].find(x=>/full/i.test(x.innerText)); if(b && b.getAttribute('aria-disabled')!=='true') b.click(); }""")
        await pg.wait_for_timeout(1600)
        d = await pg.evaluate("""() => {
          const row=document.querySelector('[data-pk-swatches]');
          const sw=row?[...row.querySelectorAll('*')].filter(e=>e.getAttribute && e.getAttribute('data-pk-sw')):[];
          return {rowPresent: !!row, rowHidden: row? row.hidden : null, n: sw.length,
            len: (document.querySelector('.pdp-length-option-block .pdp-size-btn.active')||{}).innerText,
            items: sw.map(e=>({c:e.getAttribute('data-pk-sw'), av:e.getAttribute('data-clx-av'),
                               dis:e.getAttribute('aria-disabled'), cls:(e.className||'').toString().slice(0,60)}))};}""")
        ggg = [i for i in d["items"] if "Grass" in (i["c"] or "")]
        print("length chosen:", d.get("len"), "| widget swatches:", d["n"])
        print("Grass Grey Green in the widget row:", json.dumps(ggg, ensure_ascii=False))
        print("any blocked:", [i["c"] for i in d["items"] if i["av"] or i["dis"]=="true"])
        print("errors:", errs[:3])
asyncio.run(main())
