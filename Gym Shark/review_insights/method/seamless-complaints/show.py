"""usage: show.py THEME N SEED [ctx]  -> print N random matches with the matched snippet"""
import sys, re, random
sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\seamless-complaints')
from themes import P, r, txt
sys.stdout.reconfigure(encoding='utf-8')
theme = sys.argv[1]; n = int(sys.argv[2]); seed = int(sys.argv[3])
mode = sys.argv[4] if len(sys.argv) > 4 else 'match'
c = re.compile(P[theme])
m = [x for x in r if c.search(txt(x))]
if mode == 'nomatch':
    m = [x for x in r if not c.search(txt(x))]
random.seed(seed)
print('total', len(m))
for x in random.sample(m, min(n, len(m))):
    t = txt(x)
    mm = c.search(t)
    if mm:
        s = max(0, mm.start() - 90); e = min(len(t), mm.end() + 90)
        snip = t[s:e].replace('\n', ' ')
        print(f"[{x['review_id']}|{x['style_name'][:18]}|{x['stars']}*] <<{mm.group(0)}>> ...{snip}...")
    else:
        print(f"[{x['review_id']}|{x['style_name'][:18]}|{x['stars']}*] {t[:300]}")
