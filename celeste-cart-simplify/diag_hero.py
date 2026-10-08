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
HANDLES=['ultrasculpt-twist-tank','celeste-in-my-feels-tank-tops',
 'celeste-round-neck-ruched-cool-touch-yoga-tank-top-10-743',
 'celeste-round-neck-short-sleeve-ruched-cool-touch-yoga-sports-top-upf50-10-134',
 'celeste-twisted-double-straps-backless-tank-top',
 'celeste-crisscross-backless-cropped-yoga-tank-top']
Q='''query($h:String!){ productByHandle(handle:$h){ title handle
  media(first:80){nodes{ ... on MediaImage { alt image{url} } }} } }'''
out={}
for h in HANDLES:
    p=gql(Q,{'h':h})['data']['productByHandle']
    if not p: print('MISSING',h); continue
    alts=[(m.get('alt') or '') for m in p['media']['nodes']]
    urls=[m['image']['url'] for m in p['media']['nodes']]
    def grp(c):
        c=' '+c.lower()+' '
        return [i for i,a in enumerate(alts) if c in ' '+a.lower().replace('-',' ').replace(',',' ')+' ']
    print('='*74); print(p['title'],'|',h)
    for c in ('Black','White','Carbon'):
        g=grp(c)
        print('  %-7s -> indices %s'%(c,g[:12] if g else 'NONE'))
    b=grp('Black')
    out[h]={'title':p['title'],'black':b,'urls':[urls[i] for i in b[:6]]}
# find the bra + belt bag by search
for n in ['Comfort Wireless','Wireless','Belt Bag','Fanny']:
    d=gql('query($q:String!){products(first:5,query:$q){nodes{title handle productType status}}}',
          {'q':'title:*%s*'%n})['data']['products']['nodes']
    print('-- search %-16s -> %s'%(n,[(x['title'][:38],x['handle'][:40],x['status']) for x in d] or 'none'))
io.open('hero_black.json','w',encoding='utf-8').write(json.dumps(out,indent=1))
