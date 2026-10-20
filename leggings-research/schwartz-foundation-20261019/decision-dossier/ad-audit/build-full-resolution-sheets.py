from PIL import Image, ImageOps, ImageDraw, ImageFont
import json,pathlib
root=pathlib.Path(r'C:/Users/keita/.codex/visualizations/2026/10/19/01a15611-a2d8-7491-a783-84dfef4fd3fc/leggings-phase-1-2/decision-dossier/ad-audit')
media=pathlib.Path(r'C:/Users/keita/OneDrive/Desktop/leggings-ad-library/img/full')
data=json.loads((root/'full-resolution-inventory.json').read_text())
out=root/'full-resolution-sheets';out.mkdir(exist_ok=True)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22)
metas=[]
for start in range(0,len(data),6):
 canvas=Image.new('RGB',(1800,1280),'white');draw=ImageDraw.Draw(canvas)
 for n,g in enumerate(data[start:start+6]):
  im=Image.open(media/g['file']).convert('RGB');w,h=im.size
  metas.append({'index':g['index'],'file':g['file'],'width':w,'height':h})
  im=ImageOps.contain(im,(596,596));x=n%3*600;y=n//3*640;canvas.paste(im,(x+(600-im.width)//2,y))
  label=str(g['index'])+' '+','.join(a['code']+':'+a['brand'] for a in g['adReferences'])
  draw.text((x+4,y+600),label[:46],fill='black',font=font)
 canvas.save(out/('full-%03d.jpg'%(start//6)),quality=96)
(root/'full-resolution-dimensions.json').write_text(json.dumps(metas,indent=2))
print(len(data))
