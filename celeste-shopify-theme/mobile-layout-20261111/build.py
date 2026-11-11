"""Build a mobile-only review layer from the verified live theme snapshot."""
from pathlib import Path
import json, hashlib
ROOT = Path(__file__).resolve().parent
def read(path): return (ROOT/path).read_text(encoding='utf-8')
def write(path, text):
    dest = ROOT/'after'/path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text, encoding='utf-8', newline='\n')
def replace_once(text, old, new):
    assert text.count(old) == 1, (old[:100], text.count(old))
    return text.replace(old, new, 1)
layout=read('before/layout/theme.liquid')
condition="product.handle == 'ultrasculpt-high-rise-pocket-legging-packs'"
layout=replace_once(layout, '</head>', "{% if "+condition+" %}\n<script>document.documentElement.classList.add('cl-mobile-review');</script>\n{{ 'cl-mobile-review.css' | asset_url | stylesheet_tag }}\n<script src=\"{{ 'cl-mobile-review.js' | asset_url }}\" defer></script>\n{% endif %}\n</head>")
layout=replace_once(layout, '{{ content_for_layout }}', "{% if "+condition+" %}{% render 'cl-mobile-review' %}{% endif %}\n        {{ content_for_layout }}")
write('layout/theme.liquid',layout)
template=read('before/templates/product.tc-pack.json')
template=replace_once(template,"{% render 'clx-pack',", "{% render 'clx-pack-mobile-review',")
write('templates/product.tc-pack.json',template)
pack=read('before/snippets/clx-pack.liquid')
# Display preset contents without changing preset pricing or cart semantics. Editing
# a slot explicitly converts the preset to the existing custom-bundle state.
pack=replace_once(pack, '  var renderTiles = function () {', "  var mobileReview = function () { return document.documentElement.classList.contains('cl-mobile-review') && window.matchMedia('(max-width: 767px)').matches; };\n  var renderTiles = function () {")
pack=replace_once(pack,"    /* custom.pack_config's photo first", """    if (mobileReview()) {
      box.innerHTML = LIST.map(function(p, i) {
        var chosen = S.mode === 'preset' && S.preset === p.id;
        var name = i === 0 ? 'Signature Mix' : (p.colours.every(function(c){ return c === 'Black'; }) ? 'All Black' : [...new Set(p.colours)].slice(0,2).join(' + '));
        return '<button type="button" class="cl-review-preset" role="radio" aria-checked="' + chosen + '" data-pk-preset="' + esc(p.id) + '"><span class="cl-review-preset-dot" style="background:' + ((SW[p.colours[0]] || {}).bg || '#333') + '"></span>' + esc(name) + '</button>';
      }).join('') + '<button type="button" class="cl-review-preset" role="radio" aria-checked="' + (S.mode === 'bundle') + '" data-pk-byo>Custom Pack</button>';
      return;
    }
    /* custom.pack_config's photo first""")
pack=replace_once(pack,'      var it = S.sel[i];', "      var it = mobileReview() && S.mode === 'preset' ? currentItems()[i] : S.sel[i];")
pack=replace_once(pack,'        var src = imgFor(it.colour);', "        var src = mobileReview() && it.colour === 'Black' ? {{ 'clx-pack-us-black-front.jpg' | asset_url | json }} : imgFor(it.colour);")
pack=replace_once(pack,"Math.min(S.sel.length, n) + ' / ' + n", "Math.min(mobileReview() && S.mode === 'preset' ? currentItems().length : S.sel.length, n) + ' / ' + n")
pack=replace_once(pack,"$('[data-pk-bundle]').hidden = S.mode !== 'bundle';", "$('[data-pk-bundle]').hidden = mobileReview() ? single : S.mode !== 'bundle';")
pack=replace_once(pack,"if (S.mode === 'bundle') renderSlots();", "if (S.mode === 'bundle' || (mobileReview() && !single)) renderSlots();")
pack=replace_once(pack,"if (filled) { openSheet(", "if (filled) { if (mobileReview() && S.mode === 'preset') customizePreset(S.preset, true); openSheet(")
# Re-render the presentation on breakpoint changes without resetting selections.
pack=replace_once(pack,'  var setNativeDisabled = function (off)', "  window.matchMedia('(max-width: 767px)').addEventListener('change', function () { render(); });\n  var setNativeDisabled = function (off)")
write('snippets/clx-pack-mobile-review.liquid',pack)
for file in (ROOT/'src').rglob('*'):
    if file.is_file(): write(file.relative_to(ROOT/'src'),file.read_text(encoding='utf-8'))
manifest=[{'filename':p.relative_to(ROOT/'after').as_posix(),'md5':hashlib.md5(p.read_bytes()).hexdigest()} for p in (ROOT/'after').rglob('*') if p.is_file()]
(ROOT/'build-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print('Built',len(manifest),'draft files')
