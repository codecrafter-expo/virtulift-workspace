from PIL import Image,ImageDraw,ImageFont
import json,pathlib
root=pathlib.Path(r'C:/Users/keita/.codex/visualizations/2026/10/19/01a15611-a2d8-7491-a783-84dfef4fd3fc/leggings-phase-1-2/decision-dossier/ad-audit')
data=json.loads((root/'full-resolution-inventory.json').read_text())
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
for start in range(138,len(data),4):
 batch=data[start:start+4]; ims=[Image.open(x['path']).convert('RGB') for x in batch]; h=sum(im.height+30 for im in ims); canvas=Image.new('RGB',(1100,h),'white'); d=ImageDraw.Draw(canvas); y=0
 for g,im in zip(batch,ims):
  canvas.paste(im,(0,y));y+=im.height;d.text((0,y),str(g['index'])+' '+','.join(a['code']+':'+a['brand'] for a in g['adReferences']),fill='black',font=font);y+=30
 canvas.save(root/'full-resolution-sheets'/('strip-full-%03d.jpg'%((start-138)//4)),quality=96)
