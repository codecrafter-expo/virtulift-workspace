import io,json,urllib.request,sys
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
env={}
for line in io.open('C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/.env',encoding='utf-8'):
    line=line.strip()
    if line and not line.startswith('#') and '=' in line:
        k,v=line.split('=',1); env[k.strip()]=v.strip()
SHOP,TOKEN=env['SHOPIFY_SHOP'],env['SHOPIFY_ADMIN_TOKEN']
def gql(q,v=None):
    r=urllib.request.Request('https://%s/admin/api/2024-10/graphql.json'%SHOP,
      data=json.dumps({'query':q,'variables':v or {}}).encode(),
      headers={'X-Shopify-Access-Token':TOKEN,'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(r))
Q='''query($c:String){ products(first:100, query:"status:active", after:$c){
  pageInfo{hasNextPage endCursor}
  nodes{ title handle productType totalInventory
    priceRangeV2{ minVariantPrice{amount} }
    collections(first:20){ nodes{ handle } }
    options{ name optionValues{ name } }
    media(first:50){ nodes{ alt } } } } }'''
cur=None; prods=[]
while True:
    d=gql(Q,{'c':cur})['data']['products']; prods+=d['nodes']
    if not d['pageInfo']['hasNextPage']: break
    cur=d['pageInfo']['endCursor']
TOPKEY=('tank','top','bra','tee','crop','hoodie','sweatshirt','jacket')
cands=[]
for p in prods:
    t=p['title'].lower(); ty=(p['productType'] or '').lower()
    is_top = any(k in ty for k in ('tank','top','bra','tee','jacket')) or (any(k in t for k in TOPKEY) and 'legging' not in t and 'pant' not in t and 'short' not in t and 'jean' not in t and 'dress' not in t)
    if not is_top: continue
    cols=[o for o in p['options'] if o['name'].lower() in ('color','colour')]
    nvals=len(cols[0]['optionValues']) if cols else 0
    alts=set(a for a in [(n.get('alt') or '').strip() for n in p['media']['nodes']] if a)
    b2g=any(c['handle']=='buy-2-get-1-free' for c in p['collections']['nodes'])
    cands.append((p['title'],p['handle'],p['productType'],float(p['priceRangeV2']['minVariantPrice']['amount']),
                  p['totalInventory'],nvals,len(p['media']['nodes']),len(alts),b2g))
cands.sort(key=lambda r:-r[6])
print('%-34s %-14s %7s %7s %5s %5s %5s %s'%('title','type','price','inv','cols','media','alts','B2G1F'))
for r in cands[:22]:
    print('%-34s %-14s %7.2f %7s %5d %5d %5d %s'%(r[0][:34],(r[2] or '?')[:14],r[3],r[4],r[5],r[6],r[7],'YES' if r[8] else 'no'))
