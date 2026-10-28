import cv2,numpy as np,json,subprocess,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
D=Path('video-logo-cleanup/batch2-review');B=Path(json.loads((D/'paths.json').read_text())['base']);src=D/'23-input-frozen.mp4';out=B/'renders/batch2_quality_v1/23_7636036148225264910_quality_v8.mp4'
A=[[(76,402,792),(80,410,792),(90,430,790),(100,471,790),(105,493,784),(110,475,785),(120,453,785),(124,450,786)],[(240,443,785),(245,424,784),(250,355,790),(256,260,797),(260,213,803),(265,201,803),(270,201,803),(274,180,804)],[(727,460,766),(730,454,767),(735,422,774),(740,350,781),(745,281,782),(750,240,780),(755,235,777),(760,240,774),(770,265,775),(775,268,775),(780,281,776),(785,306,773),(790,329,773),(795,333,776),(800,300,775),(805,243,774),(810,194,770),(815,157,767),(819,140,766)]]
A += [[(362,255,690),(365,238,685),(370,170,688),(380,158,678),(390,230,684),(400,260,682),(410,250,680),(420,244,682),(430,240,686),(440,224,690),(445,190,694),(450,158,696),(470,150,702),(489,150,705)],[(490,150,705),(500,152,705),(510,150,700),(520,150,695),(530,155,690),(540,162,688),(550,240,680),(560,278,672),(570,266,668),(580,268,668),(590,271,670),(600,272,669),(610,274,672),(620,271,673),(630,269,671),(640,271,670),(650,274,670),(660,278,673),(670,263,677),(680,216,674),(690,201,675),(700,189,679),(705,180,675)],[(900,210,695),(910,232,695),(920,273,695),(930,301,696),(938,300,696)]]

A += [[(835,195,690),(850,190,690),(865,210,700),(880,220,698),(899,200,698)]]
original=Path('C:/Users/keita/AppData/Local/Temp/claude/C--Users-keita-OneDrive-Desktop--claude-worktrees-remove-halara-videos-934527/741bef1c-4397-4618-8712-58664518e59a/scratchpad/kalo/videos/7636036148225264910.mp4')
sourcecap=cv2.VideoCapture(str(original));sourcecap.set(cv2.CAP_PROP_POS_FRAMES,849);restored={}
for nn in range(835,907):
 ok,frame=sourcecap.read();assert ok;restored[nn]=frame
sourcecap.release()
found=json.loads((D/'23-candidates.json').read_text());by={}
for r in found:by.setdefault(r[0],[]).append(r)
topby={r[0]:r for r in json.loads((D/'23-top-tracks.json').read_text())}
topby.update({r[0]:r for r in json.loads((D/'23-source-late-tracks.json').read_text())})
panel=Image.new('RGB',(720,1280));dr=ImageDraw.Draw(panel);dr.rectangle((69,120,651,244),fill=(30,27,32));font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',48)
for txt,y in [("L'Amour leggings without",158),('the scrunch & band',218)]:dr.text((360,y),txt,font=font,anchor='mm',fill='white')
pa=cv2.cvtColor(np.array(panel),cv2.COLOR_RGB2BGR)
cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','30','-i','-','-i',str(src),'-map','0:v','-map','1:a:0','-c:v','libx264','-threads','4','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(out)]
qa='--qa' in sys.argv;proc=None if qa else subprocess.Popen(cmd,stdin=subprocess.PIPE);c=cv2.VideoCapture(str(src));tiles=[];record=[];n=0
while True:
 ok,f=c.read()
 if not ok:break
 if n in restored:f=restored[n].copy()
 for aa in A:
  if aa[0][0]<=n<=aa[-1][0]:
   cx=int(np.interp(n,[r[0] for r in aa],[r[1] for r in aa]));cy=int(np.interp(n,[r[0] for r in aa],[r[2] for r in aa]));before=f[cy-25:cy+25,cx-35:cx+35].copy();mask=np.zeros((1280,720),np.uint8)
   for _,x,y,w,h,area in by.get(n,[]):
    if abs(x+w/2-cx)<(45 if 90<=n<=120 else 20) and abs(y+h/2-cy)<11:
     mask[y-3:y+h+3,x-3:x+w+3]=255
   if cy<740:
    mask[:]=0
    track=topby.get(n)
    if track and track[1]>.55 and not (835<=n<=840 or 934<=n<=938 or n==705):
     _,score,x,y,w,h,k=track
     g=cv2.cvtColor(f[y:y+h,x:x+w],cv2.COLOR_BGR2GRAY)
     local=(g>65).astype(np.uint8)*255
     local[:2]=0;local[-2:]=0;local[:,:1]=0;local[:,-1:]=0
     if k==1:local[-3:]=0
     mask[y:y+h,x:x+w]=local
     mask=cv2.dilate(mask,np.ones((3,3),np.uint8))
   if cy<740 and (n in [371,382,931] or 541<=n<=550 or 698<=n<=701):
    mask[:]=0
    manual=[r for r in by.get(n,[]) if (n==371 and r[1]==155 and r[2]==683) or (n==382 and r[1]==168 and r[2]==675) or (n==931 and r[1]==299 and r[2]==692) or (541<=n<=550 and 150<r[1]<280 and 670<r[2]<710) or (698<=n<=701 and r[1]==184 and 670<=r[2]<=678)]
    if n==544:manual=[[544,182,684,15,8,50]]
    for _,x,y,w,h,area in manual:
     g=cv2.cvtColor(f[y:y+h,x:x+w],cv2.COLOR_BGR2GRAY)
     mask[y:y+h,x:x+w]=(g>60).astype(np.uint8)*255
    mask=cv2.dilate(mask,np.ones((3,3),np.uint8))
   if cy<740 and not (436<=n<=553):mask=cv2.dilate(mask,np.ones((3,3),np.uint8))
   # Explicitly cover motion-blurred and hem-touching frames missed by blob detection.
   special={76:(393,787,2,5),77:(397,790,2,6),78:(401,790,2,7),79:(405,791,2,7),
   255:(282,795,16,7),256:(260,797,16,7),257:(240,800,15,7),
   272:(209,794,9,4),727:(459,766,3,6),728:(458,767,3,6),729:(457,767,4,6),
   757:(235,775,8,5),758:(239,777,8,4),769:(255,777,7,3),770:(264,776,7,4)}
   if n in special:
    xx,yy,rx,ry=special[n];cv2.ellipse(mask,(xx,yy),(rx,ry),0,0,360,255,-1)
   rectangles={243:(430,774,449,786),729:(449,756,460,769),771:(254,769,273,783),255:(258,788,291,804),256:(242,789,276,805),257:(228,791,261,808),272:(200,793,218,803),757:(228,772,246,782),758:(230,774,248,782),769:(246,775,267,781),770:(252,774,273,783)}
   if n in rectangles:
    x0,y0,x1,y1=rectangles[n];mask[y0:y1+1,x0:x1+1]=255
   if 122<=n<=124 or 240<=n<=242 or 273<=n<=274 or 759<=n<=768 or 816<=n<=819:mask[:]=0
   if n==928:
    mask[:]=0
    mask[690:698,291:297]=255
   if mask.any():
    # Match each affected fabric row using its immediate left/right texture.
    filled=f.astype(np.float32).copy()
    for yy in np.flatnonzero(mask.any(axis=1)):
     xs=np.flatnonzero(mask[yy]);left,right=xs[0],xs[-1]
     lv=np.median(f[yy,max(0,left-7):left],axis=0);rv=np.median(f[yy,right+1:right+8],axis=0)
     if n<=90 or 727<=n<=734:rv=lv
     if 810<=n<=819 or cy<740:lv=rv
     t=(xs-left+1)/(right-left+2)
     filled[yy,xs]=lv[None,:]*(1-t[:,None])+rv[None,:]*t[:,None]
     if cy<740 and n!=928:
      donor=f[max(0,cy-24):cy-8,max(0,cx-3):cx+28].reshape(-1,3)
      dark=donor[np.mean(donor,axis=1)<60]
      if len(dark):filled[yy,xs]=np.median(dark,axis=0)
    f=cv2.inpaint(f,mask,3,cv2.INPAINT_NS) if cy<740 and n!=928 else np.clip(filled,0,255).astype(np.uint8);record.append([n,int(np.count_nonzero(mask))])
   after=f[cy-25:cy+25,cx-35:cx+35];pair=np.concatenate([before,after],axis=1);tiles.append((n,Image.fromarray(cv2.cvtColor(pair,cv2.COLOR_BGR2RGB)).resize((280,100))))
 f[120:245,69:652]=pa[120:245,69:652];
 if not qa:proc.stdin.write(f.tobytes())
 if n==0:cv2.imwrite(str(D/'23-preview.jpg'),f)
 n+=1
if not qa:
 proc.stdin.close();assert proc.wait()==0
for start in range(0,len(tiles),48):
 s=Image.new('RGB',(1120,1500));draw=ImageDraw.Draw(s)
 for k,(nn,im) in enumerate(tiles[start:start+48]):
  x=k%4*280;y=k//4*125;s.paste(im,(x,y));draw.text((x,y+102),f'f{nn} before | after',fill='white')
 s.save(D/f'23-v8-repair-qa-{start}.jpg')
(D/'23-repair-record.json').write_text(json.dumps(record));print('rendered',n,'frames;',len(record),'repaired;',len(tiles),'QA frames',flush=True)
