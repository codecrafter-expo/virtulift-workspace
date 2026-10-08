import sys, re, random
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\seamless-loves')
from themes import rows, P, T

key = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 30
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 3
pat = P[key] if key in P else key
hits = []
for r in rows:
    t = T(r)
    m = re.search(pat, t)
    if m:
        hits.append((r, t, m))
print(key, len(hits))
random.seed(seed)
for r, t, m in random.sample(hits, min(n, len(hits))):
    s = max(0, m.start() - 90); e = min(len(t), m.end() + 90)
    print(f"{r['review_id']} [{r['style_name'][:14]}] ...{t[s:e]}...".replace('\n', ' '))
