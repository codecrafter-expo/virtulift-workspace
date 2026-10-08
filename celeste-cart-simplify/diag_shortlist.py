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
# resolve by searching titles
NEEDLES=['Twist Crop Tank','Seamless','Padded Crop Tank','Ruched Cool-Touch Tank',
         'Cool-Touch Ruched Crew','Belt Bag','Double-Strap Crop Tank','Crisscross Bra Crop']
Q='''query($q:String!){ products(first:8, query:$q){ nodes{
  id title handle productType
  priceRangeV2{minVariantPrice{amount}}
  collections(first:25){nodes{handle}}
  options{name optionValues{name}}
  media(first:60){nodes{ ... on MediaImage { alt image{url width height} } }} } } }'''
for n in NEEDLES:
    d=gql(Q,{'q':'title:*%s* AND status:active'%n})['data']['products']['nodes']
    for p in d[:2]:
        colls={c['handle'] for c in p['collections']['nodes']}
        co=[o for o in p['options'] if o['name'].lower() in ('color','colour')]
        cols=[v['name'] for v in co[0]['optionValues']] if co else []
        alts=[(i,(m.get('alt') or '').strip()) for i,m in enumerate(p['media']['nodes'])]
        print('='*78)
        print('%s  [%s]'%(p['title'],p['productType']))
        print('  handle : %s'%p['handle'])
        print('  price  : $%s   id:%s'%(p['priceRangeV2']['minVariantPrice']['amount'],p['id'].split('/')[-1]))
        print('  offer  : %s'%('buy-2-get-1-free' if 'buy-2-get-1-free' in colls else ('offer-volume-break' if 'offer-volume-break' in colls else 'NONE')))
        print('  colours(%d): %s'%(len(cols),', '.join(cols[:14])))
        print('  media alts idx0-11: %s'%'; '.join('%d=%s'%(i,a or '(none)') for i,a in alts[:12]))
        blk=[i for i,a in alts if a.lower().strip()=='black']
        print('  BLACK image indices: %s'%(blk[:10] or 'NONE'))
        for i,a in alts[:4]:
            print('     idx%d url: %s'%(i,p['media']['nodes'][i]['image']['url'].split('?')[0][-58:]))
