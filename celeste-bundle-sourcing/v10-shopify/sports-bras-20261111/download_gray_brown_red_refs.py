from pathlib import Path
from urllib.request import Request, urlopen
import json
base=Path(__file__).resolve().parent
out=base/'images/references'
out.mkdir(parents=True,exist_ok=True)
refs={
 'grey':'https://m.media-amazon.com/images/I/719LM9O8jiL._AC_SL1500_.jpg',
 'light-grey-brown':'https://m.media-amazon.com/images/I/810uL2PXcNL._AC_SL1500_.jpg',
 'red':'https://m.media-amazon.com/images/I/81NQ8Esd+mL._AC_SL1500_.jpg'}
for name,url in refs.items():
 path=out/(name+'-supplier.jpg')
 if not path.exists():
  path.write_bytes(urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read())
 print(str(path))
(out/'grey-brown-red-reference-sources.json').write_text(json.dumps(refs,indent=2)+'\n')
