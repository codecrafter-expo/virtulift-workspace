import celeste_qa_ua  # noqa: F401
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import harness as H  # noqa: E402

async def main():
    out = {}
    async with H.session() as s:
        pg = await s.open("pkp", "d", wait_ms=9000)
        errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
        # --- 1. size chart: does Full Length drop 4X?
        await pg.click(".pdp-size-chart-link"); await pg.wait_for_timeout(1500)
        rows = lambda: pg.evaluate("""() => {
          const tbls=[...document.querySelectorAll('.clx-sc table, [class*="clx-sc"] table')];
          return tbls.map(t => ({head:[...t.querySelectorAll('th')].map(h=>h.innerText.trim()),
            rows:[...t.querySelectorAll('tbody tr')].filter(r=>r.offsetParent!==null).map(r=>[...r.children].map(c=>c.innerText.trim()))}));}""")
        out["chart_78"] = await rows()
        await pg.evaluate("""() => { const p=[...document.querySelectorAll('[class*="clx-sc"] button, .clx-sc button')].find(b=>/full length/i.test(b.innerText)); if(p) p.click(); }""")
        await pg.wait_for_timeout(900)
        out["chart_full"] = await rows()
        await pg.keyboard.press("Escape"); await pg.wait_for_timeout(600)
        # --- 2. avail: pick 4X then look at the Length chips
        await pg.evaluate("""() => { const b=[...document.querySelectorAll('.pdp-size-option-block .pdp-size-btn')].find(x=>/^4X/.test(x.innerText.trim())); if(b) b.click(); }""")
        await pg.wait_for_timeout(1800)
        out["after_4X"] = await pg.evaluate("""() => ({
          size: [...document.querySelectorAll('.pdp-size-option-block .pdp-size-btn')].map(b=>({t:b.innerText.replace(/\s+/g,' ').trim(), act:b.classList.contains('active'), av:b.getAttribute('data-clx-av'), dis:b.getAttribute('aria-disabled')})),
          len:  [...document.querySelectorAll('.pdp-length-option-block .pdp-size-btn')].filter(b=>b.offsetParent!==null).map(b=>({t:b.innerText.trim(), act:b.classList.contains('active'), av:b.getAttribute('data-clx-av'), dis:b.getAttribute('aria-disabled')}))
        })""")
        await H.page_shot(pg, "review/plus_4X")
        # --- 3. family row: the duplicated offer label
        out["family_html"] = await pg.evaluate("""() => { const a=document.querySelector('[class*="fam"] a'); return a ? a.innerHTML.replace(/\s+/g,' ').slice(0,700) : null; }""")
        out["errors"]=errs[:6]
    H.dump(out,"review2")
    print(json.dumps(out, indent=1, ensure_ascii=False)[:4000])
asyncio.run(main())
