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
Q='''query($c:String){ products(first:200, query:"status:active", after:$c){
  pageInfo{hasNextPage endCursor}
  nodes{ title handle options{ name optionValues{ name } } } } }'''
cur=None; prods=[]
while True:
    d=gql(Q,{'c':cur})['data']['products']
    prods+=d['nodes']
    if not d['pageInfo']['hasNextPage']: break
    cur=d['pageInfo']['endCursor']
print('active products scanned:',len(prods))
hits=[]
for p in prods:
    col=[o for o in p['options'] if o['name'].lower() in ('color','colour')]
    if not col: continue
    vals=[v['name'] for v in col[0]['optionValues']]
    low=[v.lower() for v in vals]
    bad=[]
    for i,a in enumerate(low):
        for j,bb in enumerate(low):
            if i!=j and bb.startswith(a) and len(bb)>len(a) and bb[len(a)] not in ' ,-/':
                bad.append((vals[i],vals[j]))
    if bad: hits.append((p['title'],p['handle'],bad))
print('products where one colour name was a SUBSTRING-prefix of another:',len(hits))
for t,h,bad in hits[:25]:
    print('  %-34s %s'%(t[:34], '; '.join('%s <- %s'%(a,b) for a,b in bad[:4])))
