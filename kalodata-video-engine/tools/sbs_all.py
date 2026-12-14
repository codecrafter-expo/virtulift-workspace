import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
acc, grp, sw, pre = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
W = int(sys.argv[5]) if len(sys.argv) > 5 else 3
ids = [v for v, g in json.load(open(acc)).items() if g]
def one(v):
    r = subprocess.run([sys.executable, 'sidebyside.py', v, acc, grp, sw, '%s%s.png' % (pre, v), '5'],
                       capture_output=True, text=True)
    print(v, r.stdout.strip() or r.stderr.strip()[-200:], flush=True)
with ThreadPoolExecutor(W) as ex:
    list(ex.map(one, sorted(ids)))
print('SBSDONE')
