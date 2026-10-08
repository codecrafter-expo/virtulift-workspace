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
  nodes{ displayFinancialStatus lineItems(first:30){ nodes{ quantity title product{ title handle productType } } } } } }'''
cur=None; orders=[]
while True:
    d=gql(Q,{'c':cur}); o=d['data']['orders']; orders+=o['nodes']
    if not o['pageInfo']['hasNextPage']: break
    cur=o['pageInfo']['endCursor']
paid=[o for o in orders if o['displayFinancialStatus'] in ('PAID','PARTIALLY_REFUNDED')]
SKIP=('shipping protection','kaching')
def clean(o):
    out=[]
    for li in o['lineItems']['nodes']:
        p=li.get('product') or {}
        t=(p.get('title') or li['title'])
        if any(s in t.lower() for s in SKIP): continue
        out.append((t,(p.get('productType') or '?'),(p.get('handle') or '')))
    return out
multi=0; attach=collections.Counter(); legorders=0
for o in paid:
    items=clean(o)
    names={i[0] for i in items}
    if len(names)>1: multi+=1
    has_leg=any('legging' in n.lower() for n in names)
    if has_leg:
        legorders+=1
        for n in names:
            if 'legging' not in n.lower(): attach[n]+=1
print('paid orders                 :',len(paid))
print('orders with 2+ DISTINCT products:',multi,'(%.0f%%)'%(100*multi/len(paid)))
print('orders containing a legging :',legorders)
print()
print('BOUGHT ALONGSIDE A LEGGING (distinct orders):')
if not attach: print('   *** nothing - no legging order ever contained another product ***')
for t,n in attach.most_common(15): print('   %-48s %d order(s)'%(t[:48],n))
