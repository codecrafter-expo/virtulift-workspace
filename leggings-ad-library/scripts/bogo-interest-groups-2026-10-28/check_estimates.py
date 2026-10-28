import json
from research import get, account, OUT
groups=json.loads((OUT/'audience-estimates.json').read_text())
checks={}
for name,g in [('leggings',groups[0]),('pilates',groups[3])]:
    spec=dict(g['targeting_spec'],targeting_automation={'advantage_audience':0},publisher_platforms=['facebook','instagram'])
    checks[name]={'spec':spec,'result':get(account+'/reachestimate',{'targeting_spec':json.dumps(spec)})}
spec={'geo_locations':{'countries':['US']},'age_min':18,'age_max':65,'genders':[2],'targeting_automation':{'advantage_audience':0},'publisher_platforms':['facebook','instagram']}
checks['broad']={'spec':spec,'result':get(account+'/reachestimate',{'targeting_spec':json.dumps(spec)})}
(OUT/'estimate-checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
print(json.dumps(checks))
