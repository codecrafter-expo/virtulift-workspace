import io,json,urllib.request,sys
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
env={}
for line in io.open('C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/.env',encoding='utf-8'):
    line=line.strip()
    if line and not line.startswith('#') and '=' in line: k,v=line.split('=',1); env[k.strip()]=v.strip()
SHOP,TOKEN=env['SHOPIFY_SHOP'],env['SHOPIFY_ADMIN_TOKEN']
def gql(q,v=None):
    r=urllib.request.Request('https://%s/admin/api/2025-10/graphql.json'%SHOP,
      data=json.dumps({'query':q,'variables':v or {}}).encode(),
      headers={'X-Shopify-Access-Token':TOKEN,'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(r))
print('=== ACTIVE automatic discounts: combinesWith ===')
Q='''{ automaticDiscountNodes(first:40){nodes{ id
 automaticDiscount{
  __typename
  ... on DiscountAutomaticBasic { title status combinesWith{orderDiscounts productDiscounts shippingDiscounts} }
  ... on DiscountAutomaticBxgy  { title status combinesWith{orderDiscounts productDiscounts shippingDiscounts} }
  ... on DiscountAutomaticApp   { title status combinesWith{orderDiscounts productDiscounts shippingDiscounts} } } } } }'''
for n in gql(Q)['data']['automaticDiscountNodes']['nodes']:
    a=n['automaticDiscount']
    if a.get('status')!='ACTIVE': continue
    c=a.get('combinesWith') or {}
    print('  %-46s %-26s prod=%s order=%s'%(a.get('title','?')[:46],a['__typename'][17:],
          c.get('productDiscounts'),c.get('orderDiscounts')))
print('\n=== unit cost / margin on the 4 picks ===')
H=['ultrasculpt-twist-tank','celeste-round-neck-ruched-cool-touch-yoga-tank-top-10-743',
   'celeste-in-my-feels-tank-tops',
   'celeste-round-neck-short-sleeve-ruched-cool-touch-yoga-sports-top-upf50-10-134']
QP='''query($h:String!){productByHandle(handle:$h){title
 variants(first:3){nodes{price compareAtPrice inventoryItem{unitCost{amount}}}}}}'''
for h in H:
    p=gql(QP,{'h':h})['data']['productByHandle']
    v=p['variants']['nodes'][0]
    uc=(v['inventoryItem'].get('unitCost') or {}).get('amount')
    pr=float(v['price']); c=float(uc) if uc else None
    note='cost n/a' if c is None else 'cost $%.2f  3-for-2 => rev $%.2f vs cost $%.2f = $%.2f'%(c,pr*2,c*3,pr*2-c*3)
    print('  %-30s $%-7s compare=%-8s %s'%(p['title'][:30],v['price'],v['compareAtPrice'],note))
