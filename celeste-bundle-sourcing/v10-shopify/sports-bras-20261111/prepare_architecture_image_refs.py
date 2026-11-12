import json
import urllib.request
from pathlib import Path

root = Path(__file__).resolve().parent
evidence = json.loads((root/'research/supplier-evidence.json').read_text())
targets = {'colony-blue':'Black+grey+colony Blue','dark-blue':'Black+grey+dark Blue','plum-red':'Black+grey+plum Red','quetzal-green':'Black+grey+quetzal Green'}
out = root/'images/references'
out.mkdir(parents=True, exist_ok=True)
for slug, pack in targets.items():
    data = next(p for p in evidence['packs'] if p['pack']==pack)
    dest = out/(slug+'-pack.jpg')
    req = urllib.request.Request(data['heroUrl'],headers={'User-Agent':'Mozilla/5.0'})
    dest.write_bytes(urllib.request.urlopen(req,timeout=30).read())
    print(slug, dest.stat().st_size)
