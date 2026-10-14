"""User-authorized conventional fabric clone/heal; originals remain untouched."""
import json, hashlib
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parent
target=ROOT/'local-retouched'; target.mkdir(exist_ok=True)
previews=[]
for color in ['carbon','hot-fudge','grass-grey-green','evening-red']:
    key=color+'-photo-05'
    source=ROOT/'originals'/(key+'.png')
    original=cv2.imread(str(source))
    assert original.shape[:2]==(1856,1600)
    # Same photographed fabric pattern across these color versions. Sample a
    # neighboring unprinted waistband area, without touching any seams or skin.
    patch=original[400:490,607:717].copy()
    mask=np.zeros((90,110),dtype=np.uint8)
    cv2.ellipse(mask,(55,45),(43,33),-25,0,360,255,-1)
    # Match the local light gradient, then feather only the emblem-sized area.
    # A direct texture clone avoids retaining the destination emblem gradients.
    yy,xx=np.mgrid[:90,:110]
    design=np.stack([np.ones_like(xx),xx,yy],axis=-1).reshape(-1,3)
    target_patch=original[290:380,607:717].astype(float)
    border=(mask.ravel()==0)
    target_plane=design @ np.linalg.lstsq(design[border],target_patch.reshape(-1,3)[border],rcond=None)[0]
    source_plane=design @ np.linalg.lstsq(design,patch.reshape(-1,3).astype(float),rcond=None)[0]
    matched=np.clip(patch.astype(float)+(target_plane-source_plane).reshape(90,110,3),0,255)
    feather=cv2.GaussianBlur(mask,(13,13),2).astype(float)/255
    output=original.copy()
    output[290:380,607:717]=np.rint(matched*feather[:,:,None]+target_patch*(1-feather[:,:,None])).astype(np.uint8)
    fullmask=np.zeros(original.shape[:2],dtype=np.uint8)
    fullmask[290:380,607:717]=(feather>0)*255
    output[fullmask==0]=original[fullmask==0]
    changed=np.any(output!=original,axis=2)
    assert not np.any(changed[fullmask==0])
    dest=target/(key+'-desktop.png')
    cv2.imwrite(str(dest),output)
    record={'key':key+'-desktop','baseKey':key,'generatedPath':str(dest),'method':'Local fabric clone with matched light gradient and feathered edge; logo area only','source':str(source),'sourceSha256':hashlib.sha256(source.read_bytes()).hexdigest(),'changedPixels':int(changed.sum()),'maskBounds':[607,290,717,380]}
    (ROOT/'records-desktop'/(key+'-desktop.json')).write_text(json.dumps(record,indent=2))
    left=Image.fromarray(cv2.cvtColor(original[240:440,530:790],cv2.COLOR_BGR2RGB))
    right=Image.fromarray(cv2.cvtColor(output[240:440,530:790],cv2.COLOR_BGR2RGB))
    previews.append((color,left,right))
    if color=='evening-red':
        # Square detail framing retains the full waistband, side seam and upper
        # thigh detail; the bottom 256px of the portrait is outside this crop.
        square=target/(key+'-mobile.png')
        cv2.imwrite(str(square),output[:1600,:1600])
        mobile={**record,'key':key,'generatedPath':str(square),'method':'Local logo retouch, then top-aligned 1600px square detail crop','crop':[0,0,1600,1600]}
        (ROOT/'records-logo-free'/(key+'.json')).write_text(json.dumps(mobile,indent=2))
sheet=Image.new('RGB',(540,230*len(previews)),'white'); draw=ImageDraw.Draw(sheet)
for i,(color,before,after) in enumerate(previews):
    y=i*230; draw.text((8,y+4),color+' - original / repaired',fill='black')
    sheet.paste(before,(0,y+25));sheet.paste(after,(280,y+25))
sheet.save(ROOT/'retouch-review.png')
print('Repaired four portrait emblems; prepared one square mobile detail photo.')
