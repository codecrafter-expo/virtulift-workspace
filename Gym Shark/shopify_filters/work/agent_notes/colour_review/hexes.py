import json,sys,re,collections
sys.stdout.reconfigure(encoding='utf-8')
raw=open('shopify_filters/store_snapshot/store_audit_raw.json',encoding='utf-8').read()
d=json.loads(raw)
hexmap=collections.defaultdict(set)
def walk(o,ctx=None):
    if isinstance(o,dict):
        if o.get('key')=='pdp_swatch_hex_map':
            try:
                m=json.loads(o['value'])
                for k,v in m.items(): hexmap[k].add(v)
            except Exception as e: print('err',e)
        for v in o.values(): walk(v)
    elif isinstance(o,list):
        for v in o: walk(v)
walk(d)
print(len(hexmap))
fam=json.load(open('shopify_filters/work/colour_families_v1.json',encoding='utf-8'))
names={c['colour_name']:c for c in fam['colours']}
for k,v in sorted(hexmap.items()):
    c=names.get(k)
    print(k, sorted(v), '->', (c['color_family'],c['swatch_hex']) if c else 'NOT IN FAMILY FILE')
# names with hex in file not in map
for n,c in names.items():
    if c['swatch_hex'] and n not in hexmap: print('hex in file but not map:', n, c['swatch_hex'])
# case-insensitive matches
low={k.lower():k for k in hexmap}
for n,c in names.items():
    if not c['swatch_hex'] and n.lower() in low: print('case match missed', n, low[n.lower()])
