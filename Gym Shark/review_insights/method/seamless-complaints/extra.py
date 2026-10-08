import sys, csv, random, re
from collections import Counter
sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\seamless-complaints')
import final as F
sys.stdout.reconfigure(encoding='utf-8')
r = F.r
for x in r: x['_st'] = bool(F.match('see_through', F.txt(x)))
# orange/yellow & white detail
for fam in ['orange/yellow','white/cream','pink','red/maroon']:
    allc = Counter((x['style_name'], x['reviewed_product_name'].split(' - ')[-1].strip()) for x in F.seam_all if F.colour_family(x['reviewed_product_name'])==fam)
    for (s,c),n in allc.most_common(6):
        st = sum(1 for x in r if x['style_name']==s and x['reviewed_product_name'].split(' - ')[-1].strip()==c and x['_st'])
        print(fam, s, c, 'all', n, 'see_neg', st, round(100*st/n,1))
# Vital by year see-through share of neg + per 100 all
for s in ['Vital Regular Leggings','Everyday Seamless Leggings']:
    for y in ['2021','2022','2023','2024','2025','2026']:
        neg = [x for x in r if x['style_name']==s and x['date'][:4]==y]
        al = [x for x in F.seam_all if x['style_name']==s and x['date'][:4]==y]
        if al:
            st = sum(1 for x in neg if x['_st'])
            print(s, y, 'all', len(al), 'neg', len(neg), 'see', st, 'share_neg', round(100*st/max(1,len(neg)),1), 'per100all', round(100*st/len(al),1))
# positives sample
pos = list(csv.DictReader(open(F.D+r'\seamless_positive_4_5.csv', encoding='utf-8')))
hits = [x for x in pos if F.match('see_through', F.txt(x))]
random.seed(3)
for x in random.sample(hits, 12):
    t = F.txt(x); m = F.match('see_through', t)
    print('POS', x['review_id'], x['stars'], t[max(0,m.start()-80):m.end()+50])
print('pos see by style', Counter(x['style_name'] for x in hits).most_common(5))
