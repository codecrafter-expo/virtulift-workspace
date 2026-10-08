import io,json,urllib.request,sys,collections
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
Q='''query($c:String){ orders(first:100, after:$c, query:"status:any"){
  pageInfo{hasNextPage endCursor}
  nodes{ id createdAt displayFinancialStatus
    lineItems(first:30){ nodes{ quantity title product{ id title productType } } } } } }'''
cur=None; orders=[]
while True:
    d=gql(Q,{'c':cur})
    if 'errors' in d: print('ERR',json.dumps(d['errors'])[:300]); break
    o=d['data']['orders']; orders+=o['nodes']
    if not o['pageInfo']['hasNextPage']: break
    cur=o['pageInfo']['endCursor']
print('orders pulled:',len(orders))
paid=[o for o in orders if o['displayFinancialStatus'] in ('PAID','PARTIALLY_REFUNDED')]
print('paid-ish orders:',len(paid))
units=collections.Counter(); baskets=collections.Counter(); types=collections.Counter()
for o in paid:
    pids=set()
    for li in o['lineItems']['nodes']:
        p=li.get('product') or {}
        t=p.get('title') or li['title']
        units[t]+=li['quantity']
        types[(p.get('productType') or '?')]+=li['quantity']
        pids.add(t)
    for t in pids: baskets[t]+=1
print()
print('TOP 20 BY UNITS SOLD (paid orders):')
for t,n in units.most_common(20): print('   %-44s %d units  (%d orders)'%(t[:44],n,baskets[t]))
print()
print('PRODUCT TYPES BY UNITS:')
for t,n in types.most_common(12): print('   %-30s %d'%(t[:30],n))
