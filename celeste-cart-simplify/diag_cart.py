import json,urllib.request,sys,http.cookiejar,re
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
UA={'User-Agent':'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) CelesteQAbot','Content-Type':'application/json'}
B='https://celestelamour.com'
p=json.load(urllib.request.urlopen(urllib.request.Request(B+'/products/kaching-cart-toggle.js',headers=UA)))
pv=p['variants'][0]
print('protection variant:',pv['id'],pv['title'],'$%s'%(pv['price']/100))
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.open(urllib.request.Request(B+'/cart.js',headers=UA))
op.open(urllib.request.Request(B+'/cart/add.js',
  data=json.dumps({'items':[{'id':44945499815987,'quantity':3},{'id':pv['id'],'quantity':1}]}).encode(),
  headers=UA,method='POST'))
h=op.open(urllib.request.Request(B+'/cart?view=halara',headers={'User-Agent':UA['User-Agent']})).read().decode('utf-8','replace')
c=json.load(op.open(urllib.request.Request(B+'/cart.js',headers=UA)))
print()
print('CART TRUTH with protection:')
for i in c['items']:
    print('   %-36s x%d  $%s'%(i['product_title'][:36],i['quantity'],i['final_line_price']/100))
print('   total_price = $%s   <-- what the Total row SHOULD read'%(c['total_price']/100))
print()
txt=re.sub(r'<[^>]+>',' ',h); txt=re.sub(r'\s+',' ',txt)
for pat,label in [(r'Subtotal\s*:?\s*\$[\d.,]+.{0,180}','PANEL ROWS'),
                  (r'Total\s+(?:Show|Hide) Details[^A-Za-z]{0,40}','TOTAL ROW'),
                  (r'Package Protection[^$]{0,60}\$[\d.,]+','PROTECTION ROW')]:
    m=re.search(pat,txt)
    print('%-16s %s'%(label,(m.group(0)[:200] if m else '*** not found ***')))
