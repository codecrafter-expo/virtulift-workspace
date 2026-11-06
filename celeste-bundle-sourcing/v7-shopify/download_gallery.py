from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json, urllib.request
ROOT=Path(__file__).resolve().parent
import sys
rows=json.loads((ROOT/(sys.argv[1] if len(sys.argv)>1 else 'native-gallery.json')).read_text(encoding='utf-8'))
def fetch(row):
    target=ROOT/row['source'];target.parent.mkdir(exist_ok=True)
    req=urllib.request.Request(row['url'],headers={'User-Agent':'CelesteQAbot/1.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)'})
    with urllib.request.urlopen(req,timeout=60) as response:target.write_bytes(response.read())
    return row['id']
with ThreadPoolExecutor(max_workers=8) as pool:
    done=list(pool.map(fetch,rows))
print('Downloaded',len(done),'source photographs')
