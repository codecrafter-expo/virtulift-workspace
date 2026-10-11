"""Cached, read-only ad discovery; uses the existing ignored Foreplay credential."""
import sys,json,requests,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'features-benefits-test'))
from research import key
p=argparse.ArgumentParser()
p.add_argument('query');p.add_argument('batch');p.add_argument('--minimum',type=int,default=0);p.add_argument('--maximum',type=int);p.add_argument('--order',default='longest_running');p.add_argument('--limit',type=int,default=100);p.add_argument('--cursor');p.add_argument('--niche');p.add_argument('--brand')
a=p.parse_args()
cached=ROOT/'raw'/f'{a.batch}.json'
if cached.exists():
 print(json.dumps({'batch':a.batch,'source':'local cache','path':str(cached)}));sys.exit(0)
params={'query':a.query,'display_format':'image','languages':'English','order':a.order,'limit':a.limit,'running_duration_min_days':a.minimum}
if a.maximum:params['running_duration_max_days']=a.maximum
if a.cursor:params['cursor']=a.cursor
if a.niche:params['niches']=a.niche
endpoint='/api/discovery/ads'
if a.brand:
 params.pop('query');params['brand_ids']=a.brand;endpoint='/api/brand/getAdsByBrandId'
r=requests.get('https://public.api.foreplay.co'+endpoint,params=params,headers={'Authorization':key()},timeout=60)
r.raise_for_status();data=r.json()
(ROOT/'raw').mkdir(exist_ok=True)
(ROOT/'raw'/f'{a.batch}.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'batch':a.batch,'query':a.query,'params':params,'metadata':data.get('metadata'),'remaining':r.headers.get('X-Credits-Remaining')}))
print([(x.get('name'),x.get('running_duration',{}).get('days')) for x in data.get('data',[])][:10])

