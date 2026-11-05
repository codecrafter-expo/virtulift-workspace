from pathlib import Path
import json, shutil
r=Path(__file__).parent
for j in json.loads((r/'gallery-completed.json').read_text()):
 p=r/j['output'];p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(j['generated'],p)
print('Restored gallery assets')
