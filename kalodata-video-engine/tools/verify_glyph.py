"""Re-run the finder on the RENDER, at the places the mark was, and compare."""
import json, subprocess, sys, cv2, os
sys.path.insert(0,'.')
import glyph_find as GF
acc=json.load(open('accept.json'))
rows=[]
for v,idx in acc.items():
    d=json.load(open('find/%s.json'%v))
    pts=[]
    for i in idx:
        pts += d['tracks'][i]['pts']
    pts.sort(key=lambda p:-p['ncc'])
    probe=pts[:25]
    capo=cv2.VideoCapture('../videos/%s.mp4'%v); capc=cv2.VideoCapture('clean/%s.mp4'%v)
    worst_before=0.0; worst_after=0.0; wf=None
    for p in probe:
        for cap,which in ((capo,'b'),(capc,'a')):
            cap.set(cv2.CAP_PROP_POS_FRAMES,p['f']); ok,img=cap.read()
            if not ok: continue
            R=46
            sub=img[max(0,p['y']-R):p['y']+R, max(0,p['x']-R):p['x']+R]
            if sub.size==0: continue
            c=GF.dense(sub, thresh=0.0, topn=1)
            s=c[0]['ncc'] if c else 0.0
            if which=='b': worst_before=max(worst_before,s)
            else:
                if s>worst_after: worst_after, wf = s, p['f']
    capo.release(); capc.release()
    rows.append({'video':v,'before':round(worst_before,3),'after':round(worst_after,3),'worst_frame':wf})
    print('%-22s  before %.3f -> after %.3f   %s'%(v,worst_before,worst_after,
          'OK' if worst_after < 0.55 else '*** STILL MATCHING at f%s ***'%wf), flush=True)
json.dump(rows,open('verify_glyph.json','w'),indent=1)
bad=[r for r in rows if r['after']>=0.55]
print('\n%d of %d below 0.55 at the old glyph spots'%(len(rows)-len(bad),len(rows)))
