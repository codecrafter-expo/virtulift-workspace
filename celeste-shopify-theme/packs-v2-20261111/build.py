"""Build isolated, supplier-backed v2 draft files. No network or store writes."""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'theme'
prices = {2: '64.95', 3: '89.99', 4: '114.95', 6: '159.95'}
brands = {2: 'SINOPHANT', 3: 'Blisset', 4: 'CHRLEISURE', 6: 'LZYVOO'}
catalog, variants, omitted = [], [], []
for count in prices:
    raw = json.loads((ROOT / f'research/supplier-{count}.json').read_text(encoding='utf-8'))
    images = {k.replace('\\/', '/'): v for k, v in raw['colorImages'].items()}
    groups = {}
    for asin, values in raw['dimensionValuesDisplayData'].items():
        row = dict(zip(raw['dimensions'], values))
        if count == 3 and row.get('team_name') != 'Two Pocket':
            continue
        color, size = row['color_name'], row['size_name']
        clean = re.sub(r'^4 Packs -\s*|^6 Packs -\s*', '', color)
        if count == 3:
            clean = re.sub(r'^\d+-(?:pokets-)?', '', clean)
        colors = [s.strip().title() for s in re.split('/|,', clean)]
        if count == 2 and colors == ['Black']:
            colors = ['Black', 'Black']
        if len(colors) != count:
            omitted.append({'pack': count, 'asin': asin, 'label': color, 'reason': 'Ambiguous number of colors'})
            continue
        label = ' / '.join(colors)
        key = ('Two Pocket ' if count == 3 else '') + color
        shots = images.get(key, [])
        urls = [x.get('hiRes') or x.get('large') for x in shots if x.get('hiRes') or x.get('large')]
        if not urls:
            omitted.append({'pack': count, 'asin': asin, 'label': color, 'reason': 'No matching supplier photo'})
            continue
        group = groups.setdefault(label, {'label': label, 'colors': colors, 'images': urls[:6], 'sizes': {}})
        group['sizes'][size] = asin
        variants.append({'optionValues': [{'optionName': 'Pack', 'name': f'{count}-Pack'}, {'optionName': 'Color Pack', 'name': label}, {'optionName': 'Size', 'name': size}], 'price': prices[count], 'sku': f'CLV2-{count}-{asin}', 'inventoryPolicy': 'DENY', 'inventoryItem': {'tracked': True, 'requiresShipping': True}})
    preferred = {2: 'Black / Navy', 3: 'Black / Black / Black', 4: 'Black / Grey / Navy / Wine', 6: 'Black / Gray / Navy / Burgundy / Army Green / Brown'}[count]
    packs = sorted(groups.values(), key=lambda g: (g['label'] != preferred, len(set(g['colors'])) != 1, g['label']))
    catalog.append({'count': count, 'price': float(prices[count]), 'supplier': brands[count], 'pockets': count != 2, 'fabric': '92% polyester / 8% spandex' if count in [2, 3] else '78% polyester / 22% spandex', 'care': 'Hand wash only' if count == 4 else 'Tumble dry low' if count == 2 else 'Machine wash', 'sizeOrder': raw['variationValues']['size_name'], 'packs': packs})

options = []
for name in ['Pack', 'Color Pack', 'Size']:
    vals = list(dict.fromkeys(next(x['name'] for x in v['optionValues'] if x['optionName'] == name) for v in variants))
    options.append({'name': name, 'position': len(options) + 1, 'values': [{'name': s} for s in vals]})
payload = {'identifier': {'id': 'gid://shopify/Product/8065544749107'}, 'input': {'title': 'UltraSculpt™ High-Rise Pocket Legging Packs v2.0', 'handle': 'ultrasculpt-high-rise-legging-packs-v2-0', 'status': 'DRAFT', 'templateSuffix': 'tc-pack-v2', 'descriptionHtml': '<p>Choose a coordinated 2-, 3-, 4- or 6-pack. Each pack contains one size and a fixed color combination. Two-packs are plain-sided; 3-, 4- and 6-packs have pockets. Size ranges and fabric vary by pack.</p>', 'productOptions': options, 'variants': variants}}
(ROOT / 'product-set.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
(ROOT / 'supplier-catalog.json').write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding='utf-8')
(ROOT / 'research/excluded-variants.json').write_text(json.dumps(omitted, indent=2), encoding='utf-8')
for folder in ['assets', 'layout', 'sections', 'templates']:
    (OUT / folder).mkdir(parents=True, exist_ok=True)
(OUT / 'assets/cl-packs-v2-data.js').write_text('window.CelestePacksV2 = ' + json.dumps(catalog, ensure_ascii=False) + ';', encoding='utf-8')
baseline = (ROOT / 'original-template-copy.json').read_text(encoding='utf-8')
template = json.loads(baseline[baseline.index('{'):])
template['sections']['cl_v2_summary_position'] = {'type': 'cl-v2-summary-position', 'settings': {}}
template['order'].append('cl_v2_summary_position')
(OUT / 'templates/product.tc-pack-v2.json').write_text(json.dumps(template, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'variants': len(variants), 'combinations': {x['count']: len(x['packs']) for x in catalog}, 'excludedRows': len(omitted)}))
