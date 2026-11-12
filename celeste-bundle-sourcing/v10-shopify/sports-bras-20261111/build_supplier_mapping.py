"""Build read-only source catalog and optional exact Shopify-to-Amazon handoff.

The supplier reference is a historical source mapping, never live stock proof.
Run with --catalog <new-product-snapshot.json> after the parent creates the
dedicated pack product. This script never calls or writes Shopify or AutoDS.
"""
import argparse
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'catalog'


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def nodes(value):
    if isinstance(value, list):
        return value
    if isinstance(value, dict):
        if 'nodes' in value:
            return value['nodes']
        if 'edges' in value:
            return [e['node'] for e in value['edges']]
    return []


def product(value):
    if 'data' in value:
        return product(value['data'])
    if 'product' in value:
        return product(value['product'])
    if 'productSet' in value:
        return product(value['productSet'])
    return value


def options(variant):
    return {o['name'].lower(): o['value'] for o in variant['selectedOptions']}


def write_csv(path, rows):
    with path.open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--catalog', type=Path)
    args = parser.parse_args()
    source = product(read(OUT / 'supplier-reference-before.json'))
    meta = {(x['namespace'], x['key']): x['value'] for x in source['sourceMetafields']}
    colors = json.loads(meta['amz', 'pack_colors'])
    gallery = json.loads(meta['amz_media', 'gallery_by_colour'])
    media = defaultdict(list)
    for image in nodes(source['media']):
        media[image['alt']].append(image)
    variants = nodes(source['variants'])
    assert len(variants) == 52, f'Expected52 supplier variants, found{len(variants)}'
    assert len(colors) == 13
    assert set(colors) == set(gallery)
    assert len({v['sku'] for v in variants}) == 52, 'Supplier ASIN must be unique per pack-size'
    assert all(re.fullmatch(r'B0[A-Z0-9]{8}', v['sku']) for v in variants)
    current_file = ROOT / 'research' / 'supplier-evidence.json'
    current = read(current_file) if current_file.exists() else None
    if current:
        current_map = {v['asin']:(v['pack'], v['size']) for v in current['variants']}
        source_map = {v['sku']:(options(v)['color'],options(v)['size']) for v in variants}
        assert current_map == source_map, 'Historical catalog differs from current Amazon variation map'

    rows = []
    packs = {}
    for pack, detail in colors.items():
        assert len(detail['colours']) == 3 and not detail.get('needs_review')
        pack_media = media[pack]
        assert len(pack_media) >= len(gallery[pack]), f'Missing source images: {pack}'
        hero = pack_media[0]
        hero_file = hero['preview']['image']['url'].split('/')[-1].split('?')[0]
        expected = gallery[pack][0].replace('+', '_')
        assert hero_file == expected, (pack, hero_file, expected)
        hero_url = hero['preview']['image']['url']
        if current:
            live_pack = next(p for p in current['packs'] if p['pack'] == pack)
            live_file = live_pack['heroUrl'].split('/')[-1].split('._')[0] + '.jpg'
            assert live_file == gallery[pack][0], (pack,live_file,gallery[pack][0])
        matching = [v for v in variants if options(v)['color'] == pack]
        assert {options(v)['size'] for v in matching} == {'Small', 'Medium', 'Large', 'X-Large'}
        packs[pack] = {
            'supplier_pack_name': pack,
            'customer_pack_label': ' / '.join(detail['colours']),
            'colours': detail['colours'],
            'pack_quantity': 3,
            'hero_image_url': hero_url,
            'source_hero_media_id': hero['id'],
            'gallery_urls': [m['preview']['image']['url'] for m in pack_media],
            'variants': {},
        }
        for variant in sorted(matching, key=lambda v: ['Small','Medium','Large','X-Large'].index(options(v)['size'])):
            size = options(variant)['size']
            row = {
                'supplier_brand': 'Nikuja',
                'supplier_parent_asin': meta['amz', 'parent_asin'],
                'supplier_child_asin': variant['sku'],
                'supplier_url': f'https://www.amazon.com/dp/{variant["sku"]}?th=1&psc=1',
                'supplier_pack_colour': pack,
                'supplier_size': size,
                'pack_quantity': 3,
                'source_reference_product_id': source['id'],
                'source_reference_variant_id': variant['id'],
                'hero_image_url': hero_url,
                'source_scraped_at': meta['amz', 'scraped_at'],
                'variation_mapping_reverified_at':current['capturedAt'] if current else '',
                'mapping_state': 'Exact source option mapping verified; not all child stock confirmed' if current else 'Source mapped; not live stock confirmation',
            }
            rows.append(row)
            packs[pack]['variants'][size] = {'asin':variant['sku'],'amazon_url':row['supplier_url'],'source_variant_id':variant['id']}
    write_csv(OUT / 'supplier-reference-map.csv', rows)
    catalog = {
        'source_product_id': source['id'],
        'source_parent_asin': meta['amz', 'parent_asin'],
        'source_scraped_at': meta['amz', 'scraped_at'],
        'variation_mapping_reverified_at':current['capturedAt'] if current else None,
        'stock_verification': 'Not verified by this mapping; refresh supplier availability per exact child ASIN',
        'selling_price': '39.95',
        'compare_at_price_requested': '69.99',
        'line_item_model': 'One Shopify variant, quantity1, per fixed3-pack',
        'native_variant_count': 52,
        'packs': packs,
    }
    (OUT / 'supplier-pack-metadata.json').write_text(json.dumps(catalog,indent=2)+'\n',encoding='utf-8')
    validation = {'source_variants':52,'packs':13,'sizes':['Small','Medium','Large','X-Large'],'unique_child_asins':52,'all_pack_colors_exact':True,'all_heroes_match_source_gallery_first':True,'all_52_variation_mappings_match_current_amazon':bool(current),'all_13_heroes_match_current_amazon':bool(current),'variants_invented':0,'new_shopify_catalog_verified':False}

    if args.catalog:
        new_product = product(read(args.catalog))
        new_variants = nodes(new_product['variants'])
        assert new_product['id'] != source['id'], 'Reference product must remain unchanged'
        assert len(new_variants) == 52
        new_by_sku = {v['sku']:v for v in new_variants}
        assert set(new_by_sku) == {v['sku'] for v in variants}
        mapped = []
        for row in rows:
            v = new_by_sku[row['supplier_child_asin']]
            opt = options(v)
            pack_opt = opt.get('color') or opt.get('colour') or opt.get('color pack') or opt.get('pack')
            assert pack_opt == row['supplier_pack_colour'], (v['id'],pack_opt,row['supplier_pack_colour'])
            assert opt['size'] == row['supplier_size']
            assert float(v['price']) == 39.95, (v['id'],v['price'])
            mapped.append({
                'shopify_product_id':new_product['id'],
                'shopify_variant_id':v['id'],
                'shopify_sku':v['sku'],
                **row,
                'autods_buy_quantity':1,
                'units_inside_supplier_pack':3,
                'selling_price_usd':v['price'],
                'autods_mapping_state':'Ready to map; not configured by this script',
            })
            packs[row['supplier_pack_colour']]['variants'][row['supplier_size']]['shopify_variant_id'] = v['id']
        write_csv(OUT / 'shopify-autods-pack-map.csv',mapped)
        catalog['shopify_product_id'] = new_product['id']
        catalog['shopify_handle'] = new_product['handle']
        catalog['shopify_status'] = new_product.get('status')
        (OUT / 'shopify-pack-metadata.json').write_text(json.dumps(catalog,indent=2)+'\n',encoding='utf-8')
        validation['new_shopify_catalog_verified'] = True
        validation['new_shopify_product_id'] = new_product['id']
    (OUT / 'mapping-validation.json').write_text(json.dumps(validation,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(validation))


if __name__ == '__main__':
    main()
