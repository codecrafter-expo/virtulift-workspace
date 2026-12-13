import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ids = sorted(os.path.basename(p)[:-5] for p in os.listdir('sweep') if p.endswith('.json'))
os.makedirs('crops', exist_ok=True)
todo = [v for v in ids if not os.path.exists('crops/' + v + '.npz')]
print('todo', len(todo), flush=True)
def go(v):
    r = subprocess.run([sys.executable, 'chain_crops.py', v, 'sweep', '../videos', 'crops'],
                       capture_output=True, text=True)
    print(v, r.stdout.strip() or r.stderr.strip()[-200:], flush=True)
with ThreadPoolExecutor(4) as ex:
    list(ex.map(go, todo))
print('CROPSDONE', flush=True)
