"""Build exact supplier-pack mappings and draft product inputs. No network writes."""
from pathlib import Path
from collections import Counter
import csv, json, re, html

ROOT = Path(__file__).resolve().parent
PRICES = {2: '64.95', 4: '114.95', 6: '159.95'}
SIZE_CODES = {'Small-Medium':'SM','Small–Medium':'SM','Large-X-Large':'LXL','Large–X-Large':'LXL',
              'Small':'S','Medium':'M','Large':'L','X-Large':'XL','XX-Large':'2XL','3X-Large':'3XL'}

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def meta(key, value, kind='single_line_text_field'):
    return dict(namespace='clx_pack', key=key, type=kind, value=str(value))

def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')

def csv_out(path, rows):
    if not rows: return
    with path.open('w', newline='', encoding='utf-8-sig') as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def main():
    presets = read(ROOT/'research/four-six.json')['presets']
    two = ROOT/'research/leafigure-two-pack.json'
    if two.exists():
        raw=read(two); normalized=[]
        for p in raw['presets']:
            normalized.append(dict(id=p['preset_id'],currentV10Label=p['preset_label'],brand='Leafigure',pairs=2,
                supplierColorLabel=p['variants'][0]['supplier_color_label'],supplierComposition=p['supplier_colors_in_pack'],
                candidateStoreColorAliases=p['existing_store_palette_candidate'],sourceUrl=p['variants'][1]['supplier_url'],
                supplierLength='Regular',children=[dict(supplierSize=c['supplier_size'],asin=c['supplier_child_asin'],url=c['supplier_url'],
                    packQuantity=2,buyQuantity=1,verifiedCurrentCatalog=c['selected_labels_verified'],individuallyOpened=True)
                    for c in p['variants']]))
        presets=normalized+presets
    receipts={}
    for p in (ROOT/'shopify').glob('created-*.json'):
        data=read(p); product=data.get('product',data)
        if product and 'variants' in product:
            variants=product['variants'].get('nodes',[]) if isinstance(product['variants'],dict) else product['variants']
            for v in variants: receipts[v['sku']]=(product,v)
    rows=[]; summaries=[]; routing=[]
    for p in presets:
        count=p['pairs']; assert count in PRICES
        assert len(p['supplierComposition']) == count
        assert len(p['candidateStoreColorAliases']) == count
        for c in p['children']:
            assert re.fullmatch(r'B[A-Z0-9]{9}',c['asin']), c
            assert c['packQuantity']==count and c['buyQuantity']==1
            size=c['supplierSize']; code=SIZE_CODES[size]
            sku=f"CLX-V10-P{count}-{p['id'].upper().replace('-','')}-{code}"
            rec=receipts.get(sku); product,v = rec if rec else ({},{})
            status='SHOPIFY_DRAFT__AUTODS_NOT_CONNECTED' if rec else 'MAPPED_SOURCE__SHOPIFY_NOT_CREATED'
            alert='Delayed December delivery observed for this Large child; recheck destination' if c['asin']=='B0HKMVL47L' else ''
            rows.append(dict(Offer=f'Buy {count//2} Get {count//2} Free',PresetID=p['id'],Bundle=p['currentV10Label'],
                Supplier=p['brand'],SupplierColor=p['supplierColorLabel'],Contents=' + '.join(p['supplierComposition']),
                SupplierSize=size,Length=p.get('supplierLength','Supplier standard length; no length choice'),PackGarments=count,
                ShopifyQuantity=1,SupplierBuyQuantity=1,SalePriceUSD=PRICES[count],SKU=sku,
                ShopifyProductID=product.get('id','').split('/')[-1],ShopifyVariantID=v.get('id','').split('/')[-1],
                BuyID=c['asin'],AmazonURL='https://www.amazon.com/dp/'+c['asin'],SupplierRegion='us',
                CatalogVerified=c.get('verifiedCurrentCatalog',True),IndividuallyOpened=c.get('individuallyOpened',False),
                AutoDSConnected=False,Status=status,Alert=alert))
            routing.append(dict(presetId=p['id'],pairs=count,colors=p['candidateStoreColorAliases'],
                supplierSize=size,supplierLength=p.get('supplierLength','Supplier standard length; no length choice'),sku=sku,asin=c['asin'],
                shopifyVariantId=v.get('id','').split('/')[-1] or None,priceCents=round(float(PRICES[count])*100),
                supplierBuyQuantity=1,enabled=False,reason='AutoDS mapping and storefront deployment pending'))
        summaries.append(dict(Offer=f'Buy {count//2} Get {count//2} Free',Pairs=count,Bundle=p['currentV10Label'],
            PresetID=p['id'],Supplier=p['brand'],Contents=' + '.join(p['supplierComposition']),
            AvailableSizes=' / '.join(c['supplierSize'] for c in p['children']),ExampleAmazonURL=p['sourceUrl'],
            SalePriceUSD=PRICES[count],ShopifyQuantity=1,SupplierBuyQuantity=1))
    assert len({r['SKU'] for r in rows})==len(rows)
    assert len({r['BuyID'] for r in rows})==len(rows)
    csv_out(ROOT/'BUNDLE-OVERVIEW.csv',summaries)
    csv_out(ROOT/'SIZE-SPECIFIC-MAPPING.csv',rows)
    csv_out(ROOT/'AUTODS-CONNECT-PENDING-DO-NOT-UPLOAD.csv',[
        dict(ProductId=r['ShopifyProductID'],BuyId=r['BuyID'],Supplier='amazon',SupplierRegion='us',VariantSKU=r['SKU']) for r in rows])
    write_json(ROOT/'mapping.json',dict(asOf='2026-11-10',fixedPacksOnly=True,shopifyQuantityPerPack=1,
        supplierQuantityPerPack=1,sourcePresets=presets,rows=rows))
    write_json(ROOT/'routing-disabled.json',dict(enabled=False,customBundlesAllowed=False,routes=routing))
    for count in sorted({p['pairs'] for p in presets}):
        packs=[p for p in presets if p['pairs']==count]
        sizes=list(dict.fromkeys(c['supplierSize'] for p in packs for c in p['children']))
        variants=[]
        for p in packs:
            for c in p['children']:
                sku=f"CLX-V10-P{count}-{p['id'].upper().replace('-','')}-{SIZE_CODES[c['supplierSize']]}"
                variants.append(dict(optionValues=[dict(optionName='Color',name=p['supplierColorLabel']),dict(optionName='Size',name=c['supplierSize'])],
                    price=PRICES[count],sku=sku,inventoryItem=dict(tracked=True,requiresShipping=True),inventoryPolicy='DENY',requiresComponents=False,
                    metafields=[meta('preset_id',p['id']),meta('preset_label',p['currentV10Label']),meta('amazon_asin',c['asin']),
                        meta('supplier_url','https://www.amazon.com/dp/'+c['asin'],'url'),meta('garments_per_pack',count,'number_integer'),
                        meta('buy_quantity',1,'number_integer'),meta('supplier_brand',p['brand']),meta('mapping_status','pending_autods'),
                        meta('source_color',p['supplierColorLabel']),meta('source_size',c['supplierSize'])]))
        inp=dict(title=f'UltraSculpt V10 - {count} Pair Fixed Pack',handle=f'ultrasculpt-v10-packs-{count}',
            status='DRAFT',vendor="Celeste L'Amour",productType='Fixed Leggings Pack',tags=['clx-v10-pack','clx-fixed-pack',f'clx-pack-{count}','autods-mapping-pending'],
            descriptionHtml=f'<p>One complete {count}-pair leggings pack. All pairs have the same selected supplier size. Select a fixed colour combination.</p>',
            productOptions=[dict(name='Color',position=1,values=[dict(name=p['supplierColorLabel']) for p in packs]),dict(name='Size',position=2,values=[dict(name=s) for s in sizes])],
            variants=variants,metafields=[meta('garments_per_pack',count,'number_integer'),meta('source_product','8057659490355'),
                meta('mapping_status','pending_autods'),meta('supplier_brand',packs[0]['brand'])])
        write_json(ROOT/f'shopify/create-{count}-pack-input.json',inp)
    from openpyxl import Workbook
    from openpyxl.styles import Font,PatternFill,Alignment
    from openpyxl.worksheet.table import Table,TableStyleInfo
    from openpyxl.utils import get_column_letter
    wb=Workbook(); wb.remove(wb.active)
    notes=[dict(Topic='Cart unit',Instruction='One Shopify line at quantity 1 is one complete 2/4/6-pack. Supplier buy quantity is also 1.'),
        dict(Topic='Not connected',Instruction='Mapping workbook is an installation handoff. AutoDSConnected=False until saved and independently read back.'),
        dict(Topic='Fixed packs only',Instruction='Individual colour/size customisation must be disabled before enabling pack routing. All garments share the chosen supplier size.'),
        dict(Topic='Sizes and length',Instruction='Use literal supplier sizes. Remove unsupported XS/4XL and 7/8/full-length options. Never expand combined S-M into distinct garment sizes.'),
        dict(Topic='Monitoring',Instruction='Keep Price Monitoring, Stock Monitoring and Auto Order OFF. Saving SKU or metafields alone does not connect AutoDS.'),
        dict(Topic='Delivery',Instruction='Rich Mix four-pack Large had December delivery in the observed destination. Check real customer delivery and total cost before accepting orders.'),
        dict(Topic='Source change',Instruction='Leafigure replaces the plain-sided SINOPHANT two-pack. Do not use the superseded research/two-pack.json for new connections.'),
        dict(Topic='Photos and fit',Instruction='Supplier colour names are authoritative. Colour-family aliases do not verify identical shades, garment construction or fit to existing Celeste photography.'),
        dict(Topic='CSV',Instruction='AUTODS-CONNECT-PENDING-DO-NOT-UPLOAD.csv matches observed Untracked Products headers; verify mapped products exist and monitoring OFF before import.'),
        dict(Topic='Price',Instruction='Prices are for the whole pack: 64.95 / 114.95 / 159.95 USD. Do not reapply BOGO or split pack into components.')]
    compact_sheets=[]
    for count in (2,4,6):
        compact=[{k:r[k] for k in ('Bundle','SupplierSize','SKU','BuyID','AmazonURL','ShopifyProductID','ShopifyVariantID','SupplierBuyQuantity')} for r in rows if r['PackGarments']==count]
        if compact: compact_sheets.append((f'{count} Pair Map',compact))
    for name,records in [('Read Me',notes),('12 Bundles',summaries)]+compact_sheets+[('Exact Size Links',rows)]:
        ws=wb.create_sheet(name); ws.append(list(records[0]));
        for row in records: ws.append(list(row.values()))
        ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
        for cell in ws[1]: cell.font=Font(bold=True,color='FFFFFF');cell.fill=PatternFill('solid',fgColor='075A48')
        for col in ws.columns:
            k=col[0].column_letter
            ws.column_dimensions[k].width=min(60,max(14,len(str(col[0].value))+2,max(len(str(c.value or '')) for c in list(col)[1:])+2))
            for cell in list(col)[1:]:
                cell.alignment=Alignment(vertical='top',wrap_text=True)
                if isinstance(cell.value,str) and cell.value.startswith('https://'):
                    cell.hyperlink=cell.value;cell.style='Hyperlink'
        table=Table(displayName='T'+str(len(wb.worksheets))+re.sub('[^A-Za-z]','',name)+'Table',ref=ws.dimensions)
        table.tableStyleInfo=TableStyleInfo(name='TableStyleMedium2',showRowStripes=True);ws.add_table(table)
        for idx in range(2,ws.max_row+1): ws.row_dimensions[idx].height=60 if name in ('Read Me','12 Bundles','Exact Size Links') else 32
        ws.row_dimensions[1].height=30
        ws.sheet_view.zoomScale=85
        ws.sheet_properties.pageSetUpPr.fitToPage=True
        ws.page_setup.orientation='landscape';ws.page_setup.paperSize=ws.PAPERSIZE_A3
        ws.page_setup.fitToWidth=1;ws.page_setup.fitToHeight=0
        ws.print_title_rows='1:1'
    wb.save(ROOT/'V10-AMAZON-PACK-MAP.xlsx')
    print(json.dumps(dict(presets=len(presets),rows=len(rows),shopifyVariantsRecorded=len(receipts),counts=dict(Counter(r['PackGarments'] for r in rows)))))

if __name__=='__main__': main()
