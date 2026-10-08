import sys, re
sys.stdout.reconfigure(encoding='utf-8')
sys.argv.append('NOREPORT')
sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\scrunch-complaints')
from themes import *
from collections import Counter, defaultdict
hits = defaultdict(list)
for r in neg:
    t = STRIP.sub(' ', txt(r))
    for k, c in CRE.items():
        if c.search(t): hits[k].append(r)
style_neg = Counter(r['style_name'] for r in neg)
style_all = Counter(r['style_name'] for r in allr)
col_all = Counter((r['style_name'], colour(r)) for r in allr)
print('N', N)
for k, lst in sorted(hits.items(), key=lambda kv: -len(kv[1])):
    sc = Counter(r['style_name'] for r in lst)
    stars = Counter(r['stars'] for r in lst)
    print(f"\n=== {k}: {len(lst)} / {N} = {100*len(lst)/N:.1f}% stars {dict(sorted(stars.items()))} 1star {100*stars['1']/len(lst):.0f}%")
    for s, n in sc.most_common():
        print(f"    {s}: {n} | {100*n/style_neg[s]:.1f}% of {style_neg[s]} neg | {100*n/style_all[s]:.1f}% of {style_all[s]} all")
    cc = Counter((r['style_name'], colour(r)) for r in lst)
    for (s, c), n in cc.most_common(5):
        print(f"      {s} / {c}: {n} all {col_all[(s,c)]}")
    print('   ids:', [r['review_id'] for r in lst][:400] if k in ('scrunch_design_dislike','camel_toe_crotch') else '')
json_ids = {k:[r['review_id'] for r in v] for k,v in hits.items()}
import json
json.dump(json_ids, open(r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\factcheck\sc_hits.json','w'))
