"""Sweep the RENDER, review it like an original, and only then call it done.

Bookkeeping is not evidence. The painter reports how many frames it edited; that number
is true whether or not the mark is still on screen, because it counts what the painter
decided, not what the picture shows. Every miss in this project was reported clean by
something that was counting its own intentions. So the render goes back through the same
per-frame detector the original went through, and the result is reviewed by eye.
"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ids = sys.argv[1].split(',')
src = sys.argv[2] if len(sys.argv) > 2 else 'rebuild'


def go(v):
    p = os.path.join(src, v + '.mp4')
    if not os.path.exists(p):
        print('MISSING', v, flush=True); return
    if not os.path.exists('sweep_r/' + v + '.json'):
        subprocess.run([sys.executable, 'glyph_sweep.py', '--video', p,
                        '--out', 'sweep_r/' + v + '.json'], check=True, capture_output=True)
    if not os.path.exists('crops_r/' + v + '.npz'):
        subprocess.run([sys.executable, 'chain_crops.py', v, 'sweep_r', src, 'crops_r'],
                       check=True, capture_output=True)
    print('done', v, flush=True)


with ThreadPoolExecutor(3) as ex:
    list(ex.map(go, ids))
print('RESWEEPDONE', flush=True)
