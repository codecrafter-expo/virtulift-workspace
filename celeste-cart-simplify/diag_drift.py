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
for f in ('templates/cart.json','templates/cart.halara.json'):
    live=json.loads(asset(f))
    dep =json.load(io.open('deployed/'+f,encoding='utf-8'))
    bld =json.load(io.open('new/'+f,encoding='utf-8'))
    ls,ds,bs=[x['sections']['main']['settings'] for x in (live,dep,bld)]
    print('='*70); print(f)
    keys=sorted(set(ls)|set(ds))
    diff=[k for k in keys if ls.get(k)!=ds.get(k)]
    print('  LIVE vs our last deploy -> %d setting(s) differ'%len(diff))
    for k in diff:
        print('     %-24s deployed=%r' % (k,ds.get(k)))
        print('     %-24s LIVE    =%r' % ('',ls.get(k)))
    # structural
    if set(live.keys())!=set(dep.keys()): print('  top-level keys differ:',set(live)^set(dep))
    ob=[k for k in (set(ls)|set(bs)) if ls.get(k)!=bs.get(k)]
    print('  LIVE vs NEW BUILD -> %d setting(s) differ (expected: our rail changes)'%len(ob))
    print('     ',sorted(ob))
