from pathlib import Path
import json, math
from PIL import Image, ImageOps, ImageDraw, ImageFont
D=Path(__file__).resolve().parent;B=D.parent.parent;A=B/'review-archive'
m=json.loads((A/'media-download-manifest.json').read_text())
v=json.loads((D/'visual-review.json').read_text())
seen={p['sha256'] for p in v['photos']}
pending=[]
for a in m['assets']:
    if a.get('fileDownloaded') and a.get('mediaType')=='high_resolution_as_labeled_in_capture':
        p=a['versions'][0]
        if p['sha256'] not in seen: pending.append(dict(p,url=a['url'],reviewIds=a['reviewIds']))
out=D/'final-sheets';out.mkdir(exist_ok=True)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',14)
for start in range(0,len(pending),16):
    items=pending[start:start+16];im=Image.new('RGB',(1280,1400),'#f3f3ed');draw=ImageDraw.Draw(im)
    for j,p in enumerate(items):
        x=(j%4)*320;y=(j//4)*350
        photo=Image.open(A/p['file']).convert('RGB');photo.thumbnail((310,310))
        im.paste(photo,(x+(320-photo.width)//2,y))
        draw.text((x+5,y+313),str(start+j)+' '+p['reviewIds'][0],font=font,fill='black')
        draw.text((x+5,y+332),str(p['width'])+' x '+str(p['height']),font=font,fill='black')
    im.save(out/f'{start//16:02}.jpg',quality=92)
(D/'final-photo-index.json').write_text(json.dumps(pending,indent=2))
print({'remainingPhotos':len(pending),'sheets':math.ceil(len(pending)/16)})
