"""Patch current live cart renderer into staging; never writes any remote theme."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent/'live-cart-reference/admin-assets/sb-cart.js'
DEST = ROOT/'build/assets/sb-cart.js'

def once(text, old, new, label):
    assert text.count(old) == 1, f'{label}: found {text.count(old)} source hooks'
    return text.replace(old, new, 1)

def main():
    source = SOURCE.read_text(encoding='utf-8-sig')
    adapter = (ROOT/'pack-view.mjs').read_text(encoding='utf-8').replace('export const ', 'const ').replace('export function ', 'function ')
    body = once(source, '  function paint() {', adapter+'\n\n  function paint() {', 'embed presentation adapter')
    body = once(body, 'var rows = ordered((cart.items || []).map(read));',
        'var rows = ordered((cart.items || []).flatMap(function(item){ return packVisualRows(item, read); }));', 'visual rows')
    body = once(body, "el.title.textContent = (S.title || 'Your bag') + ' (' + (cart.item_count || 0) + ')';",
        "el.title.textContent = (S.title || 'Your bag') + ' (' + packVisualCount(rows) + ')';", 'physical garment count')
    old = "    var v10 = String(it.product_id) === '8057659490355' &&\n      prop(it, '_clx_v10_bundle') === r.set && r.set &&\n      /^[123]$/.test(prop(it, '_clx_v10_tier'));"
    new = "    var v10 = r.packView || (String(it.product_id) === '8057659490355' &&\n      prop(it, '_clx_v10_bundle') === r.set && r.set &&\n      /^[123]$/.test(prop(it, '_clx_v10_tier')));"
    body = once(body, old, new, 'pack visual branch')
    body = once(body, "      var tier = prop(it, '_clx_v10_tier');",
        "      var tier = r.packView ? String(r.packTier) : prop(it, '_clx_v10_tier');", 'visual offer tier')
    old = "        '<button type=\"button\" class=\"sb-line__rm\" data-sb-remove-set=\"' + esc(r.set) + '\">Remove bundle</button>' +"
    new = "        '<button type=\"button\" class=\"sb-line__rm\" ' + (r.packView ? 'data-sb-remove=\"' + esc(r.packKey) : 'data-sb-remove-set=\"' + esc(r.set)) + '\">Remove bundle</button>' +"
    body = once(body, old, new, 'remove actual parent pack key')
    body = once(body, '    var pool = UP.variants;',
        '    if (lead.packView && lead.upsellColour) want.color = lead.upsellColour;\n    var pool = UP.variants;', 'existing photo alias for colour-matched upsell')
    body = once(body, "var ours = c.items.some(function (i) { return prop(i, '_sb_set'); });",
        "var ours = c.items.some(function (i) { return prop(i, '_sb_set') || (PACK_PRODUCTS[String(i.product_id)] && prop(i, '_clx_pack_attempt')); });", 'existing rider protection for pack lines')
    DEST.parent.mkdir(parents=True, exist_ok=True)
    DEST.write_text(body, encoding='utf-8', newline='\n')
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    manifest = {'stagedOnly': True, 'source': str(SOURCE), 'sourceSha256': digest(SOURCE),
        'files': {'assets/sb-cart.js': {'sha256': digest(DEST), 'bytes': DEST.stat().st_size}},
        'css': 'Keep current live assets/sb-cart.css unchanged',
        'noRemoteWrites': True, 'shopifyCartItemsExpanded': False}
    (ROOT/'build/manifest.json').write_text(json.dumps(manifest, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({'files': 1, 'stagedOnly': True, 'sourceSha256': manifest['sourceSha256']}))

if __name__ == '__main__':
    main()
