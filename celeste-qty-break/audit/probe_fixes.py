import celeste_qa_ua  # noqa: F401
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import harness as H  # noqa: E402
async def main():
    out={}
    async with H.session() as s:
        # 1) the avail sentence on the STRAIGHT page, Grass Grey Green + Full Length
        pg = await s.open("pk","d", wait_ms=9000)
        errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
        picked = await pg.evaluate("""() => {
          const sw=[...document.querySelectorAll('[data-pk-sw], .pdp-color-swatch [data-colour], .clx-pk__sw')];
          const g=[...document.querySelectorAll('*')].find(e=>/grass grey green/i.test(e.getAttribute&&(e.getAttribute('data-pk-sw')||e.getAttribute('aria-label')||'')||''));
          if(g){g.click(); return 'clicked swatch';} return 'no swatch found';}""")
        await pg.wait_for_timeout(1200)
        await pg.evaluate("""() => { const b=[...document.querySelectorAll('.pdp-length-option-block .pdp-size-btn')].find(x=>/full/i.test(x.innerText)); if(b&&b.getAttribute('aria-disabled')!=='true') b.click(); }""")
        await pg.wait_for_timeout(1800)
        out["straight"] = {"pick": picked,
            "note": await pg.evaluate("""() => { const n=document.querySelector('[id*="clx-av-note"], .clx-av__note, [class*="av__note"]'); return n?(n.innerText||'').replace(/\s+/g,' ').trim():null; }"""),
            "colour": await pg.evaluate("() => { const e=document.querySelector('.pdp-selected-color-label'); return e?e.innerText.trim():null; }"),
            "errors": errs[:4]}
        # 2) the family subtitle on both pages
        for key,lab in (("pk","straight"),("pkp","plus")):
            p2 = await s.open(key,"d", wait_ms=9000)
            out[lab+"_fam"] = await p2.evaluate("""() => ({
               title: (document.querySelector('.clx-fam__title')||{}).innerText,
               sub: (document.querySelector('.clx-fam__sub')||{}).innerText,
               cards: document.querySelectorAll('.clx-fam__card').length })""")
    print(json.dumps(out, indent=1, ensure_ascii=False))
asyncio.run(main())
