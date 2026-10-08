import sys,csv,re,collections
sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\seamless-complaints')


import final as F
sys.stdout.reconfigure(encoding='utf-8')
cs=list(csv.DictReader(open('review_insights/data/cut-and-sew_negative_1_3.csv',encoding='utf-8-sig')))
h=[x for x in cs if F.match('see_through',F.txt(x))]
print(len(cs),len(h))
for x in h:
    t=F.txt(x).replace('\n',' ')
    print(x['review_id'],x['stars'],x['style_name'],'|',t[:260])
print(collections.Counter(x['style_name'] for x in cs))
