# Read-only: feature parity probes + the cross-link jump test. No cart actions.
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
PLUS = "https://celestelamour.com/products/hl-high-waisted-side-pocket-plus-size-shaping-training-7-8-leggings?no_popup=1"
H.URLS["plus_live"] = PLUS
H.CELESTE = tuple(H.CELESTE) + ("plus_live",)

PROBE = r"""
() => {
  const q = s => document.querySelector(s);
  const vis = el => { if(!el) return false; const cs=getComputedStyle(el), r=el.getBoundingClientRect();
                      return cs.display!=='none' && cs.visibility!=='hidden' && (r.width>0||r.height>0); };
  const txt = el => el ? (el.innerText||'').replace(/\s+/g,' ').trim().slice(0,160) : null;
  const o = {};
  o.url = location.href;
  o.theme = window.Shopify && Shopify.theme && {id:Shopify.theme.id, role:Shopify.theme.role};
  o.variant_param = new URLSearchParams(location.search).get('variant');
  // ---- media / gallery column
  const galSel = ['.clx-pk-tcgal','[class*="clx-pk-tcgal"]','.clx-pk-gal','[class*="clx-pk-gal"]',
                  '.pdp-gallery','.product__media-wrapper','[class*="m-product-media"]','[class*="pdp-media"]',
                  '.hl-gallery','[class*="gallery"]'];
  o.gallery = galSel.map(s=>{const el=q(s); return el?{sel:s, cls:(el.className||'').toString().slice(0,140), vis:vis(el), h:Math.round(el.getBoundingClientRect().height)}:null}).filter(Boolean);
  // ---- feature checklist
  const F = {};
  F.tc_gallery_rail   = ['.clx-pk-tcgal, .clx-pk-tcgal__rail, [class*="tcgal"]'];
  F.tc_pack_gallery   = ['[class*="clx-pk-gal"]'];
  F.tc_size_row       = ['.pdp-size-heading-row'];
  F.tc_length_row     = ['.pdp-length-option-block .pdp-option-heading-row'];
  F.compare_lengths   = ['.clx-pk-cmp-open, [data-clx-compare], a[href*="compare"], .pdp-option-heading-row a, .pdp-option-heading-row button'];
  F.size_guide_tile   = ['.pdp-size-heading-row a, .pdp-size-heading-row button, [data-clx-guide], .clx-pk-guide-open'];
  F.pack_tiers        = ['.clx-pk__tiers, .clx-pk [class*="tier"]'];
  F.colour_tiles      = ['.clx-pk [class*="tile"]'];
  F.colour_swatches   = ['.pdp-color-swatch-grid'];
  F.per_unit_price    = ['.clx-pk [class*="per"], .clx-pk__per, .clx-pk [class*="price-row"]'];
  F.arrives_line      = ['.clx-pk [class*="ship"], .clx-pk [class*="arriv"]'];
  F.sticky_atc        = ['.hl-sticky-atc, [class*="sticky-atc"], [class*="sticky-add"], .clx-pk__sticky, [class*="pdp-sticky"]'];
  F.widget            = ['.clx-pk'];
  F.bundle_slots      = ['.clx-pk [class*="slot"]'];
  F.plus_family_row   = ['.bsc-family'];
  F.product_matrix    = ['script[id^="ProductMatrixJson"]'];
  o.features = {};
  for (const [k, sels] of Object.entries(F)) {
    let hit = null;
    for (const s of sels) { const els=[...document.querySelectorAll(s)]; if (els.length) { hit={sel:s, n:els.length, vis:els.some(vis), text:txt(els.find(vis)||els[0])}; break; } }
    o.features[k] = hit;
  }
  // ---- printed row labels
  o.labels = {
    length_heading: txt(q('.pdp-length-option-block .pdp-option-heading-row')),
    size_heading:   txt(q('.pdp-size-heading-row')),
    colour_heading: txt(q('.pdp-color-heading-row')),
    fit_cue:        txt(q('.clx-fit-cue')),
  };
  o.length_buttons = [...document.querySelectorAll('.pdp-length-option-block .pdp-option-button-grid > *')].map(e=>({t:txt(e), tag:e.tagName.toLowerCase(), href:e.getAttribute('href'), cls:(e.className||'').toString().slice(0,90)}));
  o.size_buttons   = [...document.querySelectorAll('.pdp-size-option-block .pdp-option-button-grid.hl-size-grid > *')].map(e=>({t:txt(e), tag:e.tagName.toLowerCase(), href:e.getAttribute('href'), cls:(e.className||'').toString().slice(0,90)}));
  o.family_buttons = [...document.querySelectorAll('.bsc-family > *')].map(e=>({t:txt(e), tag:e.tagName.toLowerCase(), href:e.getAttribute('href'),
        data:Object.fromEntries([...e.attributes].filter(a=>a.name.startsWith('data-')).map(a=>[a.name,a.value])), cls:(e.className||'').toString().slice(0,90)}));
  o.family_wrap = (()=>{const el=q('.bsc-family'); return el?{cls:(el.className||'').toString(), vis:vis(el), label:txt(el.previousElementSibling)}:null})();
  // ---- price texts
  o.price = { sale: txt(q('.pdp-sale-price')), compare: txt(q('.pdp-compare-price')),
              promo_pill: txt(q('.pdp-promo-pill')), offerings: txt(q('.pdp-offerings-block')) };
  // ---- selected options as the page sees them
  o.selected = (()=>{const f=q('form.shopify-product-form'); if(!f) return null;
     const i=f.querySelector('input[name="id"], select[name="id"]'); return i? i.value : null})();
  o.atc_text = txt(q('form.shopify-product-form button[type="submit"], form.shopify-product-form [type="submit"]'));
  return o;
}"""

async def main():
    async with H.session() as s:
        out = {}
        for key in ("plus_live", "pk_live"):
            for vp in ("d", "m"):
                pg = await s.open(key, vp)
                out["%s_%s" % (key, vp)] = await pg.evaluate(PROBE)
        H.dump(out, "research/_probe3_features")
        print(json.dumps(out, indent=1, ensure_ascii=False))
asyncio.run(main())
