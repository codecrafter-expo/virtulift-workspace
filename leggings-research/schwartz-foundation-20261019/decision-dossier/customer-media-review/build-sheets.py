import json,math
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFont
base=Path(__file__).parent
items=json.loads((base/'photo-index.json').read_text('utf8'))
out=base/'contact-sheets';out.mkdir(exist_ok=True)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
for si in range(math.ceil(len(items)/9)):
 sheet=Image.new('RGB',(1110,1560),'white');draw=ImageDraw.Draw(sheet)
 for j,item in enumerate(items[si*9:si*9+9]):
  x=(j%3)*370;y=(j//3)*520
  im=Image.open(item['file']).convert('RGB');im.thumbnail((360,465))
  sheet.paste(im,(x+(360-im.width)//2,y))
  draw.text((x+4,y+468),str(item['index'])+' | '+','.join(item['reviewIds'])[:30],font=font,fill='black')
  draw.text((x+4,y+490),str(item['width'])+'x'+str(item['height']),font=font,fill='black')
 sheet.save(out/('sheet-%03d.jpg'%si),quality=94)
print(json.dumps({'photos':len(items),'sheets':math.ceil(len(items)/9)}))
