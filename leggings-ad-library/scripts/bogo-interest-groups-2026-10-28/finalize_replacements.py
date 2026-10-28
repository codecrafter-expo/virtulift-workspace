import json
from datetime import datetime,timezone
from research import get,OUT,account
groups=json.loads((OUT/'groups.json').read_text(encoding='utf-8'))
search=json.loads((OUT/'meta-interest-search.json').read_text(encoding='utf-8'))
lookup={i['name']:i for r in search.values() for i in r.get('data',[])}
results=json.loads((OUT/'audience-estimates.json').read_text(encoding='utf-8'))
for index in [15,20]:
    g=groups[index]
    interests=[{'id':lookup[n]['id'],'name':n} for n in g['interests']]
    spec=dict(results[index]['targeting_spec'],flexible_spec=[{'interests':interests}])
    result=get(account+'/reachestimate',{'targeting_spec':json.dumps(spec)})
    results[index]=dict(g,interest_records=interests,targeting_spec=spec,estimate=result,fetched_at_utc=datetime.now(timezone.utc).isoformat())
    print(g['name'],result)
assert all(g['estimate'].get('data',{}).get('estimate_ready') for g in results)
assert all(g['estimate']['data']['users_lower_bound']>=1000000 for g in results)
(OUT/'audience-estimates.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
