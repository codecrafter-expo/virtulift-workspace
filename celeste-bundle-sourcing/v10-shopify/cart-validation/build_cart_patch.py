"""Minimal V10-only branch; retain shared cart behavior for every other product."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent
source = (ROOT / 'before/sb-cart.js').read_text(encoding='utf-8')
needle = "    var under = '';\n    if (r.free) {"
assert source.count(needle) == 1
replacement = '''    var under = '';
    // V10 offers are indivisible 2/4/6-pair sets, priced by Shopify's Function.
    // Retain the legacy renderer unchanged for all other product IDs.
    var v10 = String(it.product_id) === '8057659490355' &&
      prop(it, '_clx_v10_bundle') === r.set && r.set &&
      /^[123]$/.test(prop(it, '_clx_v10_tier'));
    if (v10) {
      var tier = prop(it, '_clx_v10_tier');
      under = '<div class="sb-line__meta">' +
        '<span class="sb-line__pair">Buy ' + esc(tier) + ', Get ' + esc(tier) + ' FREE</span>' +
        '<button type="button" class="sb-line__rm" data-sb-remove-set="' + esc(r.set) + '">Remove bundle</button>' +
        '</div>';
    } else if (r.free) {'''
output = source.replace(needle, replacement)
(ROOT / 'after').mkdir(exist_ok=True)
(ROOT / 'after/sb-cart.js').write_text(output, encoding='utf-8', newline='\n')
manifest = {'asset': 'assets/sb-cart.js', 'scope': 'V10 product 8057659490355 only',
            'before_sha256': hashlib.sha256(source.encode()).hexdigest(),
            'after_sha256': hashlib.sha256(output.encode()).hexdigest(),
            'behavior': 'Each V10 row removes its whole bundle; other cart rows unchanged.'}
(ROOT / 'shared-cart-patch.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps(manifest))
