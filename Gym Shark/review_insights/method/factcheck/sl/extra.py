import sys, re, json
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\factcheck\sl")
import v2
rows = v2.load('scrunch_positive_4_5.csv'); N = len(rows)
ids = json.load(open(r"C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\factcheck\sl\theme_ids.json"))
MAT = r"((great|amazing|love|loved|lovely|nice|good|beautiful|fantastic|excellent|awesome|incredible|luxury|quality|gorgeous|superb|perfect)\W+(\w+\W+){0,2}(material|fabric|texture)s?\b|\b(material|fabric|texture)s?\W+(\w+\W+){0,2}(is|feels|was|are)?\W*(so |really |very |super |absolutely |just |truly )?(great|amazing|good|nice|lovely|soft|incredible|fantastic|excellent|awesome|beautiful|godly|perfect|dreamy|smooth|silky|buttery|high quality|luxurious))"
SIZEADV = r"(size up|sized up|sizing up|size down|sized down|run(s)? (a bit |a little |very |really )?small|come(s)? up (very )?small|run(s)? (a bit |a little )?large|fit(s)? large|run(s)? big|go (a |one )?size up|size (\w+ )?bigger)"
FRONT = r"(front seam|no seam at the front|camel\s*toe|cameltoe|seam[\s-]free)"
POCKET = r"pocket"
SWEAT = r"(sweat)"
SWEATPOS = r"(sweat[\s-]proof|(hide|hides|doesn'?t show|don'?t show|no) sweat|sweat (marks )?(doesn'?t|don'?t) show|wicks? (away )?sweat|absorbs sweat)"
SWEATNEG = r"(shows? (up )?(the )?sweat|sweat (stains|marks) (still )?show|not sweat[\s-]?proof)"
SPAN = r"\b(la|tela|muy|calidad|es|súper|me encanta)\b"
for lab, pat in [('material_praise', MAT), ('size_advice', SIZEADV), ('front_seam_cameltoe', FRONT), ('pocket', POCKET), ('sweat_any', SWEAT), ('sweat_pos', SWEATPOS), ('sweat_neg', SWEATNEG)]:
    h = [r for r in rows if re.search(pat, v2.txt(r))]
    c = Counter(r['style_name'] for r in h)
    print(lab, len(h), f"{100*len(h)/N:.1f}%", c.most_common(5))
mat = {r['review_id'] for r in rows if re.search(MAT, v2.txt(r))}
soft = set(ids['soft_buttery_feel'])
u = mat | soft
print('soft OR material praise', len(u), f"{100*len(u)/N:.1f}%")
c = Counter(r['style_name'] for r in rows if r['review_id'] in u)
sc = Counter(r['style_name'] for r in rows)
print([(s, c[s], sc[s], f"{100*c[s]/sc[s]:.0f}%") for s, n in sc.most_common() if n >= 12])
json.dump(sorted(u), open(r"C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\factcheck\sl\fabric_ids.json", 'w'))
# front seam snippets
for r in rows:
    t = v2.txt(r); m = re.search(FRONT, t)
    if m: print('  ', r['review_id'], r['style_name'][:14], '|', t[max(0, m.start()-80):m.end()+60])
# squat-proof score 1 among positives by style
c1 = Counter(r['style_name'] for r in rows if r['squat_proof_1to5'] in ('1', '2'))
ca = Counter(r['style_name'] for r in rows if r['squat_proof_1to5'])
print('squat 1-2 among positives', sum(c1.values()), sum(ca.values()), [(s, c1[s], ca[s]) for s, _ in ca.most_common()])
