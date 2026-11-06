"""Scoped V7/V8 post-purchase details refresh; never writes to Shopify."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent

def once(text, old, new):
    assert text.count(old) == 1, (old[:100], text.count(old))
    return text.replace(old, new, 1)

def apply_refresh(after, version):
    section = after / f'sections/clx-square-pdp-{version}.liquid'
    body = section.read_text(encoding='utf-8')
    body = once(body, "{%- render 'hl-pdp-parity' -%}", "{%- render 'clx-" + version + "-details-parity' -%}")
    anchor = "{{ 'clx-" + version + "-offers.css' | asset_url | stylesheet_tag }}"
    body = once(body, anchor, anchor + "\n{{ 'clx-" + version + "-details.css' | asset_url | stylesheet_tag }}\n<script src=\"{{ 'clx-" + version + "-details.js' | asset_url }}\" defer></script>")
    body = once(body, 'Free standard shipping on orders over {{ celeste_ship_min | times: 100 | money_without_trailing_zeros }}', 'Free standard shipping')
    # The inherited payment_terms form uses a single variant's price, not the chosen bundle.
    start = body.index('{%- assign celeste_v = product.selected_or_first_available_variant -%}')
    end = body.index('{% endif %}', start)
    body = body[:start] + '<div class="pp-shipping-returns-text">Available payment options are shown at checkout.</div>\n\n' + body[end:]
    section.write_text(body, encoding='utf-8', newline='\n')

    template = after / f'templates/product.square-hero-{version}.json'
    data = json.loads(template.read_text(encoding='utf-8'))
    main = data['sections']['clx_square_pdp_main']
    removed = [k for k,b in main['blocks'].items() if b['type'] in ('offerings','offering_tab','offering_card')]
    for key in removed:
        del main['blocks'][key]
    main['block_order'] = [k for k in main['block_order'] if k not in removed]
    shipping = main['blocks']['shipping_returns_mALVCn']['settings']
    shipping.update(shipping_title='Shipping to United States',shipping_text='Free standard shipping')
    for b in main['blocks'].values():
        if b['type']=='custom_liquid':
            b['settings']['custom_liquid'] = b['settings'].get('custom_liquid','').replace('free standard shipping over $75','free standard shipping').replace('Free standard shipping on orders over $75','Free standard shipping')
    accordion = data['sections']['blocks_PamEi8']['blocks']['ai_gen_block_cab90a9_tHjtWF']['settings']
    accordion.update(first_tab_open=False, section_heading='',tab2_title='Curve-Hugging, UltraSculpt™ Fabric')
    cross = data['sections']['pdp_cross_sell_tabs_aKQrP3']['settings']
    cross.update(padding_top=32,padding_top_mobile=24)
    template.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8',newline='\n')

    parity = (ROOT/'before/hl-pdp-parity.liquid').read_text(encoding='utf-8')
    parity = once(parity, '  const placeMovable = (sec) => {', "  const placeMovable = (sec) => {\n    // These draft PDPs have their own details placement; preserve the rest of parity.\n    if (sec.matches('.clx-v7, .clx-v8')) return;")
    (after/f'snippets/clx-{version}-details-parity.liquid').write_text(parity,encoding='utf-8',newline='\n')
    for ext in ['css','js']:
        (after/f'assets/clx-{version}-details.{ext}').write_text((ROOT/f'src/clx-details.{ext}').read_text(encoding='utf-8'),encoding='utf-8',newline='\n')
