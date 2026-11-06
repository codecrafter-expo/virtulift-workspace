"""Create a review workbook, not an AutoDS import or fulfillment instruction."""
from pathlib import Path
import csv, json
from collections import Counter
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

ROOT=Path(__file__).resolve().parent
ui=json.loads((ROOT/'presets.json').read_text(encoding='utf-8'))
two=json.loads((ROOT/'research/two-and-singles.json').read_text(encoding='utf-8'))
many=json.loads((ROOT/'research/four-and-six.json').read_text(encoding='utf-8'))
product=json.loads((ROOT/'shopify-variants.json').read_text(encoding='utf-8'))
variants={tuple(o['value'] for o in v['selectedOptions']):v for v in product['variants']['nodes']}
two_by_id={p['id']:p for p in two['two_pack']['recommended_four_presets']}
many_by_id={p['id']:(supplier,p) for supplier in many['suppliers'].values() for p in supplier['recommendedPresets']}
prices={1:64.95,2:114.95,3:159.95}
summary=[];children=[];routes=[];slots=[]

def composition(colors):
 return ' + '.join((str(n)+' × ' if n>1 else '')+c for c,n in Counter(colors).items())

for tier,choices in ui['tiers'].items():
 n=int(tier)
 for p in choices:
  if n==1:
   raw=two_by_id[p['id']];brand='SINOPHANT';label=raw['supplierLabel'];source=raw['source']
   sizes={k:v['asin'] for k,v in raw['child_asins_by_size'].items()}
   facts='Basics/plain-sided; NOT established equivalent to displayed pocket leggings.'
  else:
   supplier,raw=many_by_id[p['id']];brand=supplier['brand'];label=raw['supplierColourLabel'];source=raw['sourceUrl'];sizes=raw['childAsinBySupplierSize']
   facts='Different supplier model; verify pockets, fabric, fit, shade and length against displayed product.'
  summary.append({'Offer':f'Buy {n} Get {n} Free','Price USD':prices[n],'Preset ID':p['id'],'Preset':p['label'],'Store colours':composition(p['colors']),'Supplier':brand,'Exact supplier colour label':label,'Garments per supplier pack':2*n,'Supplier packs per complete offer':1,'Supplier sizes':', '.join(sizes),'Example link - check size':source,'Status':'REVIEW REQUIRED - no automatic mapping installed','Product check':facts})
  for size,asin in sizes.items():
   if n==1:
    obs=raw['child_asins_by_size'][size];evidence='Selected child opened; '+(obs.get('availability_text') or 'stock not explicit')
   else:
    evidence='Catalog child; see refreshed research for individually checked sizes. Recheck stock/address.'
   children.append({'Preset ID':p['id'],'Preset':p['label'],'Offer':f'Buy {n} Get {n} Free','Supplier':brand,'Supplier size - literal':size,'Supplier colour - literal':label,'Amazon child ASIN':asin,'Child URL':f'https://www.amazon.com/dp/{asin}?th=1&psc=1','Buy quantity for whole offer':1,'Garments received':2*n,'Evidence':evidence,'Mapping status':'REVIEW REQUIRED'})
  for i,c in enumerate(p['colors']):
   slots.append({'Preset ID':p['id'],'Preset':p['label'],'Display slot':i+1,'Pair role':('Pair ' if i%2==0 else 'Free pair ')+str(i//2+1),'Store colour':c})
  for length in ['7/8 Length','Full Length']:
   for size in ['XS','S','M','L','XL','2XL','3XL','4XL']:
    proposed=({'S':'Small-Medium','M':'Small-Medium','L':'Large-X-Large','XL':'Large-X-Large','2XL':'XX-Large'} if n==1 else {'S':'Small','M':'Medium','L':'Large','XL':'X-Large','2XL':'XX-Large','3XL':'3X-Large'}).get(size)
    asin=sizes.get(proposed,'') if length=='Full Length' else ''
    reasons=[]
    if length!='Full Length':reasons.append('No 7/8 option established; do not substitute Capri/Full Length')
    if not proposed or proposed not in sizes:reasons.append('Supplier size/colour combination not exposed')
    if n==1:reasons.append('Combined size and plain-sided model require verification')
    reasons.append('Shade, construction and fit not verified')
    ids=[variants[(c,length,size)]['id'].split('/')[-1] for c in p['colors']]
    routes.append({'Preset ID':p['id'],'Preset':p['label'],'Store length':length,'Store size':size,'Supplier size CANDIDATE only':proposed or 'UNSUPPORTED','Candidate child ASIN':asin,'Candidate child URL':f'https://www.amazon.com/dp/{asin}?th=1&psc=1' if asin else '', 'Whole-pack buy quantity':1,'Existing Shopify variant IDs in slot order':' | '.join(ids),'Status':'BLOCKED - '+('; '.join(reasons)),'Proposed bundle SKU - not created':f'CLX-V7-{p["id"].upper()}-{length.replace(" Length","").replace("/","").upper()}-{size}'})

singles=[]
for colour,options in two['single_fallback']['full_length_children_by_color'].items():
 for row in options:
  singles.append({'Supplier colour':colour,'Supplier size':row['size'],'Length':row['length'],'Child ASIN':row['asin'],'URL':row['url'],'Stock evidence':row.get('availability_text') or 'Not individually stock-confirmed','Selected child checked':row['selected_child_verified'],'Status':'Candidate only; not approved as interchangeable'})

notes=[
 ['Scope','V7 draft colour presets only. V8, live theme, variants, prices, AutoDS settings and checkout are unchanged.'],
 ['How to read','Bundles lists 12 presets. Supplier Children gives exact supplier child ASIN by literal supplier size. Size Review cross-references the existing 96 Shopify variants without silently treating size labels as equivalent.'],
 ['Do not bulk import','This is a planning workbook, NOT an AutoDS import file. No supplier mappings or bundle products were created. Every route remains review-required.'],
 ['Quantity rule','One complete offer requires ONE supplier pack (2/4/6 garments). Never map the complete pack to every individual paid/free line: that would over-order.'],
 ['Order structure','V7 currently reviews individual pair choices and does not submit live checkout. Before fulfillment, decide between one dedicated bundle SKU mapped to one pack or individually sourced pair lines. Do not mix those routes.'],
 ['Customisation','If a shopper changes a preset colour, the order no longer matches the original supplier pack unless its complete colour multiset still matches. Route customised bundles to individually verified items or manual review.'],
 ['Product mismatch','The supplied two-pack is Basics/plain-sided; displayed product and fallback singles have pockets. Four/six packs are different brands. Composition alone does not prove product equivalence.'],
 ['Colour aliases','Black = Black label only; Hot Fudge → Brown; Volcanic Ash → Grey/Gray; Carbon → Navy; Evening Red → Wine/Burgundy; Grass Grey Green → Army Green. All shade equivalence remains unverified.'],
 ['Missing single colour','The supplied single listing has Red but no Wine/Winered/Burgundy. Red must not silently replace Evening Red. An all-six-colour single-item fallback is not established.'],
 ['Size limits','Two-pack: combined S–M/L–XL/XXL with two missing colour-size combinations. Four-pack: S–2XL. Six-pack: S–3XL. No XS or 7/8 pack option verified. The store controls remain unchanged for design review.'],
 ['Before AutoDS','Approve exact garment/size/shade/length equivalence, resolve missing variants, establish bundle line-item quantity semantics, then verify customer-address delivery and price. Do not enable Auto Order or stock/price monitoring as part of this UI task.'],
 ['Observation date','Supplier pages checked November 6, 2026. Stock and delivery depend on time, selected child and destination.'],
]

book=Workbook();book.remove(book.active)
def sheet(name,records):
 ws=book.create_sheet(name)
 if not records:return
 ws.append(list(records[0]))
 for row in records:ws.append(list(row.values()))
 ws.freeze_panes='A2';ws.auto_filter.ref=ws.dimensions
 for cell in ws[1]:cell.fill=PatternFill('solid',fgColor='095946');cell.font=Font(color='FFFFFF',bold=True);cell.alignment=Alignment(wrap_text=True,vertical='top')
 for row in ws.iter_rows(min_row=2):
  for cell in row:
   cell.alignment=Alignment(wrap_text=True,vertical='top')
   if cell.row%2==0:cell.fill=PatternFill('solid',fgColor='EFF6F2')
   if isinstance(cell.value,str) and cell.value.startswith('https://'):cell.hyperlink=cell.value;cell.font=Font(color='0563C1',underline='single')
  ws.row_dimensions[row[0].row].height=60 if name!='Read Me' else 72
 for col in range(1,ws.max_column+1):
  sample=[len(str(ws.cell(row,col).value or '')) for row in range(1,min(ws.max_row,30)+1)]
  ws.column_dimensions[get_column_letter(col)].width=min(52,max(15,max(sample)*.9))
 ws.sheet_view.zoomScale=85

sheet('Read Me',[{'Topic':a,'Instructions':b} for a,b in notes])
book['Read Me'].column_dimensions['A'].width=25;book['Read Me'].column_dimensions['B'].width=110
sheet('12 Bundles',summary);sheet('Supplier Children',children);sheet('Size Review',routes);sheet('Pair Slots',slots);sheet('Single Fallback',singles)
book.save(ROOT/'V7-BUNDLE-SUPPLIER-MAP.xlsx')
for name,records in [('supplier-children',children),('size-review',routes),('bundle-overview',summary)]:
 with (ROOT/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
md=['# V7 bundle supplier map','', '**Review workbook only — no AutoDS mapping installed.** Each complete offer corresponds to one supplier pack, not one pack per pair.','', '| Offer | Preset | Store colours | Supplier pack |', '|---|---|---|---|']
for row in summary:md.append(f'| {row["Offer"]} | {row["Preset"]} | {row["Store colours"]} | [{row["Supplier"]}: {row["Exact supplier colour label"]}]({row["Example link - check size"]}) |')
md += ['', 'Use **V7-BUNDLE-SUPPLIER-MAP.xlsx → Supplier Children** for exact size-specific ASINs; the links above are examples and may open different sizes. **Size Review** includes all 192 preset/size/length combinations and current Shopify variant IDs. No candidate is represented as an approved fulfillment route.','', '## Important mapping limits','']
md += ['- **'+a+':** '+b for a,b in notes[3:]]
(ROOT/'SUPPLIER-MAP.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
print(json.dumps({'presets':len(summary),'supplier_children':len(children),'store_size_length_reviews':len(routes),'single_fallback_children':len(singles)}))
