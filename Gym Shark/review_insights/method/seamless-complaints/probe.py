"""usage: probe.py THEME PROBE_REGEX N -> reviews NOT matching THEME but matching PROBE"""
import sys, re, random
sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\seamless-complaints')
from themes import P, r, txt
sys.stdout.reconfigure(encoding='utf-8')
theme = sys.argv[1]; probe = re.compile(sys.argv[2]); n = int(sys.argv[3])
c = re.compile(P[theme]) if theme != 'none' else None
m = [x for x in r if (c is None or not c.search(txt(x))) and probe.search(txt(x))]
print('total', len(m))
random.seed(5)
for x in random.sample(m, min(n, len(m))):
    t = txt(x)
    mm = probe.search(t)
    s = max(0, mm.start() - 110); e = min(len(t), mm.end() + 110)
    print(f"[{x['review_id']}|{x['style_name'][:18]}|{x['stars']}*] <<{mm.group(0)}>> ...{t[s:e]}...")
