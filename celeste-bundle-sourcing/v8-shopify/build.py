"""Build isolated V8 files from a frozen V7 snapshot; never changes Shopify."""
from pathlib import Path
import hashlib, json, sys

ROOT = Path(__file__).resolve().parent
BEFORE, AFTER = ROOT/'before', ROOT/'after'

def save(name, text):
    p=AFTER/name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding='utf-8', newline='\n')

def once(text, old, new):
    assert text.count(old)==1, (old[:90], text.count(old))
    return text.replace(old,new,1)

for p in BEFORE.rglob('*'):
    if not p.is_file() or p.suffix=='.png': continue
    name=p.relative_to(BEFORE).as_posix().replace('v7','v8')
    body=p.read_text(encoding='utf-8').replace('v7','v8').replace('V7','V8')
    save(name,body)

for p in (ROOT/'src').iterdir():
    if not p.is_file():continue
    save(('snippets/' if p.suffix=='.liquid' else 'assets/')+p.name,p.read_text(encoding='utf-8'))

# Reuse the same immutable transparent image; only V8 text files are written.
p=AFTER/'snippets/clx-v8-offers.liquid'
s=p.read_text(encoding='utf-8').replace('clx-v8-leggings-cutout.png','clx-v7-leggings-cutout.png')
config=json.loads((ROOT/'presets.json').read_text(encoding='utf-8'))
s+='\n<script type="application/json" data-v8-packs-config>'+json.dumps(config,ensure_ascii=False).replace('</','<\\/')+'</script>\n'
save(p.relative_to(AFTER),s)

p=AFTER/'sections/clx-square-pdp-v8.liquid';s=p.read_text(encoding='utf-8')
s=once(s,"{{ 'clx-v8-offers.js' | asset_url | script_tag }}","{{ 'clx-v8-offers.js' | asset_url | script_tag }}\n{{ 'clx-v8-packs.css' | asset_url | stylesheet_tag }}\n{{ 'clx-v8-packs.js' | asset_url | script_tag }}")
save(p.relative_to(AFTER),s)

p=AFTER/'snippets/clx-v8-source-part-2.liquid';s=p.read_text(encoding='utf-8')
s=once(s,'[6495,11995,16995]','[6495,11495,15995]')
s=once(s,'var amount = [6495,11495,15995][v8Count-1];','var amount = window.CelesteV8.pricing(v8Count,section.__v8Packs?section.__v8Packs.getState().membershipSelected:false).subtotal;')
s=once(s,"document.addEventListener('clx:shipping', priceOnButton);","document.addEventListener('clx:shipping', priceOnButton);\n    section.addEventListener('v8:membership-change',priceOnButton);")
s=once(s,'if(window.CelesteV8)window.CelesteV8.review(section, v8Roles.slice(0,v8Count*2).map(function(role){return {role:role,colour:state[role],variant:findVariant(state[role])};}), v8Count);', '''var picker=section.__v8Packs;
      if(picker&&!picker.validate())return true;
      var pairs=picker?picker.selections():v8Roles.slice(0,v8Count*2).map(function(role){return {role:role,colour:state[role],variant:findVariant(state[role])};});
      if(window.CelesteV8)window.CelesteV8.review(section,pairs,v8Count);''')
s=once(s,'mount({root:root,section:section,setTier:', 'mount({root:root,section:section,choose:choose,getColour:function(role){return state[role];},variants:variants,setTier:')
save(p.relative_to(AFTER),s)

template=json.loads((AFTER/'templates/product.square-hero-v8.json').read_text(encoding='utf-8'))
original=json.loads((BEFORE/'templates/product.square-hero-v7.json').read_text(encoding='utf-8'))
assert template['order']==original['order']
for key in original['sections']:
    if key!='clx_square_pdp_main':assert template['sections'][key]==original['sections'][key]
assert template['sections']['clx_square_pdp_main']['settings']['product_selector'].endswith('v8-0')
sys.path.insert(0,str(ROOT.parent/'pdp-details-refresh'))
from transform import apply_refresh
apply_refresh(AFTER,'v8')
manifest={p.relative_to(AFTER).as_posix():{'md5':hashlib.md5(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in AFTER.rglob('*') if p.is_file()}
assert all('v8' in name for name in manifest)
(ROOT/'build-manifest.json').write_text(json.dumps({'files':manifest,'theme_id':147038044211,'product_id':8056644894771,'base_product_id':8055876124723},indent=2),encoding='utf-8')
print(f'Built {len(manifest)} V8-only files. Scoped details, services and cross-sell spacing; original section order preserved.')
