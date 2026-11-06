"""Normalize observed supplier combinations into existing Shopify colour families.

This is UI configuration, never an inventory or exact-product fulfillment mapping.
"""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
two=json.loads((ROOT/'research/two-and-singles.json').read_text(encoding='utf-8'))
multi=json.loads((ROOT/'research/four-and-six.json').read_text(encoding='utf-8'))
mapping={'Black':'Black','Navy':'Carbon','Grey':'Volcanic Ash','Gray':'Volcanic Ash','Armgreen':'Grass Grey Green','Army Green':'Grass Grey Green','Brown':'Hot Fudge','Wine':'Evening Red','Burgundy':'Evening Red'}
colors=[{'name':name,'hex':hexval} for name,hexval in [('Black','#080808'),('Hot Fudge','#3e2723'),('Volcanic Ash','#5b5d5b'),('Carbon','#243640'),('Evening Red','#8e2033'),('Grass Grey Green','#707c64')]]
presets=[]
for label,name in [('Black/Navy','Everyday Duo'),('Black','All Black'),('Black/Grey','Soft Neutrals'),('Black/Armgreen','Earth Tones')]:
    source=next(x for x in two['two_pack']['options'] if x['supplier_label']==label)
    composition=['Black','Black'] if label=='Black' else label.split('/')
    presets.append({'id':'two-'+str(len(presets)+1),'label':name,'colors':[mapping[x] for x in composition],'supplierLabel':label,'source':source['children'][0]['url']})
tiers={'1':presets}
for n,key,order in [(2,'four',[1,0,2,3]),(3,'six',[3,0,1,2])]:
    rows=multi['suppliers'][key]['recommendedPresets'] if 'suppliers' in multi else multi[key]['recommendedPresets']
    tiers[str(n)]=[{'id':p['id'],'label':p['suggestedDisplayName'],'colors':[mapping[x] for x in p['supplierCompositionInLabelOrder']],'supplierLabel':p['supplierColourLabel'],'source':p['sourceUrl']} for p in [rows[i] for i in order]]
config={'version':1,'status':'design-preview-only','mappingNote':'Observed pack compositions mapped to existing Shopify colour families. Exact shade, construction and fit equivalence are not verified. Do not use as fulfillment routing.','colors':colors,'tiers':tiers,'tileImages':{'Black':'https://cdn.shopify.com/s/files/1/0670/5181/4963/files/clx-v8-black-walking-reference.png?v=1793964678'}}
for n,ps in tiers.items():
    assert len(ps)==4
    assert all(len(p['colors'])==int(n)*2 for p in ps)
(ROOT/'presets.json').write_text(json.dumps(config,indent=2),encoding='utf-8')
print('Created 12 presets from observed supplier combinations, mapped as colour families only.')
