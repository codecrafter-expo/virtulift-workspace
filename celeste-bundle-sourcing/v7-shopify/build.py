"""Derive V7 from the current Admin V3 snapshot. Never writes to Shopify."""
from pathlib import Path
import copy, hashlib, json, re, shutil, sys

ROOT = Path(__file__).resolve().parent
BEFORE, AFTER = ROOT / 'before', ROOT / 'after'
def save(name, body):
    p = AFTER / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(body, encoding='utf-8', newline='\n')
def once(s, old, new):
    assert s.count(old) == 1, (old[:100], s.count(old))
    return s.replace(old, new, 1)

source = (BEFORE / 'sections/clx-square-pdp.liquid').read_text(encoding='utf-8')
s = source
s = once(s, "{% render 'celeste-pdp-new-styles', section: section %}", "{% render 'celeste-pdp-new-styles', section: section %}\n{{ 'clx-v7-offers.css' | asset_url | stylesheet_tag }}\n{{ 'clx-v7-presets.css' | asset_url | stylesheet_tag }}\n{{ 'clx-v7-gallery.js' | asset_url | script_tag }}\n{{ 'clx-v7-presets.js' | asset_url | script_tag }}\n{{ 'clx-v7-offers.js' | asset_url | script_tag }}")
# The exact two V3 pair cards are repeated; original media and swatch rendering survive.
start = s.index('  <div class="clx-pair__step">')
end = s.index('\n</div>\n{%- endcapture -%}', start)
two = s[start:end]
copies = ''
for group in range(1, 4):
    part = two
    for role in ('paid', 'free'):
        newrole = role if group == 1 else role + str(group)
        part = part.replace('"' + role + '"', '"' + newrole + '"').replace("'" + role + "'", "'" + newrole + "'")
    part = part.replace('<div class="clx-pair__step', '<div data-v7-group="' + str(group) + '" class="clx-pair__step')
    copies += part
s = s[:start] + copies + s[end:]
s = once(s, '{%- capture sq_pair_html -%}', "{%- capture sq_pair_html -%}\n{% render 'clx-v7-offers', section: section %}")
s = once(s, 'var state = {paid: null, free: null};', "var state = {paid:null,free:null,paid2:null,free2:null,paid3:null,free3:null};\n    var v7Count = 2;\n    var v7Roles = ['paid','free','paid2','free2','paid3','free3'];")
s = once(s, "    paint('free', startColour);", "    paint('free', startColour);\n    v7Roles.slice(2).forEach(function(role){paint(role,startColour);});")
s = s.replace("['paid', 'free'].forEach", 'v7Roles.forEach')
# Signal manual colour changes without replacing the original pair/gallery logic.
s = once(s, "    }\n\n    function choose(role, colour) {", "      root.dispatchEvent(new CustomEvent('clx:pair-change',{detail:{role:role,colour:colour}}));\n    }\n\n    function choose(role, colour) {")
# Preserve the page's own variant/gallery, size/length, delivery, size-chart code.
start = s.index('    function priceOnButton() {')
end = s.index('\n    priceOnButton();', start)
s = s[:start] + '''    function priceOnButton() {
      var btn = section.querySelector('[data-clx-atc]');
      if (!btn) return;
      var amount = [6495,11495,15995][v7Count-1];
      var expected='<span class="v7-atc-label">Add To Cart</span><span class="clx-atc-price"><del aria-label="Bundle value">'+money(6495*v7Count*2)+'</del><b>'+money(amount)+'</b></span><span class="v7-atc-arrow" aria-hidden="true">&rarr;</span>';
      if(btn.innerHTML!==expected)btn.innerHTML=expected;
    }
''' + s[end:]
start = s.index('    function addBothPairs(e) {')
end = s.index('\n    /* The button carries data-clx-atc', start)
s = s[:start] + '''    function addBothPairs(e) {
      if(e){e.preventDefault();e.stopImmediatePropagation();}
      if(window.CelesteV7)window.CelesteV7.review(section, v7Roles.slice(0,v7Count*2).map(function(role){return {role:role,colour:state[role],variant:findVariant(state[role])};}), v7Count);
      return true;
    }
''' + s[end:]
# Install after the source's variant state exists. Pricing is an explicit draft gate.
needle = '    // the variants are parsed by now, so the button can carry its price\n    priceOnButton();'
s = once(s, needle, needle + '''
    if(window.CelesteV7) window.CelesteV7.mount({root:root,section:section,
      setTier:function(n){v7Count=n;priceOnButton();},
      getColours:function(){return v7Roles.slice(0,v7Count*2).map(function(role){return state[role];});},
      applyColours:function(colours){
        if(!Array.isArray(colours)||colours.length!==v7Count*2)return;
        colours.forEach(function(colour,i){choose(v7Roles[i],colour);});
      }
    });
    section.addEventListener('submit',function(e){
      if(e.target.matches('form[action*="/cart/add"]')){e.preventDefault();e.stopImmediatePropagation();addBothPairs(e);}
    },true);
''')
# The source has a stale expanded matrix referencing another product. On V7 the
# complete 96-variant ProductJson is authoritative; never inject foreign IDs.
start = s.index('{%- if selected_product.metafields.custom.pdp_variant_matrix != blank -%}')
end = s.index('{%- endif -%}', start) + len('{%- endif -%}')
s = s[:start] + '{% comment %}V7 uses only its own complete ProductJson variants.{% endcomment %}' + s[end:]
s = once(s, 'if (head) head.textContent = longDate(addBusinessDays(now, days[chosen]));', "if (head) head.textContent = addBusinessDays(now, days[chosen]).toLocaleDateString('en-US',{weekday:'short',month:'short',day:'numeric'});")
schema = re.search(r'{% schema %}([\s\S]*?){% endschema %}', s)
data = json.loads(schema[1]);data['name']='UltraSculpt V7 offers';data['class']+=' clx-v7'
data['presets']=[{'name':'UltraSculpt V7 offers'}]
s = s[:schema.start(1)] + json.dumps(data,ensure_ascii=False) + s[schema.end(1):]
# The live grandfathered section is 334 KB. New files have a 256 KB limit.
# Include retains the exact Liquid scope and output; only new V7 files use it.
chunks = list(re.finditer(r'<(script|style)\b[^>]*>[\s\S]*?</\1>', s))
for i, chunk in reversed(list(enumerate(chunks))):
    if len(chunk[0]) < 1500: continue
    name = 'clx-v7-source-part-' + str(i)
    save('snippets/' + name + '.liquid', chunk[0])
    s = s[:chunk.start()] + "{% include '" + name + "' %}" + s[chunk.end():]
assert len(s.encode('utf-8')) < 256 * 1024, len(s.encode('utf-8'))
save('sections/clx-square-pdp-v7.liquid', s)

t = json.loads(re.sub(r'/\*[\s\S]*?\*/', '', (BEFORE/'templates/product.square-hero-v3.json').read_text(encoding='utf-8')))
original = copy.deepcopy(t)
main = t['sections']['clx_square_pdp_main'];main['type']='clx-square-pdp-v7'
main['settings']['product_selector']='ultrasculpt-high-waisted-tummy-control-leggings-v7-0'
# User-requested colour revision is confined to this pre-cross-sell main section.
# Keep actual garment/swatches, neutral text, section ordering and layout intact.
def recolour_main(value):
    if isinstance(value,dict):return {k:recolour_main(v) for k,v in value.items()}
    if isinstance(value,list):return [recolour_main(v) for v in value]
    if isinstance(value,str):return value.replace('#244317','#095946').replace('#1d3b14','#095946')
    return value
main['settings']=recolour_main(main['settings'])
main['settings']['sq_ship_eta_prefix']='Order today for delivery by'
main['blocks']=recolour_main(main['blocks'])
# Latest owner request: a concise opening and two-column benefit list for V7.
main['settings'].update(sq_title_override='UltraSculpt™ Leggings',sq_title_accent='',sq_title_one_line=False,sq_eyebrow='UltraSculpt',sq_subhead='Smoothing support. Everyday comfort.',sq_promise='',sq_body='A soft, high-rise fit that moves with you.',sq_body_words=0,sq_ben_cols='2')
for key,text in [('sq_benefit_shape','Smoothing waist'),('sq_benefit_squat','Stays put'),('sq_benefit_pockets','Phone pockets'),('sq_benefit_fit','True to size')]:
    main['blocks'][key]['settings'].update(text=text,detail='',proof='')
# Only inherited alternate purchase routes/old quantity offers are disabled.
main['settings'].update(use_sticky_atc=False,use_sticky_atc_on_mobile=False,enable_dynamic_checkout=False,sq_installments='')
main['blocks']['clx_dynamic_checkout']['settings']['show_dynamic_checkout']=False
main['blocks']['buy_buttons_pDnqib']['settings'].update(show_atc_button=False,show_dynamic_checkout=False)
main['blocks']['clx_qty_break']['settings']['custom_liquid']='{% comment %}Replaced by isolated V7 offer selector above the pair cards.{% endcomment %}'
save('templates/product.square-hero-v7.json', json.dumps(t,ensure_ascii=False,indent=2))
assert original['order']==t['order']
for key in original['sections']:
    if key!='clx_square_pdp_main':assert original['sections'][key]==t['sections'][key],key
for file in (ROOT/'src').iterdir():
    kind = 'snippets' if file.suffix=='.liquid' else 'assets'
    body=file.read_text(encoding='utf-8')
    if file.name=='clx-v7-presets.js':
        preset_data=json.loads((ROOT/'preset-addition/presets.json').read_text(encoding='utf-8'))
        body=once(body,'__CLX_V7_PRESETS__',json.dumps(preset_data,ensure_ascii=False,separators=(',',':')))
    if file.name=='clx-v7-offers.liquid':
        body=once(body,"{% render 'clx-v7-palette', section: section %}","{% render 'clx-v7-palette', section: section %}\n{% render 'clx-v7-opening', section: section %}")
    save(kind+'/'+file.name,body)
(AFTER/'assets').mkdir(parents=True,exist_ok=True)
shutil.copyfile(ROOT.parent/'offer-v3-bundles/assets/leggings-model-cutout.png',AFTER/'assets/clx-v7-leggings-cutout.png')
sys.path.insert(0,str(ROOT.parent/'pdp-details-refresh'))
from transform import apply_refresh
apply_refresh(AFTER,'v7')
manifest={p.relative_to(AFTER).as_posix():{'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in AFTER.rglob('*') if p.is_file()}
(ROOT/'build-manifest.json').write_text(json.dumps({'files':manifest,'preserved_sections':list(k for k in t['sections'] if k not in ['clx_square_pdp_main','blocks_PamEi8','pdp_cross_sell_tabs_aKQrP3']),'approved_details_sections':['blocks_PamEi8','pdp_cross_sell_tabs_aKQrP3'],'preserved_order':t['order']},indent=2),encoding='utf-8')
print('Built V7: scoped details accordion, service copy and cross-sell spacing; section order and draft checkout gate preserved.')
