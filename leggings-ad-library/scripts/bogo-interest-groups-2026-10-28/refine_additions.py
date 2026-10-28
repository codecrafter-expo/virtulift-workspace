import json
from research import get,OUT,account
search=json.loads((OUT/'meta-interest-search.json').read_text(encoding='utf-8'))
for q in ['Aerie','American Eagle Outfitters']:
    search[q]=get('search',{'type':'adinterest','q':q,'limit':10,'locale':'en_US'})
    print(q,[(i['id'],i['name']) for i in search[q].get('data',[])])
(OUT/'meta-interest-search.json').write_text(json.dumps(search,indent=2),encoding='utf-8')
base=json.loads((OUT/'audience-estimates.json').read_text(encoding='utf-8'))[0]['targeting_spec']
checks={}
for name in ['Aerobics','Cycling','Aerie','American Eagle Outfitters']:
    matches=[i for r in search.values() for i in r.get('data',[]) if i['name']==name]
    if not matches:continue
    spec=dict(base,flexible_spec=[{'interests':[{'id':matches[0]['id'],'name':name}]}])
    checks[name]={'spec':spec,'estimate':get(account+'/reachestimate',{'targeting_spec':json.dumps(spec)})}
    print(name,checks[name]['estimate'])
(OUT/'replacement-estimates.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
