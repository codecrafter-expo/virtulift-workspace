"""Build scoped sports-bra catalog wiring from verified child-variant metadata."""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parent
metadata = json.loads((ROOT / 'catalog/shopify-pack-metadata.json').read_text(encoding='utf-8'))
image_map_file = ROOT / 'catalog/individual-image-square-grey-urls.json'
if not image_map_file.exists():
    image_map_file = ROOT / 'catalog/individual-image-urls.json'
image_map = json.loads(image_map_file.read_text(encoding='utf-8')) if image_map_file.exists() else {}
if 'images' in image_map:
    image_map = image_map['images']
image_map = {colour: value.get('url', '') if isinstance(value, dict) else value for colour, value in image_map.items()}
PRODUCT_ID = 8065744306227
HANDLE = 'ultrasculpt-sports-bras-3-pack'
size_labels = {'Small': 'S', 'Medium': 'M', 'Large': 'L', 'X-Large': 'XL'}
chart = [
    {'size':'S', 'cups':['30C','30D','30DD','32A','32B','32C','32D']},
    {'size':'M', 'cups':['32DD','34A','34B','34C','34D','34DD','36A']},
    {'size':'L', 'cups':['36B','36C','36D','36DD','38A','38B','38C']},
    {'size':'XL', 'cups':['38D','38DD','40A','40B','40C','40D','42A']},
]
def j(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'))
lines = [
    '{%- comment -%}Fixed supplier three-packs. IDs and pack contents are from the verified catalog.',
    'Availability is Shopify storefront availability, not a claim of current Amazon stock.',
    'A wrong product, missing child variant, unavailable variant, or non-$39.95 price is disabled.',
    'Cart component photos are display-only; quantity 1 of a native pack variant is fulfilled.{%- endcomment -%}',
    "{%- assign bra_product = all_products['" + HANDLE + "'] -%}",
    '{',
    '"enabled": {% if bra_product.id == ' + str(PRODUCT_ID) + ' %}true{% else %}false{% endif %},',
    '"productId": ' + str(PRODUCT_ID) + ',',
    '"title": "UltraSculpt™ Sports Bras", "price":3995, "compare":6999,',
    '"sizeChart":' + j(chart) + ',',
    '"packs":[',
]
seen = set()
packs = list(metadata['packs'].values())
for pack_index, pack in enumerate(packs):
    slug = re.sub(r'[^a-z0-9]+', '-', pack['supplier_pack_name'].lower()).strip('-')
    lines.append((',' if pack_index else '') + '{"id":' + j(slug) + ',"label":' + j(pack['customer_pack_label']) + ',"colors":' + j(pack['colours']) + ',"image":' + j(pack['hero_image_url']) + ',')
    images = [image_map.get(colour, '') for colour in pack['colours']]
    if any(images):
        lines.append('"images":' + j(images) + ',')
    lines.append('"variants":[')
    for size_index, (supplier_size, short_size) in enumerate(size_labels.items()):
        data = pack['variants'][supplier_size]
        child_id = int(data['shopify_variant_id'].rsplit('/', 1)[-1])
        assert child_id not in seen, child_id
        seen.add(child_id)
        lines.append("{%- assign bra_variant = bra_product.variants | where: 'id', " + str(child_id) + " | first -%}")
        lines.append((',' if size_index else '') + '{"id":' + str(child_id) + ',"size":' + j(short_size) + ',"available":{% if bra_product.id == ' + str(PRODUCT_ID) + ' and bra_variant.id == ' + str(child_id) + ' and bra_variant.available and bra_variant.price == 3995 %}true{% else %}false{% endif %}}')
    lines.append(']}')
lines.append(']}')
assert len(packs) == 13 and len(seen) == 52
snippet = ROOT / 'after/snippets/sb-bra-pack-config.liquid'
snippet.parent.mkdir(parents=True, exist_ok=True)
snippet.write_text('\n'.join(lines) + '\n', encoding='utf-8')

base = (ROOT / 'before/sections/sb-cart.liquid').read_text(encoding='utf-8')
needle = '"trio": {% render \'sb-tank-trio-config\' %}'
assert base.count(needle) == 1
updated = base.replace(needle, '"trio": {"enabled":false},\n        "braPack": {% render \'sb-bra-pack-config\' %}')
section = ROOT / 'after/sections/sb-cart.liquid'
section.parent.mkdir(parents=True, exist_ok=True)
section.write_text(updated, encoding='utf-8')
assert updated.replace('"trio": {"enabled":false},\n        "braPack": {% render \'sb-bra-pack-config\' %}', needle) == base
(ROOT / 'catalog/liquid-config-build.json').write_text(json.dumps({
    'productId': PRODUCT_ID, 'handle': HANDLE, 'packs':len(packs), 'variantCount':len(seen),
    'source':'catalog/shopify-pack-metadata.json', 'individualImageMap':str(image_map_file) if image_map_file.exists() else None,
    'sectionOnlyChange':'Disable prior tank trio; render braPack config. Existing markup/schema/footer untouched.',
    'shopifyWrites':False,
}, indent=2) + '\n', encoding='utf-8')
print('Built 13 packs / 52 exact child IDs. Shopify availability + 3995 price guard included.')
