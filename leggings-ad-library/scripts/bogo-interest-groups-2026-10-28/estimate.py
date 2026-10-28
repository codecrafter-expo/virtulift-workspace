import json
from research import get, account, OUT

spec = {'geo_locations': {'countries':['US']}, 'age_min':18, 'age_max':65, 'genders':[2], 'flexible_spec':[{'interests':[{'id':'6003478942057','name':'Leggings'}]}], 'targeting_optimization':'none'}
result = get(account + '/reachestimate', {'targeting_spec':json.dumps(spec)})
print(json.dumps({'endpoint':'reachestimate','result':result}))
(OUT/'reach-probe.json').write_text(json.dumps({'targeting_spec':spec,'result':result},indent=2),encoding='utf-8')
if 'error' in result:
    result = get(account + '/delivery_estimate', {'targeting_spec':json.dumps(spec),'optimization_goal':'REACH'})
    print(json.dumps({'endpoint':'delivery_estimate','result':result}))
    (OUT/'delivery-probe.json').write_text(json.dumps({'targeting_spec':spec,'result':result},indent=2),encoding='utf-8')
