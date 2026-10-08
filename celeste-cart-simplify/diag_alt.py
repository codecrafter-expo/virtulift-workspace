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
Q='''query($h:String!){ productByHandle(handle:$h){ title
  media(first:40){ nodes{ alt ... on MediaImage { image { url } } } } } }'''
p=gql(Q,{'h':'hl-socinched-high-waisted-butt-lifting-tummy-control-side-pocket-shaping-training-ultrasculpt-leggings'})['data']['productByHandle']
print(p['title'])
for n in p['media']['nodes'][:24]:
    u=((n.get('image') or {}).get('url') or '').split('/')[-1].split('?')[0]
    print('   alt=%-40r %s'%(n.get('alt'), u[:30]))
