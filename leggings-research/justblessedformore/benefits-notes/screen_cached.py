"""Make contact sheets from locally saved images; never uses the API."""
import json,sys,collections
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent.parent
LIB=ROOT/'ad-library'; OUT=LIB/'review'; OUT.mkdir(exist_ok=True)
rows=json.loads((LIB/'index.json').read_text(encoding='utf-8'))
excluded={'FIERCEPULSE','Fanka','Ionix Labs','LSKD','Ryderwear'}
counts=collections.Counter();picked=[]
for r in sorted(rows,key=lambda r:r['ad'].get('running_duration',{}).get('days',0),reverse=True):
 a=r['ad'];name=a.get('name','')
 if not r['saved_image'] or name in excluded or a.get('running_duration',{}).get('days',0)<60 or 'legging' not in str(a).lower():continue
 if counts[name]>=4:continue
 counts[name]+=1;picked.append(r)
(OUT/'diverse.json').write_text(json.dumps(picked,ensure_ascii=False,indent=2),encoding='utf-8')
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
for offset in range(0,len(picked),20):
 sheet=Image.new('RGB',(1800,1950),'#eee');d=ImageDraw.Draw(sheet)
 for j,r in enumerate(picked[offset:offset+20]):
  a=r['ad'];x,y=j%5*360,j//5*485;im=Image.open(LIB/r['saved_image']).convert('RGB');im.thumbnail((350,435));sheet.paste(im,(x+(360-im.width)//2,y))
  d.text((x+3,y+440),f"{offset+j+1:03d} {a['name']}"[:34],font=font,fill='black');d.text((x+3,y+464),f"{a.get('running_duration',{}).get('days')} days",font=font,fill='black')
 sheet.save(OUT/f'diverse-{offset//20+1}.jpg')
print(len(picked),'cached images',len(counts),'brands')
