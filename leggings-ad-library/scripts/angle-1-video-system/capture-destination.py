"""Read-only destination/terms check; every storefront request is bot tagged."""
from pathlib import Path
import sys, json, urllib.request, concurrent.futures
from datetime import datetime, timezone
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / '.audit/python-deps'))
from bs4 import BeautifulSoup
OUT=Path(__file__).resolve().parent / 'destination-check'
OUT.mkdir(exist_ok=True)
BASE='https://celestelamour.com'
HANDLE='ultrasculpt-high-waisted-tummy-control-leggings-v3-0'
UA='Mozilla/5.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'
URLS={'product':f'{BASE}/products/{HANDLE}', 'product-data':f'{BASE}/products/{HANDLE}.js','shipping':f'{BASE}/policies/shipping-policy','returns':f'{BASE}/policies/refund-policy'}
def capture(item):
 name,url=item
 try:
  req=urllib.request.Request(url,headers={'User-Agent':UA})
  with urllib.request.urlopen(req,timeout=45) as resp: raw=resp.read(); status=resp.status
  if name=='product-data':
   data=json.loads(raw)
   result={k:data.get(k) for k in ['id','title','handle','price','options']}
   result['variants']=[{k:v.get(k) for k in ['id','title','available','price']} for v in data.get('variants',[])]
   (OUT/(name+'.json')).write_text(json.dumps(result,indent=2),encoding='utf-8',newline='\n')
  else:
   soup=BeautifulSoup(raw,'html.parser')
   for el in soup(['script','style','svg','noscript']):el.decompose()
   content=(soup.find('main') or soup).get_text('\n',strip=True)
   (OUT/(name+'.txt')).write_text(content,encoding='utf-8',newline='\n')
  return {'name':name,'url':url,'status':status,'bytes':len(raw)}
 except Exception as e:return {'name':name,'url':url,'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex: records=list(ex.map(capture,URLS.items()))
receipt={'capturedAt':datetime.now(timezone.utc).isoformat(),'userAgent':UA,'records':records}
(OUT/'receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8',newline='\n')
print(json.dumps(receipt))
