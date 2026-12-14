"""Crops for the UNCAPPED sweep.

sweep/ was capped at 60 tracks a video and that cap is what shipped the logo twice.
sweep2/ keeps every chain -- 37,161 of them against the old 3,545 -- so every artefact
derived from the old directory is stale and has to be rebuilt from this one.
"""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ids = sorted(p[:-5] for p in os.listdir('sweep2') if p.endswith('.json'))
os.makedirs('crops2', exist_ok=True)
todo = [v for v in ids if not os.path.exists('crops2/' + v + '.npz')]
print('todo', len(todo), flush=True)
def go(v):
    r = subprocess.run([sys.executable, 'chain_crops.py', v, 'sweep2', '../videos', 'crops2'],
                       capture_output=True, text=True)
    print(v, r.stdout.strip() or r.stderr.strip()[-200:], flush=True)
with ThreadPoolExecutor(4) as ex:
    list(ex.map(go, todo))
print('CROPS2DONE', flush=True)
