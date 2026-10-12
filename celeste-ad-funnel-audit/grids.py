import json, subprocess, shutil, math
from pathlib import Path
FF=shutil.which('ffmpeg')
A=json.load(open('data/assets.json'))
OUT=Path('media/grids'); OUT.mkdir(parents=True,exist_ok=True)
items=[(k,e) for k,e in sorted(A.items(),key=lambda x:x[1]['rank']) if e.get('thumbfile')]
PER=12; COLS=4
index={}
for gi in range(0,len(items),PER):
    chunk=items[gi:gi+PER]; gnum=gi//PER+1
    g=OUT/f"grid_{gnum:02d}.jpg"
    index[g.name]=[k for k,_ in chunk]
    if g.exists(): continue
    ins=[]; filt=[]
    for j,(k,e) in enumerate(chunk):
        ins+=['-i',e['thumbfile']]
        filt.append(f"[{j}:v]scale=340:604:force_original_aspect_ratio=decrease,"
                    f"pad=340:604:(ow-iw)/2:(oh-ih)/2:white,"
                    f"drawbox=x=0:y=0:w=iw:h=ih:color=black:t=3[v{j}]")
    n=len(chunk); rows=math.ceil(n/COLS)
    layout='|'.join(f"{(j%COLS)*340}_{(j//COLS)*604}" for j in range(n))
    filt.append(''.join(f"[v{j}]" for j in range(n))+f"xstack=inputs={n}:layout={layout}:fill=white[out]")
    cmd=[FF,'-v','error']+ins+['-filter_complex',';'.join(filt),'-map','[out]','-frames:v','1','-q:v','3','-y',str(g)]
    r=subprocess.run(cmd,capture_output=True,text=True,timeout=300)
    if not g.exists(): print('FAIL',g.name,r.stderr[:200])
json.dump(index,open('data/grid_index.json','w'),indent=1)
print('grids:',len(list(OUT.glob('*.jpg'))))
for gn,ks in index.items():
    print(f"\n{gn}  (reading order: left->right, top->bottom, 4 per row)")
    for p,k in enumerate(ks):
        e=A[k]
        print(f"  [{p+1:2d}] {k}  ${e['spend']:7,.0f} {e['imp']:6,d}imp ctr={100*e['clicks']/e['imp'] if e['imp'] else 0:4.2f}% atc={e['atc']:3d} ic={e['ic']:2d} p={e['purch']:2d} roas={(e['rev']/e['spend'] if e['spend'] else 0):4.2f}x | {e['names'][0][:46]}")
