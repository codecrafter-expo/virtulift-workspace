import json, sys
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open('shopify_filters/store_snapshot/store_audit_raw.json', encoding='utf-8'))
print(type(d))
if isinstance(d, dict):
    for k,v in d.items():
        print(k, type(v), (len(v) if hasattr(v,'__len__') else v))
def show(o, depth=0, maxd=3):
    if depth>maxd: return
    if isinstance(o, dict):
        for k,v in list(o.items())[:40]:
            s = json.dumps(v, ensure_ascii=False)
            print('  '*depth + k, ':', s[:200])
