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
  nodes{ title options{ name optionValues{ name } } media(first:60){ nodes{ alt } } } } }'''
cur=None; prods=[]
while True:
    d=gql(Q,{'c':cur})['data']['products']; prods+=d['nodes']
    if not d['pageInfo']['hasNextPage']: break
    cur=d['pageInfo']['endCursor']
print('%-34s %-7s %-7s %s'%('product','Black','Bberry','median other colour'))
import statistics
for p in prods:
    col=[o for o in p['options'] if o['name'].lower() in ('color','colour')]
    if not col: continue
    vals=[v['name'] for v in col[0]['optionValues']]
    if 'Black' not in vals or 'Blackberry Cordial' not in vals: continue
    alts=[(n.get('alt') or '').strip() for n in p['media']['nodes']]
    cnt={v:sum(1 for a in alts if a.lower()==v.lower()) for v in vals}
    others=[c for v,c in cnt.items() if v not in ('Black',)]
    med=statistics.median(others) if others else 0
    print('%-34s %-7d %-7d %s'%(p['title'][:34], cnt.get('Black',0), cnt.get('Blackberry Cordial',0), med))
