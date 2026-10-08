import sys, random, re
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\seamless-loves')
import final as F

key = sys.argv[1]
n = int(sys.argv[2]); seed = int(sys.argv[3])
style = sys.argv[4] if len(sys.argv) > 4 else None
hits = []
for r in F.rows:
    if style and not r['style_name'].startswith(style):
        continue
    t = F.T(r)
    o = F.theme_match(t)
    if o[key]:
        hits.append((r, t))
random.seed(seed)
print(key, len(hits))
for r, t in random.sample(hits, min(n, len(hits))):
    pat = F.PAT.get(key)
    if pat:
        m = re.search(pat, t)
        s = max(0, m.start() - 80); e = min(len(t), m.end() + 80)
        snip = t[s:e]
    else:
        snip = t[:330]
    print(f"{r['review_id']} [{r['style_name'][:12]}] {snip}".replace('\n', ' '))
