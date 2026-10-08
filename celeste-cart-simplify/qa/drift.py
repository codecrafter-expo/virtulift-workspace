import io,json,sys,urllib.request,urllib.parse,hashlib,os
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
env={}
for line in io.open('C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/.env',encoding='utf-8'):
    line=line.strip()
    if line and not line.startswith('#') and '=' in line: k,v=line.split('=',1); env[k.strip()]=v.strip()
SHOP,TOKEN=env['SHOPIFY_SHOP'],env['SHOPIFY_ADMIN_TOKEN']
def req(u):
    r=urllib.request.Request(u,headers={'X-Shopify-Access-Token':TOKEN}); return json.load(urllib.request.urlopen(r))
live=[t for t in req('https://%s/admin/api/2024-10/themes.json'%SHOP)['themes'] if t['role']=='main'][0]
def h(s): return hashlib.sha1(s.encode('utf-8')).hexdigest()[:10]
for key in ['assets/hl-quick.js','assets/hl-quick.css','sections/hl-quick-data.liquid','sections/pdp-cross-sell-tabs.liquid']:
    v=req('https://%s/admin/api/2024-10/themes/%s/assets.json?asset[key]=%s'%(SHOP,live['id'],urllib.parse.quote(key)))['asset']['value']
    row=['%-34s LIVE=%s'%(key,h(v))]
    for d in ['new','live','deployed']:
        p=os.path.join(d,key)
        row.append('%s=%s'%(d, h(io.open(p,encoding='utf-8',newline='').read()) if os.path.exists(p) else '--------'))
    print('  '.join(row))
