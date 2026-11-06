"""Copy the approved existing black walking image byte-for-byte to a Shopify staging target."""
from pathlib import Path
import hashlib,json,requests
ROOT=Path(__file__).resolve().parent
source=ROOT.parent/'offer-v3-bundles/assets/gallery/black/walking.png'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='39af31c2016c220685a83e1eb881cce65e2eaa5fedce03bf25549408eda8a90d'
target=json.loads((ROOT/'upload.private.json').read_text())
assert 'shopify' in target['url'] or 'googleapis.com' in target['url']
with source.open('rb') as stream:
    response=requests.post(target['url'],data=[(p['name'],p['value']) for p in target['parameters']],files={'file':(source.name,stream,'image/png')},timeout=90)
    response.raise_for_status()
print('Approved walking image uploaded unchanged; HTTP',response.status_code)
