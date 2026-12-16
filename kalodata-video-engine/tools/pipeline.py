"""The de-brand detection pipeline for a list of videos, end to end.

Sweep every frame with no cap, crop each chain, score it against the confirmed marks,
group the chains into things, and lay the groups out on review sheets. What comes out is
a stack of sheets for a person to judge -- the pipeline decides nothing about what is a
logo. The caps that used to live in these steps (five-frame sampling, topn 8, 60 chains,
10 tracks, 110 frames) are each one of the reasons the logo shipped.

  python pipeline.py <ids.json> <tag> [workers] [src_dir]

writes sweep_<tag>/, crops_<tag>/, mf_<tag>.json, groups_<tag>.json, sheets_<tag>/.
Resumable: anything already written is skipped.

src_dir defaults to ../videos. Pass `clean` to run this same pipeline over the RENDERS,
which is how a paint is checked: the render goes through the detector the original went
through, is grouped the same way and laid out on the same sheets, and a person looks. The
painter's own count of edited frames is not evidence -- it counts what the painter
decided, not what is on screen -- and a separate, gentler checker is how a miss gets
called clean. Same pipeline, same eye, or it is not a check.
"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from srcvid import video_path

ids = json.load(open(sys.argv[1]))
TAG = sys.argv[2]
W = int(sys.argv[3]) if len(sys.argv) > 3 else 4
SRC = sys.argv[4] if len(sys.argv) > 4 else '../videos'
SW, CR = 'sweep_' + TAG, 'crops_' + TAG
MF, GR, SH = 'mf_%s.json' % TAG, 'groups_%s.json' % TAG, 'sheets_' + TAG
for d in (SW, CR, SH):
    os.makedirs(d, exist_ok=True)

def sweep(v):
    if os.path.exists('%s/%s.json' % (SW, v)):
        return
    r = subprocess.run([sys.executable, 'glyph_sweep.py', '--video', video_path(v) if SRC == '../videos' else '%s/%s.mp4' % (SRC, v),
                        '--out', '%s/%s.json' % (SW, v)], capture_output=True, text=True)
    try:
        n = len(json.load(open('%s/%s.json' % (SW, v)))['tracks'])
    except Exception:
        n = -1
    print('sweep', v, n, r.stderr.strip()[-120:], flush=True)

def crops(v):
    if os.path.exists('%s/%s.npz' % (CR, v)):
        return
    r = subprocess.run([sys.executable, 'chain_crops.py', v, SW, SRC, CR],
                       capture_output=True, text=True)
    print('crops', v, r.stdout.strip() or r.stderr.strip()[-120:], flush=True)

print('videos', len(ids), 'tag', TAG, flush=True)
with ThreadPoolExecutor(W) as ex:
    list(ex.map(sweep, ids))
print('SWEPT', flush=True)
with ThreadPoolExecutor(W) as ex:
    list(ex.map(crops, ids))
print('CROPPED', flush=True)

# score against the exemplars cut from the frames a person judged
import numpy as np, mfilter as M
bk = {}
for f in sorted(os.listdir('bank')):
    if f.endswith('.npz'):
        z = np.load('bank/' + f)
        bk[f[:-4]] = [u for u in (M.unit(c) for c in z['crops']) if u is not None]
sc = M.scorer(bk)
mf = {}
for v in ids:
    z = np.load('%s/%s.npz' % (CR, v))
    cr, got = z['crops'], z['got']
    mf[v] = {str(j): round(sc(cr[j]), 1) for j in range(len(cr))
             if got[j] and M.unit(cr[j]) is not None}
json.dump(mf, open(MF, 'w'))
print('SCORED exemplars', sum(len(x) for x in bk.values()), flush=True)

import groups as G
allg = {}
for v in ids:
    tr = json.load(open('%s/%s.json' % (SW, v)))['tracks']
    keep = {j for j, ch in enumerate(tr) if max(p['ncc'] for p in ch['pts']) >= 0.66}
    gs = G.partition(tr, keep)
    s = lambda j: mf[v].get(str(j), 0.0)
    gs = sorted([sorted(g, key=lambda j: -s(j)) for g in gs], key=lambda g: -s(g[0]))
    allg[v] = gs
    print('groups', v, len(keep), 'chains ->', len(gs), flush=True)
json.dump(allg, open(GR, 'w'))

import sheet4
pages = 0
for v in ids:
    pages += len(sheet4.build(v, GR, os.path.join(SH, v), CR, SW))
print('PIPELINEDONE tag %s pages %d' % (TAG, pages), flush=True)
