import json,urllib.request,sys
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
UA={'User-Agent':'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) CelesteQAbot'}
B='https://celestelamour.com'
H='hl-socinched-high-waisted-butt-lifting-tummy-control-side-pocket-shaping-training-ultrasculpt-leggings'
t=urllib.request.urlopen(urllib.request.Request(B+'/products/'+H+'?section_id=hl-quick-data',headers=UA)).read().decode('utf-8','replace')
p=json.loads(t[t.index('{'):t.rindex('}')+1])
cm=p.get('colour_media') or {}
print('product   :',p.get('title'))
print('images[]  :',len(p.get('images') or []))
print('colour_media groups: %d'%len(cm))
for k,v in list(cm.items()):
    print('   %-26s %d image(s)'%(k,len(v)))
print()
opts=[o for o in (p.get('options') or []) if o.get('colour')]
if opts:
    vals=[v['value'] for v in opts[0]['values']]
    print('colour option values (%d): %s'%(len(vals), vals[:8]))
    missing=[v for v in vals if v not in cm or not cm[v]]
    print()
    print('colours with NO media group -> fall back to ALL images (%d of %d):'%(len(missing),len(vals)))
    print('   ',missing)
