import io,json,sys,urllib.request,urllib.parse,os
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
env={}
for line in io.open('C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/.env',encoding='utf-8'):
    line=line.strip()
    if line and not line.startswith('#') and '=' in line:
        k,v=line.split('=',1); env[k.strip()]=v.strip()
SHOP,TOKEN=env['SHOPIFY_SHOP'],env['SHOPIFY_ADMIN_TOKEN']
def req(url):
    r=urllib.request.Request(url,headers={'X-Shopify-Access-Token':TOKEN,'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(r))
# confirm live theme
themes=req('https://%s/admin/api/2024-10/themes.json'%SHOP)['themes']
live=[t for t in themes if t['role']=='main'][0]
print('LIVE theme: %s  %s'%(live['id'],live['name']))
if len(sys.argv)>1 and sys.argv[1]=='--list':
    pat=sys.argv[2]
    a=req('https://%s/admin/api/2024-10/themes/%s/assets.json'%(SHOP,live['id']))['assets']
    for x in a:
        if pat.lower() in x['key'].lower(): print('  ',x['key'])
    sys.exit()
for key in sys.argv[1:]:
    url='https://%s/admin/api/2024-10/themes/%s/assets.json?asset[key]=%s'%(SHOP,live['id'],urllib.parse.quote(key))
    v=req(url)['asset'].get('value')
    out=os.path.join('live',key)
    os.makedirs(os.path.dirname(out),exist_ok=True)
    io.open(out,'w',encoding='utf-8',newline='').write(v)
    print('  pulled %-50s %7d bytes'%(key,len(v)))
