"""Convert the reviewed map to a disabled staged UI config; no remote calls."""
from pathlib import Path
import json
from decimal import Decimal

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
data=json.loads((ROOT/'mapping.json').read_text(encoding='utf-8-sig'))
palette={'Black':'#080808','Hot Fudge':'#3e2723','Volcanic Ash':'#5b5d5b','Carbon':'#243640','Evening Red':'#8e2033','Grass Grey Green':'#707c64'}
source={p['id']:p for p in data['sourcePresets']}
cart_images=json.loads((ROOT/'live-cart-reference/cart-images.json').read_text(encoding='utf-8'))
products={}
for count in (2,4,6):
    product=json.loads((ROOT/f'shopify/created-{count}-pack.json').read_text(encoding='utf-8'))['product']
    products[count]=product
presets=[]
for p in data['sourcePresets']:
    aliases=p['candidateStoreColorAliases']
    presets.append({'id':p['id'],'tier':p['pairs']//2,'label':p['currentV10Label'],
        'supplierColours':p['supplierComposition'],'storeColours':p['supplierComposition'],
        'imageColours':aliases,'hexes':[palette[c] for c in aliases],
        'sizeOrder':[c['supplierSize'] for c in p['children']], 'lengthSelectable':False,
        **({'notice':'This colour pack currently has an extended delivery window.'} if p['id']=='four-4' else {})})
rows=[]
for r in data['rows']:
    p=source[r['PresetID']]
    rows.append({'presetId':r['PresetID'],'label':r['Bundle'],'tier':r['PackGarments']//2,
        'garments':r['PackGarments'],'storeColours':p['supplierComposition'],'mappedToAutoDS':False,
        'presentation':{'v':1,'size':r['SupplierSize'],'length':'Regular' if r['PackGarments']==2 else '',
            'pairs':[{'colour':colour,'image':cart_images[alias]['src'],'imageColour':alias}
                for colour,alias in zip(p['supplierComposition'],p['candidateStoreColorAliases'])]},
        'supplier':{'name':'Amazon US','region':'US','size':r['SupplierSize'],
            'length':'Regular' if r['PackGarments']==2 else 'Supplier standard length; no length choice',
            'quantity':1,'childAsin':r['BuyID'],'childVerified':r['CatalogVerified']},
        'shopify':{'productId':str(r['ShopifyProductID']),'variantId':str(r['ShopifyVariantID']),
            'handle':products[r['PackGarments']]['handle'],'sku':r['SKU'],'available':False,
            'ordinaryPack':True,'discountIsolationVerified':False,'currency':'USD',
            'priceCents':int(Decimal(r['SalePriceUSD'])*100)}})
config={'catalog':{'schemaVersion':1,'enabled':False,'rows':rows},'ui':{
    'defaultPresetByTier':{'1':'two-2','2':'four-1','3':'six-1'},'presets':presets}}
path=HERE/'config.disabled.json';path.write_text(json.dumps(config,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(json.dumps({'config':str(path),'presets':len(presets),'routes':len(rows),'enabled':False}))
