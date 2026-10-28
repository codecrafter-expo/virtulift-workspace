import json
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
from research import get, account, OUT

groups=json.loads((OUT/'groups.json').read_text())
search=json.loads((OUT/'meta-interest-search.json').read_text())
lookup={i['name']:i for r in search.values() for i in r.get('data',[])}

def estimate(g):
    interests=[{'id':lookup[n]['id'],'name':n} for n in g['interests']]
    spec={'geo_locations':{'countries':['US']},'age_min':18,'age_max':65,'genders':[2],'flexible_spec':[{'interests':interests}],'targeting_optimization':'none','targeting_automation':{'advantage_audience':0},'publisher_platforms':['facebook','instagram']}
    result=get(account+'/reachestimate',{'targeting_spec':json.dumps(spec)})
    return dict(g,interest_records=interests,targeting_spec=spec,estimate=result,fetched_at_utc=datetime.now(timezone.utc).isoformat())

with ThreadPoolExecutor(max_workers=3) as pool:
    results=list(pool.map(estimate,groups))
(OUT/'audience-estimates.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
for r in results:
    print(r['id'],r['name'],json.dumps(r['estimate']))
