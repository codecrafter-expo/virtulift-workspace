from PIL import Image,ImageOps,ImageDraw,ImageFont
import json,pathlib
root=pathlib.Path(r'C:/Users/keita/.codex/visualizations/2026/10/19/01a15611-a2d8-7491-a783-84dfef4fd3fc/leggings-phase-1-2/decision-dossier/ad-audit')
data=json.loads((root/'embedded-copy-zoom-inventory.json').read_text()); font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
for start in range(0,len(data),6):
 canvas=Image.new('RGB',(1800,1280),'white'); d=ImageDraw.Draw(canvas)
 for n,g in enumerate(data[start:start+6]):
  im=Image.open(g['path']).convert('RGB');im=ImageOps.contain(im,(590,590));x=n%3*600;y=n//3*640;canvas.paste(im,(x+(600-im.width)//2,y));d.text((x+4,y+600),str(start+n)+' '+str(g['fullIndex'])+' '+g['ad']+' card'+str(g['card']),font=font,fill='black')
 canvas.save(root/'full-resolution-sheets'/('zoom-%03d.jpg'%(start//6)),quality=97)
