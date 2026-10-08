import celeste_qa_ua  # noqa: F401
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import harness as H  # noqa: E402

async def main():
    out = {}
    async with H.session() as s:
        pg = await s.open("pk_live", "d", wait_ms=7000)
        await pg.evaluate("() => window.scrollTo(0,0)"); await pg.wait_for_timeout(600)
        await H.page_shot(pg, "fix3/top0")
        # layout of the two columns
        out["layout"] = await pg.evaluate("""() => {
          const r = e => { if(!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.x),Math.round(b.y+scrollY),Math.round(b.width),Math.round(b.height)]; };
          const shell = document.querySelector('.pdp-product-shell');
          const media = document.querySelector('.pdp-media-panel') || document.querySelector('.clx-tcg-stage');
          const info = document.querySelector('.pdp-product-info') || document.querySelector('.pdp-info-panel');
          return {shell: r(shell), cols: shell?getComputedStyle(shell).gridTemplateColumns:null, media: r(media),
                  mediaPos: media?getComputedStyle(media).position:null, info: r(info),
                  stage: r(document.querySelector('.clx-tcg-stage')), rail: r(document.querySelector('.clx-tcg-rail')),
                  docH: document.documentElement.scrollHeight};
        }""")
        # size / length grids
        out["grids"] = await pg.evaluate("""() => {
          const out = {};
          document.querySelectorAll('.pdp-option-button-grid, .bsc-family').forEach((g,i) => {
            const cs = getComputedStyle(g); const b = g.getBoundingClientRect();
            out['grid'+i] = {cls: g.className, cols: cs.gridTemplateColumns, display: cs.display, gap: cs.gap,
              rect: [Math.round(b.x),Math.round(b.y+scrollY),Math.round(b.width),Math.round(b.height)],
              btns: [...g.children].map(c => { const r2 = c.getBoundingClientRect(); const c2 = getComputedStyle(c);
                return {t:(c.innerText||'').replace(/\s+/g,' ').trim(), w:Math.round(r2.width), h:Math.round(r2.height),
                        br:c2.borderRadius, bw:c2.borderTopWidth, bc:c2.borderTopColor, bg:c2.backgroundColor, col:c2.color,
                        fs:c2.fontSize, fw:c2.fontWeight, act:c.classList.contains('active')}; })};
          });
          return out;
        }""")
        out["heads"] = await pg.evaluate("""() => {
          const g = s => [...document.querySelectorAll(s)].map(e => { const cs=getComputedStyle(e); const b=e.getBoundingClientRect();
            return {cls:e.className, txt:(e.innerText||'').replace(/\s+/g,' ').trim(), fs:cs.fontSize, fw:cs.fontWeight, col:cs.color,
                    rect:[Math.round(b.x),Math.round(b.y+scrollY),Math.round(b.width),Math.round(b.height)]}; });
          return {headRow: g('.pdp-option-heading-row, .pdp-size-heading-row'), head: g('.pdp-option-heading'),
                  sel: g('.pdp-option-selected-label'), link: g('.pdp-size-chart-link, .clx-pk-cmp')};
        }""")
        # ---- the price bug: click a size, then a length
        before = await pg.evaluate("() => [...document.querySelectorAll('.pdp-price-display')].map(e=>e.innerText.replace(/\s+/g,' ').trim())")
        await pg.click('.pdp-size-option-block .pdp-size-btn:not(.bsc-family__tile) >> nth=1'); await pg.wait_for_timeout(1800)
        after_size = await pg.evaluate("() => [...document.querySelectorAll('.pdp-price-display')].map(e=>e.innerText.replace(/\s+/g,' ').trim())")
        await pg.click('.pdp-length-option-block .pdp-size-btn >> nth=1'); await pg.wait_for_timeout(2200)
        after_len = await pg.evaluate("() => [...document.querySelectorAll('.pdp-price-display')].map(e=>e.innerText.replace(/\s+/g,' ').trim())")
        widget = await pg.evaluate("() => { const e=document.querySelector('.clx-pk__pi'); return e?e.innerText.replace(/\s+/g,' ').trim():null; }")
        out["price"] = {"before": before, "after_size": after_size, "after_len": after_len, "widget_after": widget}
        await H.page_shot(pg, "fix3/after_clicks")
    H.dump(out, "fix3_probe")
    print(json.dumps(out, indent=1, ensure_ascii=False))
asyncio.run(main())
