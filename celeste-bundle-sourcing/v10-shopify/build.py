"""Isolated V10 clone of the verified V7 Admin files; no Shopify writes."""
from pathlib import Path
import hashlib,json,re

ROOT=Path(__file__).resolve().parent
BEFORE,AFTER=ROOT/'before',ROOT/'after'
config=json.loads((ROOT/'config.json').read_text())
tier=config['default_tier']
assert tier in (1,2,3)

def namespace(text):
    return text.replace('v7','v10').replace('V7','V10')

def save(name,text):
    out=AFTER/name
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(text,encoding='utf-8',newline='\n')

for source in BEFORE.rglob('*'):
    if not source.is_file():continue
    name=namespace(source.relative_to(BEFORE).as_posix())
    body=namespace(source.read_text(encoding='utf-8'))
    if name=='snippets/clx-v10-offers.liquid':
        # These three renders also supply gallery configuration and opening styles.
        # Remove the entire screenshot section, rather than hiding it with CSS.
        body="{% render 'clx-v10-palette', section: section %}\n{% render 'clx-v10-opening', section: section %}\n{% render 'clx-v10-portraits' %}\n"
    elif name=='assets/clx-v10-offers.js':
        body=(ROOT/'src/clx-v10-offers.js').read_text(encoding='utf-8').replace('__DEFAULT_TIER__',str(tier))
    elif name in ('assets/clx-v10-presets.js','assets/clx-v10-presets.css'):
        body=(ROOT/'src'/Path(name).name).read_text(encoding='utf-8')
    elif name=='snippets/clx-v10-source-part-2.liquid':
        body=body.replace('var v10Count = 2;',f'var v10Count = {tier};')
        gallery_urls='var urls = (colourMedia[colour] || []).slice(0, 8);'
        assert gallery_urls in body, 'Native pair gallery URL list missing'
        body=body.replace(gallery_urls, gallery_urls+'\n      if (window.CelesteV10PairGallery) urls = window.CelesteV10PairGallery.transformUrls(colour, urls);',1)
        gallery_end='    }\n\n    function wireStrip(role) {'
        assert gallery_end in body, 'Native pair gallery boundary missing'
        body=body.replace(gallery_end,'      if (window.CelesteV10PairGallery) window.CelesteV10PairGallery.mount(root, role);\n'+gallery_end,1)
    elif name=='templates/product.square-hero-v10.json':
        template=json.loads(body)
        main=template['sections']['clx_square_pdp_main']
        main['type']='clx-square-pdp-v10'
        main['settings']['product_selector']=config['handle']
        main['blocks']['clx_qty_break']['settings']['custom_liquid']='{% comment %}V10 uses a compact three-way offer toggle in the pair picker.{% endcomment %}'
        body=json.dumps(template,ensure_ascii=False,indent=2)
    elif name=='sections/clx-square-pdp-v10.liquid':
        body=body.replace('UltraSculpt V10 offers','UltraSculpt V10')
        body=body.replace("{{ 'clx-v10-offers.css' | asset_url | stylesheet_tag }}", "{{ 'clx-v10-offers.css' | asset_url | stylesheet_tag }}\n{{ 'clx-v10-offer-toggle.css' | asset_url | stylesheet_tag }}",1)
        body=body.replace("{{ 'clx-v10-presets.js' | asset_url | script_tag }}", "{{ 'clx-v10-pair-gallery.css' | asset_url | stylesheet_tag }}\n{{ 'clx-v10-pair-gallery.js' | asset_url | script_tag }}\n{{ 'clx-v10-presets.js' | asset_url | script_tag }}",1)
        old=re.search(r'  \{%- if sq_pair_offer != blank -%\}\n  <p class="clx-pair__offer">[\s\S]*?</p>\n  \{%- endif -%\}',body)
        assert old, 'Original green offer banner missing'
        body=body[:old.start()]+"  {% render 'clx-v10-offer-toggle', section: section %}"+body[old.end():]
        prompt=re.search(r'  \{%- if section.settings.sq_pair_prompt != blank -%\}\n  <p class="clx-pair__prompt">[\s\S]*?</p>\n  \{%- endif -%\}',body)
        assert prompt, 'Original colour instruction box missing'
        body=body[:prompt.start()]+body[prompt.end():]
        trust=re.search(r'  <ul class="clx-ship__trust">[\s\S]*?</ul>',body)
        assert trust, 'Original shipping reassurance bullets missing'
        trust_markup=trust.group(0).replace('class="clx-ship__trust"','class="clx-ship__trust v10-atc-trust"')
        body=body[:trust.start()]+body[trust.end():]
        cta=re.search(r'<button type="button" data-clx-atc[\s\S]*?</button>',body)
        assert cta, 'Original Add to Bag button missing'
        body=body[:cta.end()]+'\n'+trust_markup+body[cta.end():]

    save(name,body)

for name in ['clx-v10-offer-toggle.css','clx-v10-offer-toggle.liquid','clx-v10-pair-gallery.js','clx-v10-pair-gallery.css']:
    kind='snippets' if name.endswith('.liquid') else 'assets'
    save(kind+'/'+name,(ROOT/'src'/name).read_text(encoding='utf-8').replace('__DEFAULT_TIER__',str(tier)))

files={p.relative_to(AFTER).as_posix():{'bytes':p.stat().st_size,'md5':hashlib.md5(p.read_bytes()).hexdigest()} for p in AFTER.rglob('*') if p.is_file()}
assert all(v['bytes']<256*1024 for v in files.values())
(ROOT/'build-manifest.json').write_text(json.dumps({'default_tier':tier,'files':files},indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps({'files':len(files),'default_tier':tier,'available_tiers':[1,2,3],'removed':['Bundle & Save header','offer comparison cards','Gifts Unlocked']}))
