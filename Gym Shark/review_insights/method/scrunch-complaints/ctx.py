import sys, re, json
sys.stdout.reconfigure(encoding='utf-8')
want = sys.argv[1].split(',')
sys.argv.append('NOREPORT')
sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\scrunch-complaints')
from themes import *
for k in want:
    c = CRE[k] if k in CRE else SCRE[k]
    print('\n#####', k)
    for r in neg:
        t = STRIP.sub(' ', txt(r))
        m = c.search(t)
        if m:
            s = max(0, m.start()-55); e = min(len(t), m.end()+40)
            print(f"{r['review_id']} {r['stars']}* {r['style_name'][:18]:18} | {colour(r)[:22]:22} | ...{t[s:e]}...")
