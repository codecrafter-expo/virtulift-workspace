import sys,re,collections,random
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\scrunch-loves")
import v2
rows=v2.load('cut-and-sew_positive_4_5.csv'); N=len(rows)
out=v2.classify(rows)
sc=collections.Counter(r['style_name'] for r in rows)
print(N, sc.most_common())
POCK=re.compile(r"pocket")
out['pockets']=[r for r in rows if POCK.search(v2.txt(r))]
for k in ['comfort','fit_true_to_size','soft_buttery_feel','flattering_looks_good','quality_durability','stays_up_high_waist','repurchase_multiple_pairs','favourite_best_ever','squat_proof_opaque','length_options_fit_height','pockets']:
    h=out[k]; c=collections.Counter(r['style_name'] for r in h)
    print(f"{k:28s}{len(h):4d} {100*len(h)/N:5.1f}%", [(s[:22],c[s],sc[s],f"{100*c[s]/sc[s]:.0f}%") for s,n in sc.most_common() if n>=15])
    random.seed(3)
    for r in random.sample(h,min(4,len(h))):
        t=v2.txt(r); print('    ',r['review_id'],r['style_name'][:20],'|',t[:170].replace('\n',' '))
