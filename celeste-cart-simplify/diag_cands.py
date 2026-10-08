import io,json,urllib.request,sys
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
env={}
for line in io.open('C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/.env',encoding='utf-8'):
    line=line.strip()
    if line and not line.startswith('#') and '=' in line: k,v=line.split('=',1); env[k.strip()]=v.strip()
SHOP,TOKEN=env['SHOPIFY_SHOP'],env['SHOPIFY_ADMIN_TOKEN']
def gql(q,v=None):
    r=urllib.request.Request('https://%s/admin/api/2024-10/graphql.json'%SHOP,
      data=json.dumps({'query':q,'variables':v or {}}).encode(),
      headers={'X-Shopify-Access-Token':TOKEN,'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(r))
Q='''query($c:String){ products(first:60, query:"status:active", after:$c){
  pageInfo{hasNextPage endCursor}
  nodes{ title handle productType
    priceRangeV2{minVariantPrice{amount}}
    collections(first:25){nodes{handle}}
    variants(first:100){nodes{ availableForSale inventoryPolicy inventoryItem{tracked} }} } } }'''
cur=None; prods=[]
while True:
    d=gql(Q,{'c':cur})['data']['products']; prods+=d['nodes']
    if not d['pageInfo']['hasNextPage']: break
    cur=d['pageInfo']['endCursor']
BOTTOM=('legging','pant','jean','short','skirt','jogger','bottom','trouser','capri')
rows=[]
for p in prods:
    t=p['title'].lower(); ty=(p['productType'] or '').lower()
    if any(k in t or k in ty for k in BOTTOM): continue
    if 'dress' in t or 'romper' in t or 'jumpsuit' in t or 'set' in ty: pass
    vs=p['variants']['nodes']
    avail=sum(1 for v in vs if v['availableForSale'])
    untracked=sum(1 for v in vs if not v['inventoryItem']['tracked'])
    cont=sum(1 for v in vs if v['inventoryPolicy']=='CONTINUE')
    colls={c['handle'] for c in p['collections']['nodes']}
    rows.append((p['title'],p['handle'],(p['productType'] or '?'),float(p['priceRangeV2']['minVariantPrice']['amount']),
        len(vs),avail,untracked,cont,'b2g1' if 'buy-2-get-1-free' in colls else ('vol' if 'offer-volume-break' in colls else '-'),
        'CYL' if 'cart-complete-your-look' in colls else ''))
rows.sort(key=lambda r:(-r[5],r[3]))
print('%-32s %-14s %6s %4s %5s %5s %5s %-5s %s'%('title','type','price','var','avail','untrk','CONT','offer','CYL'))
for r in rows[:30]:
    print('%-32s %-14s %6.2f %4d %5d %5d %5d %-5s %s'%(r[0][:32],r[2][:14],r[3],r[4],r[5],r[6],r[7],r[8],r[9]))
print('\nnon-bottom active products:',len(rows))
