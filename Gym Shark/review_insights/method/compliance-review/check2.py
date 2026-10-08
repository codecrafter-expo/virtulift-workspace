import csv, sys, re
sys.stdout.reconfigure(encoding='utf-8')
rows = list(csv.DictReader(open('review_insights/data/reviews_all.csv', encoding='utf-8')))
by = {r['review_id']: r for r in rows}
for rid, kw in [('1197673143', r'pair|colou?r|another|every'), ('1126112602', r'waist|band|roll|stay|pull'), ('1217687613', r'thick|wash|quality'), ('1186280838', r'see|sheer|through|squat'), ('1158598137', r'stay|waist|roll'), ('1164668272', r'size|fit'), ('1122828011', r'size|fit|true')]:
    t = by[rid]['title'] + ' / ' + by[rid]['text']
    hits = [m.group(0) for m in re.finditer(kw, t, re.I)]
    print(rid, by[rid]['style_name'], len(t.split()), 'words; keyword hits:', hits[:8])
# petite flares
def ht(h):
    return h
flares = {}
for r in rows:
    if 'Flare' in r['style_name'] and r['length_1short_2spot_3long']:
        h = r['height']
        petite = h.startswith('Under') or h.startswith('5ft-5ft3') or h.lower().startswith('under 5')
        if petite:
            k = r['style_name']
            a = flares.setdefault(k, [0,0]); a[1]+=1
            if r['length_1short_2spot_3long']=='3': a[0]+=1
print(sorted(set(r['height'] for r in rows))[:12])
for k,(a,n) in sorted(flares.items(), key=lambda x:-x[1][1]):
    print(f'{k:45} {a}/{n} = {100*a/n:.1f}%')
reg = [(k,v) for k,v in flares.items() if 'Short' not in k]
A=sum(v[0] for k,v in reg); N=sum(v[1] for k,v in reg); print('all non-short flares petite too long', A, N, round(100*A/N,1))
# Vital Sculpt Black sheer
vs = [r for r in rows if r['style_name'].startswith('Vital Sculpt')]
from collections import Counter
print(Counter(r['reviewed_product_name'].split(' - ')[-1] for r in vs))
blk = [r for r in vs if 'Black' in r['reviewed_product_name']]
sheer = [r for r in blk if re.search(r'see[- ]?through|sheer|see my|transparent|see everything|see thru', r['title']+' '+r['text'], re.I)]
print('VS black', len(sheer), len(blk))
