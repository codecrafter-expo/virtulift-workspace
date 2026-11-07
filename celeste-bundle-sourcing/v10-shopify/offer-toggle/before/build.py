"""Isolated V10 clone of the verified V7 Admin files; no Shopify writes."""
from pathlib import Path
import hashlib,json,re

ROOT=Path(__file__).resolve().parent
BEFORE,AFTER=ROOT/'before',ROOT/'after'
config=json.loads((ROOT/'config.json').read_text())
tier=config['fixed_tier']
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
        start=body.index('  mount(')
        end=body.index('  review(',start)
        body=body[:start]+'''  mount({root,section,setTier,applyColours,getColours}){
   if(root.dataset.v10Ready)return;root.dataset.v10Ready='1';
   const n=FIXED_TIER;
   if(window.CelesteV10Gallery)window.CelesteV10Gallery.mount(section);
   const presetUI=window.CelesteV10Presets?.mount({root,applyColours,getColours});
   setTier(n);
   root.querySelectorAll('[data-v10-group]').forEach((step,i)=>{
    const group=+step.dataset.v10Group;step.hidden=group>n;
    step.querySelector('.clx-pair__num').textContent=i+1;
    step.querySelector('.clx-pair__labtext').textContent=i%2?(n===1?'Free pair':`Free pair ${group}`):(n===1?'Colour':`Pair ${group}`);
   });
   root.querySelector('.clx-pair__offer b').textContent=`BUY ${n}, GET ${n} FREE`;
   root.querySelector('.clx-pair__prompt > span:last-child').textContent=n===1?'Choose a colour for each pair — your second pair is free.':`Choose a colour for each pair — ${n} pairs are free.`;
   presetUI?.update(n);
   requestAnimationFrame(()=>window.dispatchEvent(new Event('resize')));
  },
'''.replace('FIXED_TIER',str(tier))+body[end:]
        body=re.sub(r'^ const (proposedUnitValue|lock|shipping)=.*\n','',body,flags=re.M)
        assert 'data-v10-offers' not in body and 'data-v10-tiers' not in body
    elif name=='snippets/clx-v10-source-part-2.liquid':
        body=body.replace('var v10Count = 2;',f'var v10Count = {tier};')
    elif name=='templates/product.square-hero-v10.json':
        template=json.loads(body)
        main=template['sections']['clx_square_pdp_main']
        main['type']='clx-square-pdp-v10'
        main['settings']['product_selector']=config['handle']
        main['blocks']['clx_qty_break']['settings']['custom_liquid']='{% comment %}V10 uses a fixed bundle without the offer comparison section.{% endcomment %}'
        body=json.dumps(template,ensure_ascii=False,indent=2)
    elif name=='sections/clx-square-pdp-v10.liquid':
        body=body.replace('UltraSculpt V10 offers','UltraSculpt V10')
    save(name,body)

files={p.relative_to(AFTER).as_posix():{'bytes':p.stat().st_size,'md5':hashlib.md5(p.read_bytes()).hexdigest()} for p in AFTER.rglob('*') if p.is_file()}
assert all(v['bytes']<256*1024 for v in files.values())
(ROOT/'build-manifest.json').write_text(json.dumps({'fixed_tier':tier,'files':files},indent=2),encoding='utf-8')
print(json.dumps({'files':len(files),'tier':tier,'pairs':tier*2,'removed':['Bundle & Save header','offer comparison cards','Gifts Unlocked']}))
