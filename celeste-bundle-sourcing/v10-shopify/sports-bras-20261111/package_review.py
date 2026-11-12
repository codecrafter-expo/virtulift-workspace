from pathlib import Path
import json, zipfile
base=Path(__file__).resolve().parent
files=json.loads((base/'backup-files.json').read_text())
extras=['images/individual/black.png','images/individual/blue.jpg','images/individual/green.png','images/individual/colony-blue.png']
extras += [str(p.relative_to(base)).replace('\\','/') for p in (base/'qa-local').glob('*.png')]
target=base.parent/'sports-bras-draft-review-20261111.zip'
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
 for f in files+extras:
  p=base/f
  if p.is_file(): z.write(p,'sports-bras-20261111/'+f)
print(json.dumps({'zip':str(target),'files':len(files+extras),'bytes':target.stat().st_size}))
