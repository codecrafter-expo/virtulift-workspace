import io,json,urllib.request,sys
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
env={}
for line in io.open('C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/.env',encoding='utf-8'):
    line=line.strip()
    if line and not line.startswith('#') and '=' in line: k,v=line.split('=',1); env[k.strip()]=v.strip()
def gql(q,v=None):
    r=urllib.request.Request('https://%s/admin/api/2025-10/graphql.json'%env['SHOPIFY_SHOP'],
      data=json.dumps({'query':q,'variables':v or {}}).encode(),
      headers={'X-Shopify-Access-Token':env['SHOPIFY_ADMIN_TOKEN'],'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(r))
print('=== is the hero legging in offer-volume-break? ===')
Q='''query($h:String!){productByHandle(handle:$h){title priceRangeV2{minVariantPrice{amount}}
 collections(first:30){nodes{handle}}}}'''
for h in ['hl-socinched-high-waisted-butt-lifting-tummy-control-side-pocket-shaping-training-ultrasculpt-leggings',
          'ultrasculpt-everyday-legging-b2g1f-49-95',
          'lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings']:
    p=gql(Q,{'h':h})['data']['productByHandle']
    if not p: print('  MISSING',h); continue
    c={x['handle'] for x in p['collections']['nodes']}
    print('  %-34s $%-7s vol=%s b2g1=%s'%(p['title'][:34],p['priceRangeV2']['minVariantPrice']['amount'],
          'offer-volume-break' in c,'buy-2-get-1-free' in c))
print('\n=== Buy 2 / Buy 3 volume-break mechanics ===')
Q2='''{automaticDiscountNodes(first:40){nodes{id automaticDiscount{
 ... on DiscountAutomaticBasic{ title status
  minimumRequirement{ ... on DiscountMinimumQuantity{greaterThanOrEqualToQuantity}
                      ... on DiscountMinimumSubtotal{greaterThanOrEqualToSubtotal{amount}} }
  customerGets{ value{ ... on DiscountPercentage{percentage}
                       ... on DiscountAmount{amount{amount} appliesOnEachItem} }
                items{ ... on DiscountCollections{collections(first:5){nodes{handle}}} } } } } }}'''
for n in gql(Q2)['data']['automaticDiscountNodes']['nodes']:
    a=n['automaticDiscount']
    if not a or a.get('status')!='ACTIVE': continue
    t=a['title']
    if 'Save' not in t and 'For $' not in t: continue
    mr=a.get('minimumRequirement') or {}
    cg=a['customerGets']; val=cg['value']; items=cg['items']
    colls=[c['handle'] for c in (items.get('collections',{}) or {}).get('nodes',[])]
    pct=val.get('percentage'); amt=(val.get('amount') or {}).get('amount')
    print('  %-44s min_qty=%-4s %-16s each=%-5s -> %s'%(
        t[:44], mr.get('greaterThanOrEqualToQuantity','-'),
        ('%s%%'%round(pct*100) if pct else '$%s off'%amt),
        val.get('appliesOnEachItem'), colls))
