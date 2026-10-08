import json,urllib.request,sys,http.cookiejar,re
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
UA={'User-Agent':'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) CelesteQAbot','Content-Type':'application/json'}
B='https://celestelamour.com'
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.open(urllib.request.Request(B+'/cart.js',headers=UA))
op.open(urllib.request.Request(B+'/cart/add.js',
  data=json.dumps({'items':[{'id':44945499815987,'quantity':3}]}).encode(),headers=UA,method='POST'))
h=op.open(urllib.request.Request(B+'/cart?view=halara',headers={'User-Agent':UA['User-Agent']})).read().decode('utf-8','replace')
cards=re.findall(r'class="hl-cyf__item"',h)
titles=re.findall(r'<h4 class="hl-cyf__title"[^>]*><span>([^<]+)</span>',h)
chips=re.findall(r'class="hl-cyf__price-discount">([^<]+)<',h)
print('cards rendered      :',len(cards))
print('titles              :',titles)
print('offer chips         :',chips)
print('chips == cards      :',len(chips)==len(cards))
m=re.search(r'\.hl-bag \.hl-cyf__item\s*\{[^}]*\}',h)
print()
print('PHASE 27 CSS live   :', re.sub(r'\s+',' ',m.group(0)) if m else '*** NOT FOUND ***')
