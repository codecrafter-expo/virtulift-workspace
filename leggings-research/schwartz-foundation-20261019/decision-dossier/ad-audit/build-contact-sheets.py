from PIL import Image, ImageOps, ImageDraw, ImageFont
import json, pathlib
root=pathlib.Path(r'C:\Users\keita\.codex\visualizations\2026\10\19\01a15611-a2d8-7491-a783-84dfef4fd3fc\leggings-phase-1-2\decision-dossier\ad-audit')
media=pathlib.Path(r'C:\Users\keita\OneDrive\Desktop\leggings-ad-library\img\thumb')
data=json.loads((root/'visual-review-map.json').read_text(encoding='utf-8'))
out=root/'contact-sheets'
out.mkdir(exist_ok=True)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',16)
small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',12)
sheets=[]
for start in range(0,len(data),40):
    batch=data[start:start+40]
    canvas=Image.new('RGB',(1200,2160),'#ffffff')
    draw=ImageDraw.Draw(canvas)
    for n,g in enumerate(batch):
        x=(n%5)*240; y=(n//5)*270
        im=Image.open(media/g['files'][0]).convert('RGB')
        im=ImageOps.contain(im,(236,236))
        canvas.paste(im,(x+(240-im.width)//2,y))
        label=f"{g['index']:04d} | "+', '.join(dict.fromkeys(r['brand'] for r in g['adReferences']))
        draw.text((x+3,y+239),label[:30],fill='#111111',font=font)
        draw.text((x+3,y+258),', '.join(r['code'] for r in g['adReferences'])[:35],fill='#333333',font=small)
    name=f'sheet-{start//40:03d}.jpg'
    canvas.save(out/name,quality=92)
    sheets.append({'sheet':name,'indices':[x['index'] for x in batch]})
(root/'contact-sheet-index.json').write_text(json.dumps(sheets,indent=2),encoding='utf-8')
print(json.dumps({'images':len(data),'sheets':len(sheets)}))
