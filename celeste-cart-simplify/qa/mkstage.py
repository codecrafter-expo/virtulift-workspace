import io,json,sys,urllib.request
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
env={}
for line in io.open('C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/.env',encoding='utf-8'):
    line=line.strip()
    if line and not line.startswith('#') and '=' in line: k,v=line.split('=',1); env[k.strip()]=v.strip()
SHOP,TOKEN=env['SHOPIFY_SHOP'],env['SHOPIFY_ADMIN_TOKEN']
def gql(q,v=None,ver='2025-10'):
    r=urllib.request.Request('https://%s/admin/api/%s/graphql.json'%(SHOP,ver),
      data=json.dumps({'query':q,'variables':v or {}}).encode(),
      headers={'X-Shopify-Access-Token':TOKEN,'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(r))
r=gql('''query{ themes(first:50, roles:[MAIN]){ nodes{ id name role } } }''')
print(json.dumps(r)[:400])
live=r['data']['themes']['nodes'][0]['id']
m=gql('''mutation($id:ID!,$name:String!){ themeDuplicate(id:$id, name:$name){
  theme{ id name role } userErrors{ field message } } }''',
  {'id':live,'name':"XSELL QUICKVIEW - from live Oct 6 (DO NOT PUBLISH)"})
print(json.dumps(m,indent=1)[:900])
