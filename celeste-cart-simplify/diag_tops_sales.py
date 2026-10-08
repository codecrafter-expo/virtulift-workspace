import io,json,urllib.request,sys,collections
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
Q='''query($c:String){ orders(first:50, query:"financial_status:paid", after:$c){
 pageInfo{hasNextPage endCursor}
 nodes{ name lineItems(first:50){nodes{ quantity title variantTitle
   product{ handle productType } }} } } }'''
cur=None; orders=[]
while True:
    d=gql(Q,{'c':cur})['data']['orders']; orders+=d['nodes']
    if not d['pageInfo']['hasNextPage']: break
    cur=d['pageInfo']['endCursor']
BOTTOM=('legging','pant','jean','short','skirt','jogger','trouser','capri')
units=collections.Counter(); ordc=collections.Counter()
colour=collections.Counter(); legcolour=collections.Counter()
for o in orders:
    seen=set()
    for li in o['lineItems']['nodes']:
        p=li.get('product') or {}
        h=p.get('handle') or ''; t=(li['title'] or '').lower(); ty=(p.get('productType') or '').lower()
        vt=li.get('variantTitle') or ''
        col=vt.split('/')[0].strip() if vt else ''
        isbottom=any(k in t or k in ty for k in BOTTOM)
        if isbottom and col: legcolour[col]+=li['quantity']
        if col: colour[col]+=li['quantity']
        if isbottom or 'protection' in t or 'gift' in t: continue
        units[li['title']]+=li['quantity']; seen.add(li['title'])
    for s in seen: ordc[s]+=1
print('=== NON-BOTTOM products sold (units / orders) ===')
for t,u in units.most_common(14): print('  %-44s %3d u  %2d ord'%(t[:44],u,ordc[t]))
print('\n=== TOP 12 COLOURS across ALL sold units ===')
for c,n in colour.most_common(12): print('  %-26s %3d'%(c[:26],n))
print('\n=== TOP 10 COLOURS on BOTTOMS (what is in the cart) ===')
for c,n in legcolour.most_common(10): print('  %-26s %3d'%(c[:26],n))
