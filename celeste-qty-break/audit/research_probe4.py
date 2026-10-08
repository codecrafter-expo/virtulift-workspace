# Read-only: the pack -> plus jump test. No cart actions, no writes.
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
H.URLS["plus_live"] = "https://celestelamour.com/products/hl-high-waisted-side-pocket-plus-size-shaping-training-7-8-leggings?no_popup=1"
H.URLS["plus_2x_live"] = "https://celestelamour.com/products/hl-high-waisted-side-pocket-plus-size-shaping-training-7-8-leggings?variant=44935950532659&no_popup=1"
H.CELESTE = tuple(H.CELESTE) + ("plus_live", "plus_2x_live")

READ = r"""
() => {
  const q=s=>document.querySelector(s); const t=e=>e?(e.innerText||'').replace(/\s+/g,' ').trim():null;
  const form=q('form.shopify-product-form');
  const sel = form && (form.querySelector('input[name="id"]')||form.querySelector('select[name="id"]'));
  const active = g => [...document.querySelectorAll(g+' .pdp-option-selector')].filter(b=>b.classList.contains('active')||b.getAttribute('aria-checked')==='true'||b.getAttribute('aria-pressed')==='true').map(b=>t(b));
  return {
    url: location.href,
    variant_param: new URLSearchParams(location.search).get('variant'),
    form_variant: sel ? sel.value : null,
    colour_heading: t(q('.pdp-color-heading-row')),
    length_heading: t(q('.pdp-length-option-block .pdp-option-heading-row')),
    size_heading: t(q('.pdp-size-heading-row')),
    active_length: active('.pdp-length-option-block'),
    active_size: active('.pdp-size-option-block'),
    active_swatch: (()=>{const a=q('.pdp-color-swatch-grid [class*="active"], .pdp-color-swatch-grid [aria-checked="true"]');
        return a?{title:a.getAttribute('title')||a.getAttribute('aria-label'), cls:(a.className||'').toString().slice(0,80)}:null})(),
    sale: t(q('.pdp-sale-price')), compare: t(q('.pdp-compare-price')),
    pill: t(q('.pdp-promo-pill')),
    family_hrefs: [...document.querySelectorAll('.bsc-family a')].map(a=>({t:t(a), href:a.getAttribute('href')})),
    clx_price_row: t(q('.clx-pk [class*="price-row"], .clx-pk__price')),
    clx_tier: t(q('.clx-pk [class*="tier"][class*="sel"], .clx-pk [aria-checked="true"]')),
  };
}"""

async def main():
    res = {}
    async with H.session() as s:
        # --- A: pack page, default (6-Pack). Read family hrefs, then change Length + colour and re-read.
        pg = await s.open("pk_live", "d")
        res["pack_default"] = await pg.evaluate(READ)
        await H.page_shot(pg, "research/pack_live_d_default")
        # change Length to Full Length
        await pg.evaluate("""()=>{const b=[...document.querySelectorAll('.pdp-length-option-block .pdp-option-selector')].find(x=>/Full/.test(x.innerText)); if(b) b.click();}""")
        await pg.wait_for_timeout(2500)
        res["pack_after_full_length"] = await pg.evaluate(READ)
        # switch to Singles tier, then pick a colour that PLUS does not carry
        await pg.evaluate(r"""()=>{const b=[...document.querySelectorAll('.clx-pk *')].find(x=>/^\s*Singles\s*$/i.test(x.textContent||'') && (x.tagName==='BUTTON'||x.getAttribute('role')==='radio'||x.tagName==='LABEL')); if(b) b.click();}""")
        await pg.wait_for_timeout(2000)
        res["pack_singles"] = await pg.evaluate(READ)
        res["pack_singles_tiles"] = await pg.evaluate(r"""()=>[...document.querySelectorAll('.clx-pk [class*="tile"]')].slice(0,40).map(e=>(e.getAttribute('data-color')||e.getAttribute('title')||e.getAttribute('aria-label')||(e.innerText||'').replace(/\s+/g,' ').trim().slice(0,40)))""")
        # try to select Tibetan Red (a pack colour the plus product does NOT have)
        picked = await pg.evaluate("""()=>{
            const want='Tibetan Red';
            const cands=[...document.querySelectorAll('.clx-pk [data-color], .clx-pk [title], .clx-pk [aria-label]')];
            const el=cands.find(e=>(e.getAttribute('data-color')||e.getAttribute('title')||e.getAttribute('aria-label')||'').trim()===want);
            if(el){ el.click(); return true; }
            // fall back: the theme's own (hidden) swatch input
            const sw=[...document.querySelectorAll('.pdp-color-swatch-grid [title],.pdp-color-swatch-grid [aria-label]')]
                     .find(e=>(e.getAttribute('title')||e.getAttribute('aria-label')||'').trim()===want);
            if(sw){ sw.click(); return 'swatch'; }
            return false; }""")
        await pg.wait_for_timeout(2500)
        res["pack_colour_pick_result"] = picked
        res["pack_after_colour"] = await pg.evaluate(READ)
        await H.page_shot(pg, "research/pack_live_d_after_colour_length")

        # --- B: follow the 1X / 2X link exactly as rendered
        pg2 = await s.open("plus_2x_live", "d")
        res["plus_landing_2x"] = await pg2.evaluate(READ)
        await H.page_shot(pg2, "research/plus_live_d_landing_2x")
        # --- C: plus page bare
        pg3 = await s.open("plus_live", "d")
        res["plus_bare"] = await pg3.evaluate(READ)
        await H.page_shot(pg3, "research/plus_live_d_bare")
        pg4 = await s.open("plus_live", "m")
        res["plus_bare_m"] = await pg4.evaluate(READ)
        await H.page_shot(pg4, "research/plus_live_m_bare")
    H.dump(res, "research/_probe4_jump")
    print(json.dumps(res, indent=1, ensure_ascii=False))
asyncio.run(main())
