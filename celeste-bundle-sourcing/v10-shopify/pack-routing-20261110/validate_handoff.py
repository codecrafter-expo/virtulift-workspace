"""Verify the exact supplier-to-Shopify map and the disabled deployment artifact."""
import csv
import hashlib
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlparse
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent

def read(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8-sig'))

def main():
    mapping = read('mapping.json')
    rows = mapping['rows']
    assert len(rows) == 56
    assert Counter(r['PackGarments'] for r in rows) == {2: 12, 4: 20, 6: 24}
    assert len({r['PresetID'] for r in rows}) == 12
    assert len({r['SKU'] for r in rows}) == len({r['BuyID'] for r in rows}) == 56
    assert len({r['ShopifyVariantID'] for r in rows}) == 56
    verified = {}
    for product in read('shopify/readback.json')['data'].values():
        assert product['status'] == 'DRAFT' and product['totalInventory'] == 0
        for v in product['variants']['nodes']:
            verified[v['sku']] = (product, v)
    prices = {2: Decimal('64.95'), 4: Decimal('114.95'), 6: Decimal('159.95')}
    for row in rows:
        assert row['ShopifyQuantity'] == row['SupplierBuyQuantity'] == 1
        assert not row['AutoDSConnected']
        assert row['AmazonURL'] == 'https://www.amazon.com/dp/' + row['BuyID']
        product, variant = verified[row['SKU']]
        assert product['id'].split('/')[-1] == row['ShopifyProductID']
        assert variant['id'].split('/')[-1] == row['ShopifyVariantID']
        assert Decimal(variant['price']) == prices[row['PackGarments']]
        meta = {m['key']: m['value'] for m in variant['metafields']['nodes']}
        assert meta['amazon_asin'] == row['BuyID']
        assert meta['source_size'] == row['SupplierSize']
        assert meta['source_color'] == row['SupplierColor']
        assert meta['buy_quantity'] == '1'
    with (ROOT / 'AUTODS-CONNECT-PENDING-DO-NOT-UPLOAD.csv').open(encoding='utf-8-sig', newline='') as f:
        auto = list(csv.DictReader(f))
    assert len(auto) == 56
    assert list(auto[0]) == ['ProductId', 'BuyId', 'Supplier', 'SupplierRegion', 'VariantSKU']
    for a, r in zip(auto, rows):
        assert a == dict(ProductId=r['ShopifyProductID'], BuyId=r['BuyID'], Supplier='amazon', SupplierRegion='us', VariantSKU=r['SKU'])
    wb = load_workbook(ROOT / 'V10-AMAZON-PACK-MAP.xlsx')
    assert wb.sheetnames == ['Read Me', '12 Bundles', '2 Pair Map', '4 Pair Map', '6 Pair Map', 'Exact Size Links']
    for count, expected in ((2, 12), (4, 20), (6, 24)):
        ws = wb[f'{count} Pair Map']
        assert ws.max_row == expected + 1
        assert all(ws.cell(i, 5).hyperlink is not None for i in range(2, expected + 2))
    config = read('staged-ui/config.disabled.json')
    assert config['catalog']['enabled'] is False
    assert len(config['catalog']['rows']) == 56 and len(config['ui']['presets']) == 12
    images = read('live-cart-reference/cart-images.json')
    map_by_sku = {r['SKU']: r for r in rows}
    for row in config['catalog']['rows']:
        mapped = map_by_sku[row['shopify']['sku']]
        assert row['shopify']['variantId'] == mapped['ShopifyVariantID']
        assert not row['mappedToAutoDS'] and not row['shopify']['available']
        assert not row['shopify']['discountIsolationVerified']
        view = row['presentation']
        assert view['v'] == 1 and view['size'] == row['supplier']['size']
        expected_length = '' if row['supplier']['length'] == 'Supplier standard length; no length choice' else row['supplier']['length']
        assert view['length'] == expected_length
        assert len(view['pairs']) == row['garments']
        assert [pair['colour'] for pair in view['pairs']] == row['storeColours']
        for pair in view['pairs']:
            assert pair['image'] == images[pair['imageColour']]['src']
            uri = urlparse(pair['image'])
            assert uri.scheme == 'https' and uri.hostname in {'cdn.shopify.com', 'celestelamour.com'}
    for folder, expected in [('staged-ui', 8), ('staged-cart', 1)]:
        manifest = read(folder + '/build/manifest.json')
        assert len(manifest['files']) == expected
        if folder == 'staged-ui':
            assert manifest['catalogEnabled'] is False
        else:
            assert manifest['shopifyCartItemsExpanded'] is False
            original = ROOT / 'live-cart-reference/admin-assets/sb-cart.js'
            assert hashlib.sha256(original.read_bytes()).hexdigest() == manifest['sourceSha256']
        for name, record in manifest['files'].items():
            data = (ROOT / folder / 'build' / name).read_bytes()
            assert hashlib.sha256(data).hexdigest() == record['sha256'], name
    live = read('live-cart-reference/live-inspection.json')
    assert live['theme']['id'] == 146022301747 and live['theme']['role'] == 'main'
    assert live['isolatedBotCart'] is True and live['orderPlaced'] is False
    for tier in live['tiers']:
        count = tier['tier'] * 2
        assert len(tier['items']) == tier['cart']['item_count'] == count
        assert tier['cart']['total_price'] == int(prices[count] * 100)
    print('PASS: 12 presets, 56 exact SKU/ASIN/size/photo routes, 3 draft products, 6 workbook tabs, 9 staged file hashes, 3 live cart baselines; routing disabled.')

if __name__ == '__main__':
    main()
