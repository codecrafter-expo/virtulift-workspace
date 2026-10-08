import json,urllib.request,sys
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
UA={'User-Agent':'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) CelesteQAbot'}
B='https://celestelamour.com'
H='hl-socinched-high-waisted-butt-lifting-tummy-control-side-pocket-shaping-training-ultrasculpt-leggings'
t=urllib.request.urlopen(urllib.request.Request(B+'/products/'+H+'?section_id=hl-quick-data',headers=UA)).read().decode('utf-8','replace')
p=json.loads(t[t.index('{'):t.rindex('}')+1])
cm=p['colour_media']
def fn(u): return u.split('/')[-1].split('?')[0]
black=[fn(u) for u in cm['Black']]
bc=[fn(u) for u in cm['Blackberry Cordial']]
carbon=[fn(u) for u in cm['Carbon']]
print('BLACK group (%d):'%len(black))
for u in black: print('   ',u)
print()
print('BLACKBERRY CORDIAL group (%d):'%len(bc))
for u in bc: print('   ',u)
print()
print('shared between Black and Blackberry Cordial:', sorted(set(black)&set(bc)))
print('shared between Black and Carbon           :', sorted(set(black)&set(carbon)))
