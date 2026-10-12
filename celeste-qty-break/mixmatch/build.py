"""Build isolated review files from the fetched live baseline. No network writes."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'theme'
def put(name, text):
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding='utf-8')

base = (ROOT/'baseline/snippets/clx-pack-working-copy.liquid').read_text(encoding='utf-8')
source = base[:base.index('<script>\n(function () {')]
source = source.replace('value="6" data-pk-tier', 'value="5" data-pk-tier')
source = source.replace('>6-Pack</pk-t>', '>Buy 3<br>Get 2 Free</pk-t>').replace('>3-Pack</pk-t>', '>Buy 2<br>Get 1 Free</pk-t>')
source = source.replace('>Best Deal</pk-t>', '>5 items</pk-t>')
source = source.replace('<small data-pk-save6></small>', '<small data-pk-save6>2 lowest-priced items free</small>')
source = source.replace('<small data-pk-save3></small>', '<small data-pk-save3>3 items · Recommended</small>')
source = source.replace('data-clx-pk\n', 'data-clx-pk data-mixmatch\n')
# No unverified FALLSALE claim or six-pack price in the new offer.
start = source.index('      {%- if pk_code != blank -%}')
end = source.index('      {%- endif -%}', start)+len('      {%- endif -%}')
source = source[:start] + '<div class="mm-note" data-mm-price-note role="status"></div>' + source[end:]
start = source.index('  <div class="clx-pk-sheet"')
end = source.index('  <script type="application/json"', start)
source = source[:start] + '''  <div class="clx-pk-sheet mm-sheet" data-pk-overlay data-open="false" role="dialog" aria-modal="true" aria-label="Choose an item for your bundle" aria-hidden="true" inert>
    <div class="clx-pk-sheet__panel">
      <div class="mm-sheet-head"><button type="button" data-mm-back hidden>← Back</button><strong data-mm-title>Choose your item</strong><button type="button" data-pk-close aria-label="Close product picker">×</button></div>
      <div class="clx-pk-sheet__body" data-mm-body></div>
      <div class="clx-pk-sheet__footer"><button type="button" class="clx-pk-sheet__confirm" data-pk-confirm hidden disabled>Add to Bundle</button></div>
    </div>
  </div>

''' + source[end:]
source = source.replace("render 'clx-pack-gallery'", "render 'clx-pack-mixmatch-gallery'")
source = source.replace("render 'clx-pack-options'", "render 'clx-pack-mixmatch-options'")

# --- isolation of the mix-and-match product (2026-10-12) -------------------------------------
# The widget decided "is this a pack product" from membership of the buy-2-get-1-free
# collection. That collection ALSO drives offer labels, so a product running "Buy 3, Get 2 Free"
# has to stay out of it - and was therefore invisible. Add an explicit opt-in instead. Unset for
# every existing caller, so us/sc are untouched.
_gate_old = """  for c in pk_p.collections
    if c.handle == 'buy-2-get-1-free'
      assign pk_eligible = true
      break
    endif
  endfor
"""
_gate_new = _gate_old + """  # pk_eligible_override: say so explicitly rather than inferring it from a collection that
  # also means something else. Unset for existing callers, so their behaviour is unchanged.
  if pk_eligible_override
    assign pk_eligible = true
  endif
"""
assert _gate_old in source, 'eligibility gate not found in baseline'
source = source.replace(_gate_old, _gate_new)

# The isolated product is a duplicate of the UltraSculpt pack, so it inherits the same default
# imagery until its own presets land in custom.pack_config.
_when_old = "{%- when 'ultrasculpt-everyday-legging-b2g1f-49-95', 'ultrasculpt™-high-rise-pocket-legging-packs-working-copy' -%}"
_when_new = "{%- when 'ultrasculpt-everyday-legging-b2g1f-49-95', 'ultrasculpt™-high-rise-pocket-legging-packs-working-copy', 'ultrasculpt-mix-and-match-bundle' -%}"
assert _when_old in source, 'defaults case not found in baseline'
source = source.replace(_when_old, _when_new)
catalog=json.loads((ROOT/'catalog.json').read_text())
cfg={'enabled':True,'currency':'USD','products':[{'handle':p['handle'],'category':['Leggings','Tops','Shorts'][i], 'title':['UltraSculpt™ High-Rise Pocket Legging',p['title'],p['title']][i]} for i,p in enumerate(catalog)]}
source += '<script type="application/json" data-mm-config>'+json.dumps(cfg,ensure_ascii=False)+'</script>\n'
source += '<script type="application/json" data-mm-matrix>{{ pk_p.metafields.custom.pdp_variant_matrix.value | json }}</script>\n'
source += '''<script>
(() => {
 const sid={{ pk_sid | json }};
 window.addEventListener('click',e=>{
   if(e.target.closest?.('#pp-sticky-atc-btn-'+CSS.escape(sid)+',#pdp-add-to-bag-'+CSS.escape(sid))){
     e.preventDefault();e.stopImmediatePropagation();window.clxMixmatchAdd?.[sid]?.();
   }
 },true);
 window.addEventListener('submit',e=>{
   if(e.target.id==='pdp-product-form-'+sid){e.preventDefault();e.stopImmediatePropagation();window.clxMixmatchAdd?.[sid]?.();}
 },true);
})();
</script>\n'''
source += "{{ 'clx-pack-mixmatch.css' | asset_url | stylesheet_tag }}\n<script src=\"{{ 'clx-pack-mixmatch.js' | asset_url }}\" defer></script>\n{%- endif -%}\n"
put('snippets/clx-pack-mixmatch.liquid',source)
template=(ROOT/'baseline/templates/product.tc-pack-working-copy.json').read_text(encoding='utf-8')
template=template.replace("render 'clx-pack-working-copy'", "render 'clx-pack-mixmatch'").replace('pk_default_tier: 6','pk_default_tier: 3')
put('templates/product.tc-pack-mixmatch.json',template)
# Existing product assignment stays unchanged. Alias is isolated to review theme.
put('templates/product.tc-pack-working-copy.json',template)
# The isolated product's OWN template. Everything this build changes lands here, so the original
# product and templates/product.tc-pack.json stay a working rollback (see tools/isolation_guard.py).
mm = template.replace(
    "pk_handles: 'ultrasculpt™-high-rise-pocket-legging-packs-working-copy'",
    "pk_handles: 'ultrasculpt-mix-and-match-bundle', pk_eligible_override: true")
assert "ultrasculpt™-high-rise-pocket-legging-packs-working-copy" not in mm, 'stale handle left in mm-bundle'
put('templates/product.mm-bundle.json', mm)
put('templates/product.mm-variant.liquid', '''{%- layout none -%}
{"product_id":{{ product.id | json }},"variant":{{ product.selected_or_first_available_variant | json }}}
''')
gallery=(ROOT/'baseline/snippets/clx-pack-gallery.liquid').read_text(encoding='utf-8')
needle='    var L = null;'
gallery=gallery.replace(needle,'''    if (d.mixmatch && d.items && d.items.length) {
      var images = d.items.map(function(it, i) { return synth('mm-' + i + '-' + it.id, it.image, '', it.title, 'photo'); });
      paint(images, !!fromResize); return;
    }
''' + needle)
# The old early render uses six-legging pack assets; wait for real selections.
gallery=re.sub(r'  \(function early \(\) \{.*?\n  \}\(\)\);', '', gallery, flags=re.S)
put('snippets/clx-pack-mixmatch-gallery.liquid',gallery)
options=(ROOT/'baseline/snippets/clx-pack-options.liquid').read_text(encoding='utf-8')
options=options.replace("var OFFER = 'Bundle & Save'", "var OFFER = 'Buy 2, Get 1 Free · Buy 3, Get 2 Free'")
options=options.replace("if (OLD.test(el.textContent || ''))", "if (el.textContent !== OFFER && OLD.test(el.textContent || ''))")
put('snippets/clx-pack-mixmatch-options.liquid',options)
layout=(ROOT/'baseline/layout/theme.liquid').read_text(encoding='utf-8')
layout=layout.replace('</body>', "{% if request.page_type == 'cart' %}<script src=\"{{ 'clx-pack-mixmatch-cart.js' | asset_url }}\" defer></script>{% endif %}\n</body>")
put('layout/theme.liquid',layout)
# The bundle controller owns success navigation and rollback; the inherited
# fetch observer must not race it to the cart before the response is processed.
drawer=(ROOT/'baseline/assets/hl-drawer.js').read_text(encoding='utf-8')
drawer=drawer.replace('if (ADD.test(target)) {','if (ADD.test(target) && !(init && init.clxManagedCart)) {')
put('assets/hl-drawer.js',drawer)
# Preserve the existing native-control/sticky-bar geometry, extracted unchanged.
start=base.index('    var css = document.createElement(\'style\');',base.index('/* hide the theme'))
end=base.index('    /* TC shows its sticky bar',start)
put('assets/clx-pack-mixmatch-native.js',base[start:end])
# A separately reviewable successor of the current Function. Nothing is deployed.
checkout=ROOT/'checkout'
current=ROOT.parents[0]/'../celeste-checkout-functions/extensions/celeste-b2g1f-per-product/src'
original=(current/'cart_lines_discounts_generate_run.js').read_text(encoding='utf-8')
(checkout/'original.mjs').write_text(original,encoding='utf-8')
query=(current/'cart_lines_discounts_generate_run.graphql').read_text(encoding='utf-8')
query=query.replace('      id\n      quantity','      id\n      bundle: attribute(key: "_clx_mixmatch") { value }\n      quantity')
(checkout/'input.graphql').write_text(query,encoding='utf-8')
print('Built isolated snippet, gallery, and templates')

