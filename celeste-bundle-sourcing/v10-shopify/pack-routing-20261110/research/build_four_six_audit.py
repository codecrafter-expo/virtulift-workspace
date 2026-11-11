from pathlib import Path
from datetime import datetime, timezone
import json,re,hashlib

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
prior=json.loads((ROOT/'v7-shopify/preset-addition/research/four-and-six.json').read_text(encoding='utf-8'))
records=json.loads((HERE/'four-six-current-evidence.json').read_text(encoding='utf-8'))
display={'four-1':'All Black','four-2':'Everyday','four-3':'Cool Mix','four-4':'Rich Mix',
         'six-1':'All Black','six-2':'Dark Mix','six-3':'Core Mix','six-4':'All Colours'}
audit={'asOf':'2026-11-10','mode':'Read-only public Amazon browser inspection; no supplier, Shopify, AutoDS or cart writes',
       'webToolAttempt':'Amazon web open cache misses; fresh Edge Playwright rendered catalog succeeded for all eight presets',
       'evidenceFile':'four-six-current-evidence.json','verifiedPresetCount':0,'verifiedCatalogChildren':0,
       'orderingRule':'One pack SKU line, Shopify quantity 1, mapped to one size-specific supplier child, AutoDS buy quantity 1',
       'stockLimit':'Selected example children inspected; remaining children verified in current variation catalog only. Price/stock/delivery must be rechecked for actual destination and size.',
       'compatibility':'Supplier composition/size labels are verified. Exact garment, shade and size-chart equivalence to Celeste imagery/SINOPHANT is not established.',
       'presets':[]}
for r in records:
    s=prior['suppliers'][r['supplier']]
    p=next(p for p in s['recommendedPresets'] if p['id']==r['presetId'])
    d=r.get('dimensionValuesDisplayData') or {}
    children=[]
    for size,asin in p['childAsinBySupplierSize'].items():
        values=d.get(asin,[])
        assert len(values)==2 and size in values and p['supplierColourLabel'] in values,(p['id'],size,asin,values)
        children.append({'supplierSize':size,'asin':asin,'url':f'https://www.amazon.com/dp/{asin}?th=1&psc=1',
                         'packQuantity':s['quantity'],'buyQuantity':1,'verifiedCurrentCatalog':True,
                         'individuallyOpened':asin==r.get('selectedAsin'),'stockForCustomerAddressVerified':False})
    body=r.get('bodyText','')
    j=body.find('Product details'); j=body.find('Join Prime',j)
    buy=body[j:j+1600] if j>=0 else ''
    price=re.search(r'Join Prime\n\$(\d+\.\d+)',buy)
    lines=buy.splitlines()
    shipping=[x for x in lines if x.startswith(('FREE delivery','Or Prime members','Or fastest delivery'))]
    snapshot={'selectedChild':r.get('selectedAsin'),'selectedPriceUSD':price.group(1) if price else None,
              'priceScope':'Selected example size only; not landed cost or all sizes',
              'destinationContext':'The Bronx 10462','stockText':'In Stock' if 'In Stock' in buy else 'No explicit In Stock label captured',
              'deliveryText':shipping,'addToCartButtonObserved':'Add to cart' in buy,
              'checkedAtUtc':r['checkedAtUtc']}
    if not body and r.get('selectedPurchaseSnapshot'): snapshot=r['selectedPurchaseSnapshot']
    item={'id':p['id'],'currentV10Label':display[p['id']],'priorFullLabel':p['suggestedDisplayName'],
          'brand':s['brand'],'pairs':s['quantity'],'supplierColorLabel':p['supplierColourLabel'],
          'supplierComposition':p['supplierCompositionInLabelOrder'],
          'candidateStoreColorAliases':p['candidateShopifyColourFamiliesInSameOrder'],
          'sourceUrl':p['sourceUrl'],'pageTitle':r.get('title'),'checkedAtUtc':r['checkedAtUtc'],
          'supplierSizes':r.get('variationValues',{}).get('size_name',[]),
          'noSelectableLengthDimension':set(r.get('variationValues',{}))=={'size_name','color_name'},
          'lengthLimit':'No supplier 7/8 or Full Length selector; exact inseam not verified. Six-pack copy describes waist-to-ankle coverage.',
          'construction':{'fabric':'78% Polyester, 22% Spandex','sidePockets':True,
                          'additionalPocket':'Inner waistband pocket' if r['supplier']=='four' else 'Not established',
                          'care':'Hand Wash Only' if r['supplier']=='four' else 'Machine Wash'},
          'children':children,'selectedPurchaseSnapshot':snapshot,
          'mappingStatus':'SOURCE_CATALOG_VERIFIED__PRODUCT_FIT_SHADE_LENGTH_APPROVAL_REQUIRED'}
    if p['id']=='four-4':item['deliveryWarning']='Large example has delayed December delivery in current context. Do not promise normal short delivery from this snapshot.'
    if r['supplier']=='six':item['copyWarning']='Title, selector and composition identify six garments; a recycled feature bullet incorrectly mentions 4/3 packs. Confirm supplier contents; do not copy that bullet.'
    audit['presets'].append(item)
    audit['verifiedPresetCount']+=1; audit['verifiedCatalogChildren']+=len(children)
    # Keep factual catalog evidence, not the full scraped body/review text.
    if body: r['bodySha256']=hashlib.sha256(body.encode('utf-8')).hexdigest()
    r['selectedPurchaseSnapshot']=snapshot
    r.pop('bodyText',None)
six=next(r for r in records if r['supplier']=='six')
audit['userSixPackURLWarning']={'asin':'B0F1D3NGD9','currentCatalogLabels':six['dimensionValuesDisplayData'].get('B0F1D3NGD9'),
                              'message':'The user URL slug is not variant evidence. This child is the Cassis mix; use the matched per-size child for All Colours.'}
(HERE/'four-six-current-evidence.json').write_text(json.dumps(records,indent=2,ensure_ascii=False)+'\n',encoding='utf-8',newline='\n')
(HERE/'four-six.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False)+'\n',encoding='utf-8',newline='\n')
md=['# Four- and six-pack supplier audit - 10 November 2026','',
    'Fresh rendered Amazon pages confirmed all eight presets and all 44 size-specific child ASINs in their current catalogs. Eight example children were opened individually. Other sizes were catalog-verified, not individually checked for stock or delivery. No Shopify or AutoDS mapping was installed.','',
    '| Offer | V10 preset | Supplier composition | Example child | Sizes | Selected example price |',
    '|---|---|---|---|---|---|']
for p in audit['presets']:
    md.append(f"| {p['pairs']}-pack | {p['currentV10Label']} | {p['supplierColorLabel']} | [{p['selectedPurchaseSnapshot']['selectedChild']}]({p['sourceUrl']}) | {' / '.join(p['supplierSizes'])} | ${p['selectedPurchaseSnapshot']['selectedPriceUSD']} |")
md+=['','These example links open Large for four-packs and X-Large for six-packs. Use `four-six.json` -> `presets[].children[]` for the exact selected-size child URL.','',
     '- One supplier pack per whole offer: buy quantity **1**, never 4 or 6. A dedicated Shopify pack variant must carry the whole pack price; six separate component cart lines cannot be fixed just by changing AutoDS links.',
     '- Four-packs offer S through 2XL; six-packs S through 3XL. Neither offers XS or 4XL. No selectable length is present: 7/8 and precise Full Length equivalence are not established.',
     '- Rich Mix four-pack Large has December 12-27 delivery, fastest December 10-24, in the observed Bronx 10462 context. Other example children showed November delivery. Recheck the real customer destination.',
     '- All packs use one shared size. A changed color composition or mixed sizes must not route to the original preset pack.',
     '- Current supplier fabric is 78% polyester/22% spandex. Both have side pockets; four-pack also describes an inner waistband pocket. They are different brands from SINOPHANT and exact Celeste fit/shade/construction equivalence remains unverified.',
     '- The original six-pack ASIN B0F1D3NGD9 is a 3 Black + Gray + Brown + Cassis XL mix despite the URL slug. The All Colours XL child is B0DHGBBJSZ.',
     '- The LZYVOO page repeats inconsistent 4-pack/3-pack feature copy even though its title/selector identify six. Do not reuse that bullet as a claim.',
     '- Public listing prices exclude destination-specific tax/shipping and are not landed COG. No purchase was made.','']
(HERE/'four-six.md').write_text('\n'.join(md),encoding='utf-8',newline='\n')
print(json.dumps({'verifiedPresets':audit['verifiedPresetCount'],'verifiedChildren':audit['verifiedCatalogChildren']}))
