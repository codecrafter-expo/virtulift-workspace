import json,sys,re
sys.stdout.reconfigure(encoding='utf-8')
names=[x['colour_name'] for x in json.load(open('shopify_filters/work/celeste_colour_names.json',encoding='utf-8'))]
found={}   # name -> set of hex
keys=set()
def walk(o,ctx=None):
    if isinstance(o,dict):
        if 'namespace' in o and 'key' in o and isinstance(o.get('value'),str):
            v=o['value']
            if '#' in v:
                keys.add((o['namespace'],o['key']))
                try:
                    j=json.loads(v)
                    if isinstance(j,dict):
                        for k,h in j.items():
                            if isinstance(h,str) and re.match(r'^#?[0-9A-Fa-f]{6}$',h.strip()):
                                found.setdefault(k,set()).add(h.upper())
                except Exception:
                    pass
        for v in o.values(): walk(v)
    elif isinstance(o,list):
        for v in o: walk(v)
for f in ['shopify_filters/store_snapshot/store_audit_raw.json','shopify_filters/store_snapshot/leggings_detail_raw.json']:
    walk(json.load(open(f,encoding='utf-8')))
print('metafield keys with #:',keys)
missing=[n for n in names if n not in found]
print('found',len([n for n in names if n in found]),'missing',len(missing))
for n in names:
    print(n,'->',sorted(found.get(n,[])))
print('MISSING:',missing)
json.dump({n:sorted(found[n]) for n in names if n in found},open('_agent_scratch/colour_families/hex_map.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
