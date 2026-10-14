from pathlib import Path
import requests,json,concurrent.futures
ROOT=Path(__file__).resolve().parent
BASE='https://leggings-ad-library.vercel.app/'
URL='https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95?preview_theme_id=146337497139&view=simple-bogo'
UA='Mozilla/5.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'
def fetch(name):
 r=requests.get(BASE+'data/'+name+'.json',timeout=60);r.raise_for_status();(ROOT/(name+'.json')).write_text(r.text,encoding='utf-8');return name,r.json()
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool: data=dict(pool.map(fetch,['ads','top10','meta']))
 r=requests.get(URL,headers={'User-Agent':UA},timeout=60);r.raise_for_status();(ROOT/'landing-current.html').write_text(r.text,encoding='utf-8')
 print('saved data and bot-labeled landing page',r.status_code)
 print(json.dumps({k:v for k,v in list(data['ads'].items())[:1]},ensure_ascii=False,indent=2))
 print(json.dumps(list(data['top10'].items())[:1],ensure_ascii=False,indent=2)[:7000])
