"""Generate a trusted Function catalog and an unverified fulfillment handoff.

Reads only the captured source/clone JSON snapshots. Does not call Shopify,
AutoDS, or publish/deploy anything.
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = json.loads((ROOT.parent / 'tank-catalog.json').read_text(encoding='utf-8-sig'))
CLONE = json.loads((ROOT.parent / 'draft-clone.json').read_text(encoding='utf-8-sig'))


def dimensions(variant):
    options = {x['name'].lower(): x['value'] for x in variant['selectedOptions']}
    return options['color'], options['size']


def main():
    assert SOURCE['id'] == 'gid://shopify/Product/7847446249523'
    assert CLONE['id'] == 'gid://shopify/Product/8065696399411'
    assert CLONE['status'] == 'DRAFT'
    source = {dimensions(v): v for v in SOURCE['variants']['nodes']}
    clone = {dimensions(v): v for v in CLONE['variants']['nodes']}
    assert len(source) == len(clone) == 99
    assert set(source) == set(clone)
    assert all(v['price'] == '19.95' for v in source.values())
    assert all(v['price'] == '39.95' and v['compareAtPrice'] is None for v in clone.values())
    assert len({v['id'] for v in clone.values()}) == 99

    records = {v['id']: {'color': color, 'size': size}
               for (color, size), v in clone.items()}
    config = (
        '// Build-time trusted catalog from the verified DRAFT tank clone snapshot.\n'
        '// Eligibility never comes from cart properties or browser prices.\n'
        'export const TANK_TRIO_CONFIG = Object.freeze({\n'
        f'  productId: {json.dumps(CLONE["id"])},\n'
        '  baseUsdCents: 3995,\n'
        '  variants: Object.freeze(' + json.dumps(records, indent=2, ensure_ascii=False) + '),\n'
        '});\n'
    )
    (ROOT / 'src' / 'tank-trio-config.mjs').write_text(config, encoding='utf-8')
    fields = ['source_product_id', 'source_variant_id', 'source_sku',
              'clone_product_id', 'clone_variant_id', 'clone_sku', 'color', 'size',
              'source_price_usd', 'clone_base_price_usd', 'autods_mapping_status']
    with (ROOT / 'fulfillment-map.csv').open('w', encoding='utf-8-sig', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for dims, variant in clone.items():
            original = source[dims]
            writer.writerow({
                'source_product_id': SOURCE['id'], 'source_variant_id': original['id'],
                'source_sku': original.get('sku', ''), 'clone_product_id': CLONE['id'],
                'clone_variant_id': variant['id'], 'clone_sku': variant.get('sku', ''),
                'color': dims[0], 'size': dims[1], 'source_price_usd': '19.95',
                'clone_base_price_usd': '39.95', 'autods_mapping_status': 'UNVERIFIED_IN_AUTODS',
            })
    print('Generated trusted catalog: 99 variants; fulfillment map: 99 rows (unverified in AutoDS).')


if __name__ == '__main__':
    main()
