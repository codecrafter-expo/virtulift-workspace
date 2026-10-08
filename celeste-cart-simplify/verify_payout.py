import sys,io,json,urllib.request
sys.path.insert(0,'C:/Users/keita/OneDrive/Desktop/celeste-qa-ua')
import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright
env={}
for line in io.open('C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/.env',encoding='utf-8'):
    line=line.strip()
    if line and not line.startswith('#') and '=' in line: k,v=line.split('=',1); env[k.strip()]=v.strip()
def gql(q,v=None):
    r=urllib.request.Request('https://%s/admin/api/2024-10/graphql.json'%env['SHOPIFY_SHOP'],
      data=json.dumps({'query':q,'variables':v or {}}).encode(),
      headers={'X-Shopify-Access-Token':env['SHOPIFY_ADMIN_TOKEN'],'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(r))
Q='''query($h:String!){productByHandle(handle:$h){title variants(first:1){nodes{id title price}}}}'''
p=gql(Q,{'h':'ultrasculpt-twist-tank'})['data']['productByHandle']
v=p['variants']['nodes'][0]; vid=v['id'].split('/')[-1]
print('%s / %s  $%s  variant %s'%(p['title'],v['title'],v['price'],vid))
with sync_playwright() as pw:
    b=pw.chromium.launch(); pg=b.new_context().new_page()
    pg.goto('https://celestelamour.com/cart/%s:3'%vid,wait_until='domcontentloaded')
    data=pg.evaluate("async()=>await (await fetch('/cart.js')).json()")
    print('\nitems=%d  total_discount=$%.2f  total=$%.2f'%(
        sum(i['quantity'] for i in data['items']), data['total_discount']/100, data['total_price']/100))
    for i in data['items']:
        print('  %-30s qty%d  line $%.2f'%(i['product_title'][:30],i['quantity'],i['line_price']/100))
        for a in i.get('line_level_discount_allocations',[]):
            print('      %-34s -$%.2f'%(a['discount_application']['title'][:34],a['amount']/100))
    exp=round(float(v['price'])*2,2); got=round(data['total_price']/100,2)
    print('\nexpected 3-for-2 = $%.2f   actual = $%.2f   %s'%(exp,got,'PASS' if exp==got else 'MISMATCH'))
    b.close()
