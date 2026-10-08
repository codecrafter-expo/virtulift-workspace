import io,re,sys,json,urllib.request,http.cookiejar
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'
env={}
for line in io.open('C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/.env',encoding='utf-8'):
    line=line.strip()
    if line and not line.startswith('#') and '=' in line: k,v=line.split('=',1); env[k.strip()]=v.strip()
def gql(q,v=None):
    r=urllib.request.Request('https://%s/admin/api/2024-10/graphql.json'%env['SHOPIFY_SHOP'],
      data=json.dumps({'query':q,'variables':v or {}}).encode(),
      headers={'X-Shopify-Access-Token':env['SHOPIFY_ADMIN_TOKEN'],'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(r))
EXP=[('ultrasculpt-twist-tank',16),('celeste-round-neck-ruched-cool-touch-yoga-tank-top-10-743',8),
     ('celeste-in-my-feels-tank-tops',7),
     ('celeste-round-neck-short-sleeve-ruched-cool-touch-yoga-sports-top-upf50-10-134',48),
     ('flex-wide-leg-jean',1),('atelier-flare-pant',0)]
Q='''query($h:String!){productByHandle(handle:$h){title media(first:80){nodes{...on MediaImage{alt image{url}}}}}}'''
want=[]
for h,i in EXP:
    p=gql(Q,{'h':h})['data']['productByHandle']
    n=p['media']['nodes']
    if i>=len(n): i=1
    want.append((p['title'],h,i,n[i]['image']['url'].split('?')[0].split('/')[-1],(n[i].get('alt') or '')[-30:]))
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders=[('User-Agent',UA)]
h=op.open('https://celestelamour.com/cart?view=halara&preview_theme_id=146156912691&no_popup=1').read().decode('utf-8','replace')
got=[u.split('?')[0].split('/')[-1] for u in re.findall(r'hl-cyf__item.{0,900}?<img[^>]+src="([^"]+)"',h,re.S)]
print('%-30s %-5s %-24s %-24s %s'%('expected product','idx','expected file','rendered file','OK'))
ok=True
for (t,hh,i,f,alt),g in zip(want,got+['']*9):
    good = f==g
    ok &= good
    print('%-30s %-5d %-24s %-24s %s'%(t[:30],i,f[-22:],g[-22:],'YES' if good else 'NO'))
    print('      alt tail: %s'%alt)
print('\nALL HERO IMAGES CORRECT' if ok else '\nMISMATCH')
