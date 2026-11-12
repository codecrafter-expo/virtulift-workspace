"""Prepare draft-only config. Never publish or enable checkout from this script."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
source = json.loads((ROOT / 'tank-catalog.json').read_text(encoding='utf-8'))
clone = json.loads((ROOT / 'draft-clone.json').read_text(encoding='utf-8'))
by_title = {v['title']: v for v in source['variants']['nodes']}
variants = []
for v in clone['variants']['nodes']:
    original = by_title[v['title']]
    options = {o['name'].lower(): o['value'] for o in v['selectedOptions']}
    media = original['media']['nodes']
    variants.append({
        'id': int(v['id'].split('/')[-1]),
        'color': options['color'], 'size': options['size'],
        'image': media[0]['preview']['image']['url'] if media else '',
        'available': original['inventoryPolicy'] == 'CONTINUE' or original['inventoryQuantity'] > 0,
        'inventoryQuantity': original['inventoryQuantity'],
        'inventoryPolicy': original['inventoryPolicy'],
    })
config = {'enabled': True, 'checkoutReady': False, 'productId': int(clone['id'].split('/')[-1]),
          'price': 3995, 'compare': 6999, 'variants': variants}
out = ROOT / 'after'
(out / 'snippets').mkdir(parents=True, exist_ok=True)
(out / 'sections').mkdir(parents=True, exist_ok=True)
(out / 'snippets/sb-tank-trio-config.liquid').write_text(
    '{% comment %}DRAFT ONLY. Catalog snapshot for visual review. checkoutReady remains false until pricing and fulfillment are activated and verified.{% endcomment %}\n'
    + json.dumps(config, separators=(',', ':')) + '\n', encoding='utf-8')
section = (ROOT / 'before/sections/sb-cart.liquid').read_text(encoding='utf-8')
needle = '"variants": {% if up != blank %}{{ upsell_variants | strip_newlines | strip }}{% else %}[]{% endif %}'
assert section.count(needle) == 1
section = section.replace(needle, needle + ',\n        "trio": {% render \'sb-tank-trio-config\' %}')
(out / 'sections/sb-cart.liquid').write_text(section, encoding='utf-8')
(ROOT / 'preview-config.json').write_text(json.dumps(config, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'variants': len(variants), 'images': sum(bool(v['image']) for v in variants),
                  'checkoutReady': config['checkoutReady']}))
