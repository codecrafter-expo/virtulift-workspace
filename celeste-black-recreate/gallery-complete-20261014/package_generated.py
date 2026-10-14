"""Copy generated deliverables into the workspace and verify true square dimensions."""
import json, shutil, hashlib
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent
manifest=[]
for record in sorted((ROOT/'records').glob('*.json')):
    j=json.loads(record.read_text(encoding='utf-8'))
    p=ROOT/'square'/(j['key']+'.png')
    shutil.copyfile(j['generatedPath'],p)
    with Image.open(p) as im:
        assert im.width==im.height and im.width>=1024,(p,im.size)
        if 'A' in im.getbands(): assert im.getchannel('A').getextrema()==(255,255),p
        dimensions=list(im.size)
    manifest.append({**j,'file':str(p),'dimensions':dimensions,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(ROOT/'generated-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print('Packaged',len(manifest),'opaque square images')
