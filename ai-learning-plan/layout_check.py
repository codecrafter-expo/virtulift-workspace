"""python layout_check.py [pdf ...]  ->  text that overlaps, leaves the page, or is crossed by a box edge or rule."""
import sys, numpy as np, pymupdf
from concurrent.futures import ProcessPoolExecutor
ALL=['1-daily-planner.pdf','2-weekly-calendar.pdf','3-monthly-and-90-day-map.pdf']
def scan(job):
    f,a,b=job; doc=pymupdf.open(f); out=[]
    for n in range(a,min(b,len(doc))):
        p=doc[n]; W,H=p.rect.width,p.rect.height; ws=p.get_text('words'); T=[x[4] for x in ws]; w=np.array([x[:4] for x in ws]); R=[]
        near=(w[:,0]<18)|(w[:,1]<14)|(w[:,2]>W-18)|(w[:,3]>H-14); R+=[('near page edge',T[i]) for i in np.where(near)[0]]
        h=w[:,3]-w[:,1]; c=w.copy(); c[:,1]+=h*.27; c[:,3]-=h*.27                      # core of each word, without line spacing
        ox=np.minimum(c[:,None,2],c[None,:,2])-np.maximum(c[:,None,0],c[None,:,0]); oy=np.minimum(c[:,None,3],c[None,:,3])-np.maximum(c[:,None,1],c[None,:,1])
        R+=[('overlap',T[i],T[j]) for i,j in zip(*np.where(np.triu((ox>1)&(oy>.8),1)))]
        E=[]                                                                          # every edge as (x0,y0,x1,y1)
        for d in p.get_drawings():
            r=d['rect']; g=d.get('fill'); thin=min(r.width,r.height)<2
            if max(r.width,r.height)<30: continue
            if thin: E.append((r.x0,(r.y0+r.y1)/2,r.x1,(r.y0+r.y1)/2) if r.width>r.height else ((r.x0+r.x1)/2,r.y0,(r.x0+r.x1)/2,r.y1))
            elif g!=(1.,1.,1.): E+=[(r.x0,r.y0,r.x1,r.y0),(r.x0,r.y1,r.x1,r.y1),(r.x0,r.y0,r.x0,r.y1),(r.x1,r.y0,r.x1,r.y1)]
        struck='Every video' in p.get_text()[:400]
        if E:
            e=np.unique(np.round(np.array(E),1),axis=0)[:,None,:]
            hz=np.abs(e[...,1]-e[...,3])<.2
            hit=hz&(np.minimum(e[...,2],c[:,2])-np.maximum(e[...,0],c[:,0])>1)&(e[...,1]>c[:,1]+.5)&(e[...,1]<c[:,3]-.5)
            vt=~hz&(np.minimum(e[...,3],c[:,3])-np.maximum(e[...,1],c[:,1])>1)&(e[...,0]>w[:,0]+.8)&(e[...,0]<w[:,2]-.8)
            if not struck: R+=[('line through',T[j]) for j in np.unique(np.where(hit)[1])]
            R+=[('box side through',T[j]) for j in np.unique(np.where(vt)[1])]
        out.append((f,n+1,sorted(set(R))))
    return out
if __name__=='__main__':
    fs=sys.argv[1:] or ALL; jobs=[(f,a,a+16) for f in fs for a in range(0,len(pymupdf.open(f)),16)]
    with ProcessPoolExecutor(4) as ex: res=[x for r in ex.map(scan,jobs) for x in r]
    bad=[x for x in res if x[2]]
    for f,n,R in bad: print(f,'page',n,len(R),'problems:',R[:5])
    print(len(res),'pages checked,',len(bad),'with problems'); sys.exit(bool(bad))
