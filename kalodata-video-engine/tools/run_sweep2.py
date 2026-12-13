import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ids = sorted(p[:-4] for p in os.listdir('../videos') if p.endswith('.mp4'))
want = sorted(p[:-5] for p in os.listdir('sweep') if p.endswith('.json'))
todo = [v for v in want if not os.path.exists('sweep2/' + v + '.json')]
print('todo', len(todo), flush=True)
def go(v):
    r = subprocess.run([sys.executable, 'glyph_sweep.py', '--video', '../videos/%s.mp4' % v,
                        '--out', 'sweep2/%s.json' % v], capture_output=True, text=True)
    import json
    try:
        n = len(json.load(open('sweep2/%s.json' % v))['tracks'])
    except Exception:
        n = -1
    print(v, 'chains', n, r.stderr.strip()[-120:], flush=True)
with ThreadPoolExecutor(4) as ex:
    list(ex.map(go, todo))
print('SWEEP2DONE', flush=True)
