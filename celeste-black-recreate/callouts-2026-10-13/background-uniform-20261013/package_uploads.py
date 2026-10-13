"""Require every shadow-preserving asset before assembling the draft gallery."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ORDER = ['hero', 'slimming-look', 'shape-support', 'no-roll-no-slip']
manifest = json.loads((ROOT / 'manifest.json').read_text(encoding='utf-8'))
assert len(manifest) == 48
mapping = {}
receipts = []
for job in manifest:
    path = Path(job['final_path'])
    assert hashlib.sha256(path.read_bytes()).hexdigest() == job['sha256'], job['key']
    receipt = json.loads((ROOT / 'uploads' / (job['key'] + '.json')).read_text(encoding='utf-8'))
    assert receipt['key'] == job['key']
    assert receipt['url'].startswith('https://cdn.shopify.com/')
    assert 'celeste-uniform-shadow-' + job['key'] + '-20261013' in receipt['url']
    views = mapping.setdefault(job['color'], {'mobile': [None]*4, 'desktop': [None]*4})
    views[job['layout']][ORDER.index(job['type'])] = receipt['url']
    receipts.append({**receipt, 'sha256':job['sha256'], 'dimensions':job['output_dimensions']})
assert len(mapping) == 6 and all(all(urls) for views in mapping.values() for urls in views.values())
for name, data in [('responsive-shopify-images.json', mapping), ('upload-receipts.json', receipts)]:
    (ROOT / name).write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8', newline='\n')
print('Validated 48 uploads, six colors, both layouts, and the requested gallery order.')
