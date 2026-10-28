exec(open('video-logo-cleanup/batch2-review/compare35.py').read().split('a=cv2.')[0])
b=cv2.VideoCapture(str(O))
for start in [100,124]:
 s=Image.new('RGB',(1200,1200));d=ImageDraw.Draw(s)
 for k,n in enumerate(range(start,min(start+24,148))):
  b.set(1,n+(20 if n>=128 else 0));ok,f=b.read();assert ok
  x=k%6*200;y=k//6*300;s.paste(Image.fromarray(cv2.cvtColor(f[440:640,200:400],cv2.COLOR_BGR2RGB)),(x,y));d.text((x,y+200),str(n),fill='white')
 s.save(D/f'35-original-window-{start}.jpg',quality=98)
