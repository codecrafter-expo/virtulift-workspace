import io,json,sys,urllib.request
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
env={}
for line in io.open('C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/.env',encoding='utf-8'):
    line=line.strip()
    if line and not line.startswith('#') and '=' in line: k,v=line.split('=',1); env[k.strip()]=v.strip()
def asset(p):
    u='https://%s/admin/api/2024-10/themes/146022301747/assets.json?asset[key]=%s'%(env['SHOPIFY_SHOP'],p)
    r=urllib.request.Request(u,headers={'X-Shopify-Access-Token':env['SHOPIFY_ADMIN_TOKEN']})
    return json.load(urllib.request.urlopen(r))['asset']['value']
def walk(a,b,path=''):
    out=[]
    if type(a)!=type(b): return [(path,type(a).__name__,type(b).__name__)]
    if isinstance(a,dict):
        for k in sorted(set(a)|set(b)):
            if k not in a: out.append((path+'/'+k,'<missing in deployed>',repr(b[k])[:60]))
            elif k not in b: out.append((path+'/'+k,repr(a[k])[:60],'<missing in live>'))
            else: out+=walk(a[k],b[k],path+'/'+k)
    elif isinstance(a,list):
        if len(a)!=len(b): out.append((path,'len %d'%len(a),'len %d'%len(b)))
        else:
            for i,(x,y) in enumerate(zip(a,b)): out+=walk(x,y,'%s[%d]'%(path,i))
    elif a!=b: out.append((path,repr(a)[:60],repr(b)[:60]))
    return out
for f in ('templates/cart.json','templates/cart.halara.json'):
    lv=asset(f); dp=io.open('deployed/'+f,encoding='utf-8').read()
    print('='*72); print(f)
    print('  raw bytes  live=%d  deployed=%d'%(len(lv.encode()),len(dp.encode())))
    d=walk(json.loads(lv),json.loads(dp),'')
    print('  DEEP JSON DIFF live vs deployed: %d difference(s)'%len(d))
    for p,x,y in d[:12]: print('     %-40s live=%s  deployed=%s'%(p,x,y))
